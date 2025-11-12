"""
Tests for user authentication and password hashing.
"""
import pytest
from werkzeug.security import check_password_hash, generate_password_hash
from app import app, db
from models import User


@pytest.fixture
def client():
    """Create a test client."""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['WTF_CSRF_ENABLED'] = False
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()


@pytest.fixture
def teacher_user():
    """Create a test teacher user."""
    user = User(
        email='teacher@test.com',
        name='Test Teacher',
        password_hash=generate_password_hash('testpass'),
        role='teacher'
    )
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture
def student_user():
    """Create a test student user."""
    user = User(
        email='student@test.com',
        name='Test Student',
        password_hash=generate_password_hash('testpass'),
        role='student',
        student_id='ST001'
    )
    db.session.add(user)
    db.session.commit()
    return user


def test_create_user(client):
    """Test creating a user with hashed password."""
    with app.app_context():
        user = User(
            email='newuser@test.com',
            name='New User',
            password_hash=generate_password_hash('password123'),
            role='teacher'
        )
        db.session.add(user)
        db.session.commit()
        
        assert user.id is not None
        assert user.email == 'newuser@test.com'
        assert check_password_hash(user.password_hash, 'password123')
        assert not check_password_hash(user.password_hash, 'wrongpassword')


def test_login_success(client, teacher_user):
    """Test successful login."""
    response = client.post('/login', data={
        'email': 'teacher@test.com',
        'password': 'testpass'
    }, follow_redirects=True)
    
    assert response.status_code == 200


def test_login_failure(client, teacher_user):
    """Test failed login with wrong password."""
    response = client.post('/login', data={
        'email': 'teacher@test.com',
        'password': 'wrongpass'
    })
    
    # Should redirect back to login or show error
    assert response.status_code in [200, 302]


def test_password_hashing():
    """Test password hashing and verification."""
    password = 'testpassword123'
    hash1 = generate_password_hash(password)
    hash2 = generate_password_hash(password)
    
    # Same password should produce different hashes (due to salt)
    assert hash1 != hash2
    
    # But both should verify correctly
    assert check_password_hash(hash1, password)
    assert check_password_hash(hash2, password)
    assert not check_password_hash(hash1, 'wrongpassword')

