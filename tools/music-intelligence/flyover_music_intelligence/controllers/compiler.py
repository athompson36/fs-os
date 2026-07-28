"""Controller mapping validation and TSI compilation."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from .models import ControllerMap


class MappingValidator:
    """Validates controller mapping structure and logic."""
    
    def validate(self, mapping: ControllerMap) -> list[str]:
        """Validate mapping and return warnings/errors.
        
        Checks:
        - No duplicate bindings (same control + gesture + condition)
        - All referenced modifiers are defined in layers
        - Command strings are reasonable (future: validate against Traktor spec)
        - Interaction types are valid
        
        Returns:
            List of warning/error strings (empty if valid)
        """
        warnings = mapping.validate()  # Use built-in validation
        
        # Check that modifier conditions reference valid modifiers
        defined_modifiers = {
            layer["modifier"].split("=")[0]
            for layer in mapping.layers
            if "modifier" in layer
        }
        
        for binding in mapping.bindings:
            if binding.condition:
                modifier = binding.condition.split("=")[0]
                if modifier not in defined_modifiers:
                    warnings.append(
                        f"Binding references undefined modifier: {binding.condition}"
                    )
        
        return warnings


class TSICompiler:
    """Compiles JSON mapping to Traktor .tsi format.
    
    Phase 3 feature: Requires known-good TSI export from actual Traktor version
    to learn control IDs. JSON spec captures intent; TSI compilation requires
    importing actual control identifiers from a working export.
    
    Workflow:
    1. Create mapping in JSON (portable spec)
    2. Import a known-good .tsi from Traktor Controller Manager
    3. Extract control IDs and metadata
    4. Compile JSON → TSI using learned IDs
    5. Validate compiled TSI (import back to Traktor, test)
    """
    
    def __init__(self, reference_tsi: Optional[Path] = None):
        self.reference_tsi = reference_tsi
        self._control_ids = {}  # Learned from reference TSI
    
    def learn_control_ids(self, tsi_path: Path) -> dict:
        """Import control IDs from a known-good TSI export.
        
        Phase 3 feature: Parse .tsi XML and extract control identifiers.
        """
        raise NotImplementedError(
            "TSI parsing not yet implemented (Phase 3). "
            "Requires XML parsing and control ID extraction from working TSI export."
        )
    
    def compile(self, mapping: ControllerMap, output: Path) -> Path:
        """Compile JSON mapping to .tsi file.
        
        Phase 3 feature: Generate .tsi XML from JSON spec + learned control IDs.
        """
        raise NotImplementedError(
            "TSI compilation not yet implemented (Phase 3). "
            "JSON spec is portable; TSI compilation requires learned control IDs "
            "from a known-good export of the target Traktor version."
        )
    
    def validate_tsi(self, tsi_path: Path) -> list[str]:
        """Validate compiled TSI against known-good reference.
        
        Phase 3 feature: Compare compiled TSI to reference structure.
        """
        raise NotImplementedError(
            "TSI validation not yet implemented (Phase 3)."
        )
