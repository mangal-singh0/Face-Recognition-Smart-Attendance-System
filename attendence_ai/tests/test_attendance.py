"""
Tests for attendance marking logic.
"""
import pytest
from datetime import datetime
from app import app, db, mark_attendance_db
from models import Student, Attendance, User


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
def test_student():
    """Create a test student."""
    student = Student(
        student_id='ST001',
        name='Test Student',
        roll_no='001'
    )
    db.session.add(student)
    db.session.commit()
    return student


def test_mark_attendance_first_time(client, test_student):
    """Test marking attendance for the first time."""
    with app.app_context():
        attendance = mark_attendance_db('ST001', method='auto', status='present')
        
        assert attendance is not None
        assert attendance.student_id == 'ST001'
        assert attendance.status == 'present'
        assert attendance.method == 'auto'
        assert attendance.date == datetime.now().strftime('%Y-%m-%d')


def test_mark_attendance_duplicate_prevention(client, test_student):
    """Test that duplicate attendance for same date is prevented."""
    with app.app_context():
        # Mark attendance first time
        attendance1 = mark_attendance_db('ST001', method='auto', status='present')
        assert attendance1 is not None
        
        # Try to mark again on the same day
        attendance2 = mark_attendance_db('ST001', method='auto', status='present')
        
        # Should return the existing record (not create duplicate)
        assert attendance2.id == attendance1.id
        
        # Verify only one record exists for today
        today = datetime.now().strftime('%Y-%m-%d')
        count = Attendance.query.filter_by(
            student_id='ST001',
            date=today
        ).count()
        assert count == 1


def test_mark_attendance_update_existing(client, test_student):
    """Test updating existing attendance record."""
    with app.app_context():
        # Mark as present
        attendance1 = mark_attendance_db('ST001', method='auto', status='present')
        
        # Update to absent
        attendance2 = mark_attendance_db('ST001', method='manual', status='absent')
        
        # Should be same record
        assert attendance2.id == attendance1.id
        assert attendance2.status == 'absent'
        assert attendance2.method == 'manual'


def test_multiple_students_same_day(client):
    """Test marking attendance for multiple students on same day."""
    with app.app_context():
        # Create multiple students
        students = [
            Student(student_id='ST001', name='Student 1'),
            Student(student_id='ST002', name='Student 2'),
            Student(student_id='ST003', name='Student 3')
        ]
        for s in students:
            db.session.add(s)
        db.session.commit()
        
        # Mark attendance for all
        for student in students:
            mark_attendance_db(student.student_id, method='auto', status='present')
        
        # Verify all have attendance records
        today = datetime.now().strftime('%Y-%m-%d')
        count = Attendance.query.filter_by(date=today).count()
        assert count == 3

