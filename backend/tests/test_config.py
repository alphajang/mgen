"""
Unit tests for configuration management.
"""

import pytest
from pathlib import Path
from app.config import Config


def test_config_load():
    """Test configuration loading."""
    config_path = Path(__file__).parent.parent.parent / "config.yaml"
    config = Config(str(config_path))
    
    assert config.get('server.port') == 11000
    assert config.get('llm.provider') == 'gemini'


def test_config_get_server_config():
    """Test getting server configuration."""
    config_path = Path(__file__).parent.parent.parent / "config.yaml"
    config = Config(str(config_path))
    
    server_config = config.get_server_config()
    assert 'host' in server_config
    assert 'port' in server_config


def test_config_get_nonexistent_key():
    """Test getting non-existent configuration key."""
    config_path = Path(__file__).parent.parent.parent / "config.yaml"
    config = Config(str(config_path))
    
    value = config.get('nonexistent.key', 'default')
    assert value == 'default'
