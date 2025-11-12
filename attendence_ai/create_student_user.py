"""
Script to create a student user account.
Usage: python create_student_user.py
"""
import sys
import getpass
from app import app, db
from models import User, Student
from werkzeug.security import generate_password_hash


def create_student_user():
    """Create a student user interactively."""
    with app.app_context():
        print("Create Student User")
        print("=" * 40)
        
        email = input("Email: ").strip()
        if not email:
            print("Email is required!")
            return
        
        # Check if user exists
        if User.query.filter_by(email=email).first():
            print("User with this email already exists!")
            return
        
        name = input("Name: ").strip()
        if not name:
            print("Name is required!")
            return
        
        student_id = input("Student ID: ").strip()
        if not student_id:
            print("Student ID is required!")
            return
        
        # Check if student exists in Student table
        student = Student.query.filter_by(student_id=student_id).first()
        if not student:
            print(f"Student with ID {student_id} not found in database!")
            print("Please add the student first using the web interface.")
            return
        
        # Check if student_id is already used by another user
        if User.query.filter_by(student_id=student_id).first():
            print("Student ID already associated with another user!")
            return
        
        password = getpass.getpass("Password: ")
        if not password:
            print("Password is required!")
            return
        
        password_confirm = getpass.getpass("Confirm Password: ")
        if password != password_confirm:
            print("Passwords do not match!")
            return
        
        # Create user
        user = User(
            email=email,
            name=name,
            password_hash=generate_password_hash(password),
            role='student',
            student_id=student_id
        )
        
        db.session.add(user)
        db.session.commit()
        
        print(f"\nStudent user created successfully!")
        print(f"Email: {email}")
        print(f"Student ID: {student_id}")
        print(f"Name: {name}")


if __name__ == '__main__':
    create_student_user()

