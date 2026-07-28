"""Controller mapping data models."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ControlBinding:
    """A single control binding (button, knob, jog, etc. → command)."""
    control: str  # e.g., "deck-b-jog", "fx1-button"
    gesture: str  # e.g., "press", "rotate", "touch", "shift+press"
    command: str  # e.g., "FX Unit 3 On", "Tempo Adjust"
    interaction: str  # e.g., "toggle", "hold", "relative", "direct"
    condition: Optional[str] = None  # e.g., "M1=1" (modifier condition)
    value: Optional[float] = None  # e.g., 1 for toggle on
    sensitivity: Optional[int] = None  # For rotary/jog controls
    acceleration: Optional[int] = None  # For rotary/jog controls


@dataclass
class ControllerMap:
    """Complete controller mapping with layers and bindings."""
    name: str
    controller: str  # e.g., "Traktor Kontrol S2 MK1"
    version: str
    bindings: list[ControlBinding] = field(default_factory=list)
    layers: list[dict] = field(default_factory=list)  # Modifier layers
    notes: str = ""
    traktor_version: Optional[str] = None
    
    def add_binding(self, binding: ControlBinding) -> None:
        """Add a control binding."""
        self.bindings.append(binding)
    
    def get_bindings_for_control(self, control: str) -> list[ControlBinding]:
        """Get all bindings for a specific control."""
        return [b for b in self.bindings if b.control == control]
    
    def validate(self) -> list[str]:
        """Validate mapping structure and return warnings/errors."""
        warnings = []
        
        # Check for duplicate bindings (same control + gesture + condition)
        seen = set()
        for binding in self.bindings:
            key = (binding.control, binding.gesture, binding.condition or "")
            if key in seen:
                warnings.append(
                    f"Duplicate binding: {binding.control} {binding.gesture} "
                    f"(condition: {binding.condition})"
                )
            seen.add(key)
        
        return warnings
