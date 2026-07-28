"""Web-based visual controller mapping editor."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from flask import Flask, render_template, request, jsonify, send_from_directory

from .models import ControllerMap, ControlBinding
from .compiler import MappingValidator


class MappingEditorApp:
    """Flask application for visual controller mapping editor.
    
    Features:
    - Web-based UI for editing controller bindings
    - Interactive controller diagram
    - Binding inspector panel
    - Layer switching (modifier contexts)
    - Conflict detection and validation
    - Real-time mapping preview
    - Export to JSON
    """
    
    def __init__(self, host: str = 'localhost', port: int = 5050):
        """Initialize mapping editor application.
        
        Args:
            host: Host to bind to
            port: Port to bind to
        """
        self.host = host
        self.port = port
        self.app = Flask(__name__)
        self.validator = MappingValidator()
        self.current_mapping: Optional[ControllerMap] = None
        
        # Register routes
        self._register_routes()
    
    def _register_routes(self):
        """Register Flask routes."""
        
        @self.app.route('/')
        def index():
            """Main mapping editor page."""
            return render_template('mapping_editor.html')
        
        @self.app.route('/api/mapping', methods=['GET'])
        def get_mapping():
            """Get current mapping."""
            if self.current_mapping is None:
                return jsonify({'error': 'No mapping loaded'}), 404
            
            return jsonify({
                'name': self.current_mapping.name,
                'controller': self.current_mapping.controller,
                'version': self.current_mapping.version,
                'layers': self.current_mapping.layers,
                'bindings': [
                    {
                        'control': b.control,
                        'gesture': b.gesture,
                        'command': b.command,
                        'interaction': b.interaction,
                        'condition': b.condition,
                        'value': b.value,
                        'sensitivity': b.sensitivity,
                        'acceleration': b.acceleration
                    }
                    for b in self.current_mapping.bindings
                ],
                'notes': self.current_mapping.notes
            })
        
        @self.app.route('/api/mapping', methods=['POST'])
        def create_mapping():
            """Create new mapping."""
            data = request.json
            
            self.current_mapping = ControllerMap(
                name=data['name'],
                controller=data['controller'],
                version=data['version'],
                layers=data.get('layers', []),
                notes=data.get('notes', '')
            )
            
            return jsonify({'status': 'created'})
        
        @self.app.route('/api/mapping/load', methods=['POST'])
        def load_mapping():
            """Load mapping from JSON file."""
            data = request.json
            filepath = Path(data['filepath'])
            
            if not filepath.exists():
                return jsonify({'error': 'File not found'}), 404
            
            with open(filepath) as f:
                mapping_data = json.load(f)
            
            self.current_mapping = ControllerMap(
                name=mapping_data['name'],
                controller=mapping_data['controller'],
                version=mapping_data['version'],
                layers=mapping_data.get('layers', []),
                notes=mapping_data.get('notes', '')
            )
            
            # Load bindings
            for binding_data in mapping_data.get('bindings', []):
                binding = ControlBinding(
                    control=binding_data['control'],
                    gesture=binding_data['gesture'],
                    command=binding_data['command'],
                    interaction=binding_data['interaction'],
                    condition=binding_data.get('condition'),
                    value=binding_data.get('value'),
                    sensitivity=binding_data.get('sensitivity'),
                    acceleration=binding_data.get('acceleration')
                )
                self.current_mapping.add_binding(binding)
            
            return jsonify({'status': 'loaded', 'name': self.current_mapping.name})
        
        @self.app.route('/api/mapping/save', methods=['POST'])
        def save_mapping():
            """Save mapping to JSON file."""
            if self.current_mapping is None:
                return jsonify({'error': 'No mapping loaded'}), 404
            
            data = request.json
            filepath = Path(data['filepath'])
            
            # Ensure directory exists
            filepath.parent.mkdir(parents=True, exist_ok=True)
            
            mapping_data = {
                'name': self.current_mapping.name,
                'controller': self.current_mapping.controller,
                'version': self.current_mapping.version,
                'traktor_version': self.current_mapping.traktor_version,
                'layers': self.current_mapping.layers,
                'bindings': [
                    {
                        'control': b.control,
                        'gesture': b.gesture,
                        'command': b.command,
                        'interaction': b.interaction,
                        'condition': b.condition,
                        'value': b.value,
                        'sensitivity': b.sensitivity,
                        'acceleration': b.acceleration
                    }
                    for b in self.current_mapping.bindings
                ],
                'notes': self.current_mapping.notes
            }
            
            with open(filepath, 'w') as f:
                json.dump(mapping_data, f, indent=2)
            
            return jsonify({'status': 'saved', 'filepath': str(filepath)})
        
        @self.app.route('/api/binding', methods=['POST'])
        def add_binding():
            """Add a new binding."""
            if self.current_mapping is None:
                return jsonify({'error': 'No mapping loaded'}), 404
            
            data = request.json
            
            binding = ControlBinding(
                control=data['control'],
                gesture=data['gesture'],
                command=data['command'],
                interaction=data['interaction'],
                condition=data.get('condition'),
                value=data.get('value'),
                sensitivity=data.get('sensitivity'),
                acceleration=data.get('acceleration')
            )
            
            self.current_mapping.add_binding(binding)
            
            return jsonify({'status': 'added'})
        
        @self.app.route('/api/binding', methods=['DELETE'])
        def delete_binding():
            """Delete a binding."""
            if self.current_mapping is None:
                return jsonify({'error': 'No mapping loaded'}), 404
            
            data = request.json
            control = data['control']
            gesture = data['gesture']
            condition = data.get('condition')
            
            # Find and remove binding
            self.current_mapping.bindings = [
                b for b in self.current_mapping.bindings
                if not (b.control == control and b.gesture == gesture and b.condition == condition)
            ]
            
            return jsonify({'status': 'deleted'})
        
        @self.app.route('/api/validate', methods=['POST'])
        def validate_mapping():
            """Validate current mapping."""
            if self.current_mapping is None:
                return jsonify({'error': 'No mapping loaded'}), 404
            
            warnings = self.validator.validate(self.current_mapping)
            
            return jsonify({
                'valid': len(warnings) == 0,
                'warnings': warnings
            })
        
        @self.app.route('/api/controllers', methods=['GET'])
        def list_controllers():
            """List available controller definitions."""
            # This would load from a controller definitions directory
            # For now, return a hardcoded list
            return jsonify({
                'controllers': [
                    {
                        'id': 's2-mk1',
                        'name': 'Traktor Kontrol S2 MK1',
                        'manufacturer': 'Native Instruments',
                        'controls': [
                            {'id': 'deck-a-sync', 'type': 'button', 'label': 'Sync (Deck A)'},
                            {'id': 'deck-b-sync', 'type': 'button', 'label': 'Sync (Deck B)'},
                            {'id': 'deck-a-jog', 'type': 'rotary', 'label': 'Jog Wheel (Deck A)'},
                            {'id': 'deck-b-jog', 'type': 'rotary', 'label': 'Jog Wheel (Deck B)'},
                            {'id': 'deck-a-jog-top', 'type': 'touch', 'label': 'Jog Touch (Deck A)'},
                            {'id': 'deck-b-jog-top', 'type': 'touch', 'label': 'Jog Touch (Deck B)'},
                            {'id': 'crossfader', 'type': 'fader', 'label': 'Crossfader'}
                        ]
                    },
                    {
                        'id': 's4-mk3',
                        'name': 'Traktor Kontrol S4 MK3',
                        'manufacturer': 'Native Instruments',
                        'controls': []  # Would be populated
                    }
                ]
            })
        
        @self.app.route('/api/commands', methods=['GET'])
        def list_commands():
            """List available Traktor commands."""
            # This would load from a Traktor command reference
            return jsonify({
                'categories': [
                    {
                        'name': 'Transport',
                        'commands': [
                            {'id': 'Play/Pause', 'description': 'Toggle playback'},
                            {'id': 'Cue', 'description': 'Set/jump to cue point'},
                            {'id': 'Sync', 'description': 'Sync to master tempo'}
                        ]
                    },
                    {
                        'name': 'FX',
                        'commands': [
                            {'id': 'FX Unit 1 On', 'description': 'Toggle FX Unit 1'},
                            {'id': 'FX Unit 2 On', 'description': 'Toggle FX Unit 2'},
                            {'id': 'FX Unit 3 On', 'description': 'Toggle FX Unit 3'},
                            {'id': 'FX Unit 4 On', 'description': 'Toggle FX Unit 4'}
                        ]
                    },
                    {
                        'name': 'Modifiers',
                        'commands': [
                            {'id': 'Modifier #1', 'description': 'Modifier 1 (M1)'},
                            {'id': 'Modifier #2', 'description': 'Modifier 2 (M2)'},
                            {'id': 'Modifier #3', 'description': 'Modifier 3 (M3)'}
                        ]
                    }
                ]
            })
    
    def run(self, debug: bool = False):
        """Run the Flask application.
        
        Args:
            debug: Enable debug mode
        """
        print(f"Starting Mapping Editor at http://{self.host}:{self.port}")
        print("Press Ctrl+C to stop")
        self.app.run(host=self.host, port=self.port, debug=debug)


def start_mapping_editor(host: str = 'localhost', port: int = 5050, debug: bool = False):
    """Start the visual controller mapping editor.
    
    Args:
        host: Host to bind to (default: localhost)
        port: Port to bind to (default: 5050)
        debug: Enable debug mode (default: False)
    """
    editor = MappingEditorApp(host=host, port=port)
    editor.run(debug=debug)


if __name__ == '__main__':
    start_mapping_editor(debug=True)
