"""
Database models for the Attendance AI system using MongoDB.
"""
from datetime import datetime
from flask_login import UserMixin
from mongoengine import connect, Document, StringField, IntField, DateTimeField, BooleanField, FloatField, ListField, ReferenceField, DictField

# db is a placeholder - we'll connect MongoEngine directly in app.py
# This maintains compatibility with existing code that uses db.Document
# For models, we'll use Document directly, but keep db for compatibility
db = type('db', (), {'Document': Document})()


class User(UserMixin, db.Document):
    """User model for authentication (teacher and student)."""
    meta = {
        'collection': 'users',
        'auto_create_index': False
    }
    
    email = StringField(required=True, unique=True)
    name = StringField(required=True, max_length=100)
    password_hash = StringField(required=True, max_length=255)
    role = StringField(required=True, max_length=20)  # 'teacher' or 'student'
    student_id = StringField(max_length=50, unique=True, sparse=True)
    created_at = DateTimeField(default=datetime.utcnow)
    
    def get_id(self):
        """Return the id as string for Flask-Login."""
        return str(self.id)
    
    def __repr__(self):
        return f'<User {self.email} ({self.role})>'


class Student(db.Document):
    """Student profile model."""
    meta = {
        'collection': 'students',
        'auto_create_index': False
    }
    
    student_id = StringField(required=True, unique=True, primary_key=True, max_length=50)
    name = StringField(required=True, max_length=100)
    roll_no = StringField(max_length=50)
    meta_info = DictField()  # Using meta_info instead of meta to avoid conflict
    created_at = DateTimeField(default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Student {self.student_id}: {self.name}>'


class Attendance(db.Document):
    """Attendance records."""
    meta = {
        'collection': 'attendances',
        'auto_create_index': False,
        'indexes': [
            'student_id',
            'date',
            ('student_id', 'date'),  # Compound index for unique constraint
        ]
    }
    
    student_id = StringField(required=True, max_length=50)
    date = StringField(required=True, max_length=10)  # YYYY-MM-DD
    time = StringField(required=True, max_length=8)  # HH:MM:SS
    status = StringField(required=True, max_length=20, default='present')  # 'present', 'absent', 'late'
    method = StringField(required=True, max_length=20, default='auto')  # 'auto', 'manual'
    created_at = DateTimeField(default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Attendance {self.student_id} on {self.date} ({self.status})>'


class SessionLog(db.Document):
    """Session logs for recognition analytics."""
    meta = {
        'collection': 'session_logs',
        'auto_create_index': False,
        'indexes': [
            'timestamp',
            'student_id',
        ]
    }
    
    timestamp = DateTimeField(required=True, default=datetime.utcnow)
    student_id = StringField(max_length=50)
    recognized = BooleanField(required=True, default=False)
    confidence = FloatField()
    
    def __repr__(self):
        return f'<SessionLog {self.student_id} at {self.timestamp} (recognized: {self.recognized})>'


class Course(db.Document):
    """Course/Class model - Feature 2: Course Management."""
    meta = {
        'collection': 'courses',
        'auto_create_index': False,
        'indexes': [
            'course_code',
            'teacher_id',
        ]
    }
    
    course_code = StringField(required=True, unique=True, max_length=50)
    course_name = StringField(required=True, max_length=200)
    description = StringField()
    teacher_id = StringField(required=True)  # Storing as string (ObjectId as string)
    semester = StringField(max_length=50)
    schedule = StringField(max_length=100)  # e.g., "Mon, Wed, Fri 10:00-11:00"
    created_at = DateTimeField(default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Course {self.course_code}: {self.course_name}>'


class Enrollment(db.Document):
    """Student enrollment in courses."""
    meta = {
        'collection': 'enrollments',
        'auto_create_index': False,
        'indexes': [
            'course_id',
            'student_id',
            ('course_id', 'student_id'),  # Compound index for unique constraint
        ]
    }
    
    course_id = StringField(required=True)  # Storing as string (ObjectId as string)
    student_id = StringField(required=True, max_length=50)
    enrolled_date = DateTimeField(default=datetime.utcnow)
    status = StringField(required=True, max_length=20, default='active')  # 'active', 'completed', 'dropped'
    
    def __repr__(self):
        return f'<Enrollment {self.student_id} in Course {self.course_id}>'
