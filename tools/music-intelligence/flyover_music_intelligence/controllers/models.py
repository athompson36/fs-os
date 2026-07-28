"""Controller mapping data models."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ControlBinding:
    """Single control-to-command binding.
    
    Attributes:
        control: Physical control identifier (e.g. 'deck-a-jog', 'crossfader')
        gesture: How the control is used ('press', 'hold', 'turn', 'slide', 'touch')
        command: Traktor command to execute
        interaction: How command responds ('toggle', 'hold', 'direct', 'relative')
        condition: Optional modifier condition (e.g. 'M1=1' for Shift layer)
        value: Optional fixed value
        sensitivity: Optional sensitivity multiplier
        acceleration: Optional acceleration curve
    """
    control: str
    gesture: str
    command: str
    interaction: str
    condition: Optional[str] = None
    value: Optional[float] = None
    sensitivity: Optional[float] = None
    acceleration: Optional[float] = None


@dataclass
class ControllerMap:
    """Complete controller mapping specification.
    
    Attributes:
        name: Mapping name
        controller: Controller model identifier
        version: Mapping version
        traktor_version: Target Traktor version
        layers: Layer names (modifier contexts)
        bindings: List of control bindings
        notes: Optional notes/description
    """
    name: str
    controller: str
    version: str
    traktor_version: str = "3.11"
    layers: list[str] = field(default_factory=lambda: ["default"])
    bindings: list[ControlBinding] = field(default_factory=list)
    notes: str = ""
    
    def add_binding(self, binding: ControlBinding):
        """Add a binding to the mapping.
        
        Args:
            binding: Control binding to add
        """
        self.bindings.append(binding)
    
    def get_bindings_for_layer(self, layer: str) -> list[ControlBinding]:
        """Get all bindings for a specific layer.
        
        Args:
            layer: Layer name (or 'default' for no condition)
            
        Returns:
            List of bindings for that layer
        """
        if layer == 'default':
            return [b for b in self.bindings if b.condition is None]
        else:
            return [b for b in self.bindings if b.condition == layer]
