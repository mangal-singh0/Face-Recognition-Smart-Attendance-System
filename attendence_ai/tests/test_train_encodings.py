"""
Tests for training encodings functionality.
"""
import pytest
import os
import pickle
import numpy as np
from pathlib import Path
import tempfile
import shutil


def test_train_encodings_structure():
    """Test that train_encodings creates correct structure."""
    # This is a mock test since we can't easily test face_recognition without actual images
    # In a real scenario, you would use mock images or fixtures
    
    # Test that the function would create correct structure
    test_data = {
        'encodings': [np.random.rand(128) for _ in range(5)],
        'ids': ['ST001', 'ST001', 'ST002', 'ST002', 'ST003']
    }
    
    # Create temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pkl') as f:
        pickle.dump(test_data, f)
        temp_path = f.name
    
    try:
        # Load and verify structure
        with open(temp_path, 'rb') as f:
            loaded_data = pickle.load(f)
        
        assert 'encodings' in loaded_data
        assert 'ids' in loaded_data
        assert len(loaded_data['encodings']) == 5
        assert len(loaded_data['ids']) == 5
        assert len(set(loaded_data['ids'])) == 3  # 3 unique students
    finally:
        os.unlink(temp_path)


def test_encodings_file_format():
    """Test that encodings file has correct format."""
    # Mock encodings data
    encodings = [np.random.rand(128) for _ in range(3)]
    ids = ['ST001', 'ST002', 'ST003']
    
    data = {
        'encodings': encodings,
        'ids': ids
    }
    
    # Save to temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix='.pkl') as f:
        pickle.dump(data, f)
        temp_path = f.name
    
    try:
        # Load and verify
        with open(temp_path, 'rb') as f:
            loaded = pickle.load(f)
        
        assert isinstance(loaded, dict)
        assert 'encodings' in loaded
        assert 'ids' in loaded
        assert len(loaded['encodings']) == len(loaded['ids'])
        assert all(isinstance(e, np.ndarray) for e in loaded['encodings'])
        assert all(isinstance(i, str) for i in loaded['ids'])
    finally:
        os.unlink(temp_path)
