"""Tests for visual controller mapping editor."""
import json
import pytest
from pathlib import Path

# Import the Flask app
from flyover_music_intelligence.controllers.mapping_editor import MappingEditorApp
from flyover_music_intelligence.controllers.models import ControllerMap, ControlBinding


@pytest.fixture
def app():
    """Create test Flask app."""
    editor = MappingEditorApp()
    editor.app.config['TESTING'] = True
    return editor.app


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def sample_mapping():
    """Create sample mapping for testing."""
    mapping = ControllerMap(
        name="Test Mapping",
        controller="s2-mk1",
        version="1.0.0",
        layers=["default", "shift"]
    )
    
    binding1 = ControlBinding(
        control="deck-a-sync",
        gesture="press",
        command="Sync",
        interaction="toggle"
    )
    
    binding2 = ControlBinding(
        control="deck-a-jog",
        gesture="turn",
        command="Scratch",
        interaction="relative",
        condition="M1=1"
    )
    
    mapping.add_binding(binding1)
    mapping.add_binding(binding2)
    
    return mapping


def test_app_initialization():
    """Test mapping editor app initialization."""
    editor = MappingEditorApp(host='0.0.0.0', port=8080)
    
    assert editor.host == '0.0.0.0'
    assert editor.port == 8080
    assert editor.validator is not None
    assert editor.current_mapping is None


def test_index_route(client):
    """Test main page loads."""
    response = client.get('/')
    
    assert response.status_code == 200
    assert b'Controller Mapping Editor' in response.data


def test_get_mapping_no_mapping(client):
    """Test getting mapping when none is loaded."""
    response = client.get('/api/mapping')
    
    assert response.status_code == 404
    data = json.loads(response.data)
    assert 'error' in data


def test_create_mapping(client):
    """Test creating a new mapping."""
    mapping_data = {
        'name': 'New Mapping',
        'controller': 's2-mk1',
        'version': '1.0.0',
        'layers': ['default']
    }
    
    response = client.post(
        '/api/mapping',
        data=json.dumps(mapping_data),
        content_type='application/json'
    )
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'created'
    
    # Verify mapping is now accessible
    response = client.get('/api/mapping')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['name'] == 'New Mapping'
    assert data['controller'] == 's2-mk1'


def test_add_binding(client):
    """Test adding a binding to mapping."""
    # Create mapping first
    mapping_data = {
        'name': 'Test Mapping',
        'controller': 's2-mk1',
        'version': '1.0.0'
    }
    client.post('/api/mapping', data=json.dumps(mapping_data), content_type='application/json')
    
    # Add binding
    binding_data = {
        'control': 'deck-a-sync',
        'gesture': 'press',
        'command': 'Sync',
        'interaction': 'toggle'
    }
    
    response = client.post(
        '/api/binding',
        data=json.dumps(binding_data),
        content_type='application/json'
    )
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'added'
    
    # Verify binding was added
    response = client.get('/api/mapping')
    data = json.loads(response.data)
    assert len(data['bindings']) == 1
    assert data['bindings'][0]['control'] == 'deck-a-sync'
    assert data['bindings'][0]['command'] == 'Sync'


def test_add_binding_with_condition(client):
    """Test adding a conditional binding (layer)."""
    # Create mapping
    mapping_data = {'name': 'Test', 'controller': 's2-mk1', 'version': '1.0.0'}
    client.post('/api/mapping', data=json.dumps(mapping_data), content_type='application/json')
    
    # Add conditional binding
    binding_data = {
        'control': 'deck-a-play',
        'gesture': 'press',
        'command': 'Jump to Start',
        'interaction': 'trigger',
        'condition': 'M1=1'
    }
    
    response = client.post(
        '/api/binding',
        data=json.dumps(binding_data),
        content_type='application/json'
    )
    
    assert response.status_code == 200
    
    # Verify conditional binding
    response = client.get('/api/mapping')
    data = json.loads(response.data)
    assert data['bindings'][0]['condition'] == 'M1=1'


def test_delete_binding(client):
    """Test deleting a binding."""
    # Create mapping and add binding
    mapping_data = {'name': 'Test', 'controller': 's2-mk1', 'version': '1.0.0'}
    client.post('/api/mapping', data=json.dumps(mapping_data), content_type='application/json')
    
    binding_data = {
        'control': 'deck-a-sync',
        'gesture': 'press',
        'command': 'Sync',
        'interaction': 'toggle'
    }
    client.post('/api/binding', data=json.dumps(binding_data), content_type='application/json')
    
    # Delete binding
    delete_data = {
        'control': 'deck-a-sync',
        'gesture': 'press',
        'condition': None
    }
    
    response = client.delete(
        '/api/binding',
        data=json.dumps(delete_data),
        content_type='application/json'
    )
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'deleted'
    
    # Verify binding was removed
    response = client.get('/api/mapping')
    data = json.loads(response.data)
    assert len(data['bindings']) == 0


def test_validate_mapping(client):
    """Test mapping validation."""
    # Create valid mapping
    mapping_data = {'name': 'Test', 'controller': 's2-mk1', 'version': '1.0.0'}
    client.post('/api/mapping', data=json.dumps(mapping_data), content_type='application/json')
    
    binding_data = {
        'control': 'deck-a-sync',
        'gesture': 'press',
        'command': 'Sync',
        'interaction': 'toggle'
    }
    client.post('/api/binding', data=json.dumps(binding_data), content_type='application/json')
    
    # Validate
    response = client.post('/api/validate')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'valid' in data
    assert 'warnings' in data


def test_validate_mapping_with_conflicts(client):
    """Test validation detects binding conflicts."""
    # Create mapping
    mapping_data = {'name': 'Test', 'controller': 's2-mk1', 'version': '1.0.0'}
    client.post('/api/mapping', data=json.dumps(mapping_data), content_type='application/json')
    
    # Add duplicate bindings
    binding_data = {
        'control': 'deck-a-sync',
        'gesture': 'press',
        'command': 'Sync',
        'interaction': 'toggle'
    }
    client.post('/api/binding', data=json.dumps(binding_data), content_type='application/json')
    client.post('/api/binding', data=json.dumps(binding_data), content_type='application/json')
    
    # Validate - should detect duplicate
    response = client.post('/api/validate')
    data = json.loads(response.data)
    
    assert data['valid'] is False
    assert len(data['warnings']) > 0


def test_save_mapping(client, tmp_path):
    """Test saving mapping to file."""
    # Create mapping with bindings
    mapping_data = {'name': 'Test Mapping', 'controller': 's2-mk1', 'version': '1.0.0'}
    client.post('/api/mapping', data=json.dumps(mapping_data), content_type='application/json')
    
    binding_data = {
        'control': 'deck-a-sync',
        'gesture': 'press',
        'command': 'Sync',
        'interaction': 'toggle'
    }
    client.post('/api/binding', data=json.dumps(binding_data), content_type='application/json')
    
    # Save to file
    filepath = tmp_path / "test-mapping.json"
    save_data = {'filepath': str(filepath)}
    
    response = client.post(
        '/api/mapping/save',
        data=json.dumps(save_data),
        content_type='application/json'
    )
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'saved'
    
    # Verify file exists and contains correct data
    assert filepath.exists()
    with open(filepath) as f:
        saved_data = json.load(f)
    
    assert saved_data['name'] == 'Test Mapping'
    assert saved_data['controller'] == 's2-mk1'
    assert len(saved_data['bindings']) == 1


def test_load_mapping(client, tmp_path):
    """Test loading mapping from file."""
    # Create a mapping file
    mapping_data = {
        'name': 'Loaded Mapping',
        'controller': 's2-mk1',
        'version': '1.0.0',
        'layers': ['default'],
        'bindings': [
            {
                'control': 'deck-a-sync',
                'gesture': 'press',
                'command': 'Sync',
                'interaction': 'toggle',
                'condition': None,
                'value': None,
                'sensitivity': None,
                'acceleration': None
            }
        ],
        'notes': 'Test mapping'
    }
    
    filepath = tmp_path / "test-mapping.json"
    with open(filepath, 'w') as f:
        json.dump(mapping_data, f)
    
    # Load mapping
    load_data = {'filepath': str(filepath)}
    response = client.post(
        '/api/mapping/load',
        data=json.dumps(load_data),
        content_type='application/json'
    )
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'loaded'
    assert data['name'] == 'Loaded Mapping'
    
    # Verify mapping is accessible
    response = client.get('/api/mapping')
    data = json.loads(response.data)
    assert data['name'] == 'Loaded Mapping'
    assert len(data['bindings']) == 1


def test_load_mapping_file_not_found(client):
    """Test loading non-existent mapping file."""
    load_data = {'filepath': '/nonexistent/mapping.json'}
    
    response = client.post(
        '/api/mapping/load',
        data=json.dumps(load_data),
        content_type='application/json'
    )
    
    assert response.status_code == 404
    data = json.loads(response.data)
    assert 'error' in data


def test_list_controllers(client):
    """Test listing available controllers."""
    response = client.get('/api/controllers')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'controllers' in data
    assert len(data['controllers']) > 0
    
    # Check S2 MK1 is available
    s2_mk1 = next((c for c in data['controllers'] if c['id'] == 's2-mk1'), None)
    assert s2_mk1 is not None
    assert s2_mk1['name'] == 'Traktor Kontrol S2 MK1'
    assert 'controls' in s2_mk1


def test_list_commands(client):
    """Test listing available Traktor commands."""
    response = client.get('/api/commands')
    
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'categories' in data
    assert len(data['categories']) > 0
    
    # Check Transport category exists
    transport = next((c for c in data['categories'] if c['name'] == 'Transport'), None)
    assert transport is not None
    assert len(transport['commands']) > 0


def test_multiple_bindings(client):
    """Test adding multiple bindings to same control with different layers."""
    # Create mapping
    mapping_data = {'name': 'Multi-Layer', 'controller': 's2-mk1', 'version': '1.0.0'}
    client.post('/api/mapping', data=json.dumps(mapping_data), content_type='application/json')
    
    # Add default layer binding
    binding1 = {
        'control': 'deck-a-play',
        'gesture': 'press',
        'command': 'Play/Pause',
        'interaction': 'toggle'
    }
    client.post('/api/binding', data=json.dumps(binding1), content_type='application/json')
    
    # Add shift layer binding (same control)
    binding2 = {
        'control': 'deck-a-play',
        'gesture': 'press',
        'command': 'Jump to Start',
        'interaction': 'trigger',
        'condition': 'M1=1'
    }
    client.post('/api/binding', data=json.dumps(binding2), content_type='application/json')
    
    # Verify both bindings exist
    response = client.get('/api/mapping')
    data = json.loads(response.data)
    assert len(data['bindings']) == 2
    
    # Check they have different conditions
    conditions = [b['condition'] for b in data['bindings']]
    assert None in conditions
    assert 'M1=1' in conditions


def test_round_trip_save_load(client, tmp_path):
    """Test that mapping survives save/load cycle."""
    # Create mapping with multiple bindings
    mapping_data = {
        'name': 'Round Trip Test',
        'controller': 's2-mk1',
        'version': '2.0.0',
        'layers': ['default', 'shift']
    }
    client.post('/api/mapping', data=json.dumps(mapping_data), content_type='application/json')
    
    binding1 = {
        'control': 'deck-a-sync',
        'gesture': 'press',
        'command': 'Sync',
        'interaction': 'toggle',
        'sensitivity': 0.8
    }
    client.post('/api/binding', data=json.dumps(binding1), content_type='application/json')
    
    binding2 = {
        'control': 'deck-b-jog',
        'gesture': 'turn',
        'command': 'Scratch',
        'interaction': 'relative',
        'condition': 'M1=1',
        'acceleration': 1.5
    }
    client.post('/api/binding', data=json.dumps(binding2), content_type='application/json')
    
    # Save
    filepath = tmp_path / "roundtrip.json"
    client.post(
        '/api/mapping/save',
        data=json.dumps({'filepath': str(filepath)}),
        content_type='application/json'
    )
    
    # Create new mapping to clear state
    client.post(
        '/api/mapping',
        data=json.dumps({'name': 'Temp', 'controller': 's4', 'version': '1.0.0'}),
        content_type='application/json'
    )
    
    # Load saved mapping
    client.post(
        '/api/mapping/load',
        data=json.dumps({'filepath': str(filepath)}),
        content_type='application/json'
    )
    
    # Verify everything is preserved
    response = client.get('/api/mapping')
    data = json.loads(response.data)
    
    assert data['name'] == 'Round Trip Test'
    assert data['controller'] == 's2-mk1'
    assert data['version'] == '2.0.0'
    assert len(data['layers']) == 2
    assert len(data['bindings']) == 2
    
    # Check specific binding details
    sync_binding = next((b for b in data['bindings'] if b['control'] == 'deck-a-sync'), None)
    assert sync_binding is not None
    assert sync_binding['sensitivity'] == 0.8
    
    jog_binding = next((b for b in data['bindings'] if b['control'] == 'deck-b-jog'), None)
    assert jog_binding is not None
    assert jog_binding['condition'] == 'M1=1'
    assert jog_binding['acceleration'] == 1.5
