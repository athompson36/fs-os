"""Controller mapping validation and compilation tools."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from .models import ControllerMap, ControlBinding
from .tsi_format import TSICompiler, TSIParser, TSIValidator


class MappingValidator:
    """Validate controller mappings for structural and logical correctness."""
    
    def validate(self, mapping: ControllerMap) -> list[str]:
        """Validate a controller mapping.
        
        Args:
            mapping: Controller mapping to validate
            
        Returns:
            List of validation warnings (empty if valid)
        """
        warnings = []
        
        # Check for empty mapping
        if len(mapping.bindings) == 0:
            warnings.append("Mapping has no bindings")
        
        # Check for duplicate bindings (same control + gesture + condition)
        seen = set()
        for binding in mapping.bindings:
            key = (binding.control, binding.gesture, binding.condition)
            if key in seen:
                warnings.append(
                    f"Duplicate binding: {binding.control} + {binding.gesture} "
                    f"(condition: {binding.condition or 'none'})"
                )
            seen.add(key)
        
        # Check for bindings without commands
        for binding in mapping.bindings:
            if not binding.command or binding.command.strip() == '':
                warnings.append(f"Binding {binding.control} has no command")
        
        # Check for invalid modifier conditions
        for binding in mapping.bindings:
            if binding.condition:
                if not self._is_valid_condition(binding.condition):
                    warnings.append(f"Invalid condition format: {binding.condition}")
        
        return warnings
    
    def _is_valid_condition(self, condition: str) -> bool:
        """Check if modifier condition is valid.
        
        Args:
            condition: Condition string (e.g. 'M1=1', 'M2=0')
            
        Returns:
            True if valid format
        """
        # Basic validation: M[1-8]=[0-1]
        if not condition:
            return True
        
        parts = condition.split('=')
        if len(parts) != 2:
            return False
        
        modifier, value = parts
        
        # Check modifier format (M1-M8)
        if not modifier.startswith('M') or len(modifier) != 2:
            return False
        
        try:
            mod_num = int(modifier[1])
            if not (1 <= mod_num <= 8):
                return False
        except ValueError:
            return False
        
        # Check value (0 or 1)
        if value not in ('0', '1'):
            return False
        
        return True


class MappingCompiler:
    """Compile controller mappings to various formats.
    
    Integrates TSICompiler for Traktor .tsi export and provides
    validation, backup, and format conversion capabilities.
    """
    
    def __init__(self):
        """Initialize mapping compiler."""
        self.validator = MappingValidator()
        self.tsi_compiler = TSICompiler()
    
    def compile_to_tsi(
        self,
        mapping: ControllerMap,
        output_path: Path,
        validate: bool = True
    ) -> tuple[Path, list[str]]:
        """Compile mapping to Traktor .tsi file.
        
        Args:
            mapping: Controller mapping to compile
            output_path: Path for output .tsi file
            validate: Whether to validate before compiling
            
        Returns:
            Tuple of (output path, validation warnings)
            
        Raises:
            ValueError: If mapping is invalid and validation enabled
        """
        warnings = []
        
        if validate:
            warnings = self.validator.validate(mapping)
            if warnings and any('no bindings' in w.lower() for w in warnings):
                raise ValueError("Cannot compile empty mapping")
        
        # Compile to TSI
        output_path = self.tsi_compiler.compile(mapping, output_path)
        
        return output_path, warnings
    
    def import_from_tsi(self, tsi_path: Path) -> ControllerMap:
        """Import mapping from Traktor .tsi file.
        
        Args:
            tsi_path: Path to .tsi file
            
        Returns:
            Parsed ControllerMap
            
        Raises:
            FileNotFoundError: If TSI file doesn't exist
            ValueError: If TSI file is invalid
        """
        parser = TSIParser()
        return parser.parse(tsi_path)
    
    def validate_tsi(self, tsi_path: Path) -> tuple[bool, list[str]]:
        """Validate a TSI file.
        
        Args:
            tsi_path: Path to TSI file
            
        Returns:
            Tuple of (is_valid, warnings)
        """
        validator = TSIValidator()
        return validator.validate(tsi_path)
    
    def preview_tsi(self, mapping: ControllerMap) -> str:
        """Preview TSI structure without writing file.
        
        Args:
            mapping: Controller mapping
            
        Returns:
            Human-readable TSI structure
        """
        return self.tsi_compiler.preview(mapping)
