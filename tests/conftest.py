"""
Shared pytest fixtures for the ChopHound test suite.
"""
import os
import json
import tempfile
import pytest
from pathlib import Path


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


@pytest.fixture
def sample_json_file(temp_dir):
    """Create a sample JSON file for testing."""
    data = {
        "data": [
            {"id": 1, "name": "test1", "value": "data1"},
            {"id": 2, "name": "test2", "value": "data2"},
            {"id": 3, "name": "test3", "value": "data3"},
        ],
        "meta": {
            "count": 3,
            "version": "1.0",
            "type": "test"
        }
    }
    
    json_file = temp_dir / "sample.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    
    return json_file


@pytest.fixture
def large_json_file(temp_dir):
    """Create a larger JSON file for testing chunking functionality."""
    items = []
    for i in range(100):
        items.append({
            "id": i,
            "name": f"test_item_{i}",
            "data": f"sample_data_{i}",
            "metadata": {"created": f"2024-01-{i%28+1:02d}"}
        })
    
    data = {
        "data": items,
        "meta": {
            "count": 100,
            "version": "1.0",
            "type": "large_test"
        }
    }
    
    json_file = temp_dir / "large_sample.json"
    with open(json_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    
    return json_file


@pytest.fixture
def corrupted_text_file(temp_dir):
    """Create a text file with non-ASCII characters for testing."""
    content = "Hello World!\nThis is a test file.\n"
    content += "Special chars: " + chr(0x80) + chr(0x90) + chr(0xFF) + "\n"
    content += "Normal text continues here.\n"
    
    text_file = temp_dir / "corrupted.txt"
    with open(text_file, 'wb') as f:
        f.write(content.encode('utf-8', errors='ignore'))
        # Add some actual non-ASCII bytes
        f.write(b'\x80\x90\xFF')
    
    return text_file


@pytest.fixture
def mock_args():
    """Create mock arguments for testing argument parsing."""
    class MockArgs:
        def __init__(self, **kwargs):
            for key, value in kwargs.items():
                setattr(self, key, value)
    
    return MockArgs


@pytest.fixture
def chdir_temp(temp_dir):
    """Change to temporary directory for test execution."""
    original_dir = os.getcwd()
    os.chdir(temp_dir)
    yield temp_dir
    os.chdir(original_dir)


@pytest.fixture
def clean_environment():
    """Provide a clean environment without interfering environment variables."""
    original_env = os.environ.copy()
    # Remove any testing-related environment variables
    env_vars_to_remove = [key for key in os.environ if key.startswith('TEST_')]
    for var in env_vars_to_remove:
        os.environ.pop(var, None)
    
    yield
    
    # Restore original environment
    os.environ.clear()
    os.environ.update(original_env)