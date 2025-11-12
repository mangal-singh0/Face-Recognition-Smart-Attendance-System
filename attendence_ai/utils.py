"""
Utility functions for the Attendance AI system.
"""
import os
from functools import wraps
from flask import abort, current_app
from flask_login import current_user


def teacher_required(f):
    """Decorator to require teacher role."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'teacher':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def student_required(f):
    """Decorator to require student role."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'student':
            abort(403)
        return f(*args, **kwargs)
    return decorated_function


def ensure_dir(directory):
    """Ensure a directory exists, create if not."""
    if not os.path.exists(directory):
        os.makedirs(directory)


def get_dataset_path():
    """Get the dataset directory path."""
    # Get the directory where app.py is located
    app_root = current_app.root_path
    # Dataset should be in the same directory as app.py
    dataset_path = os.path.join(app_root, 'dataset')
    # Fallback: try parent directory
    if not os.path.exists(dataset_path):
        dataset_path = os.path.join(os.path.dirname(app_root), 'dataset')
    return dataset_path


def get_encodings_path():
    """Get the encodings.pkl file path."""
    dataset_path = get_dataset_path()
    return os.path.join(dataset_path, 'encodings.pkl')

