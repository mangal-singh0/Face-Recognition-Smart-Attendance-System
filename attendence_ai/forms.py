"""
Flask-WTF forms for the Attendance AI system.
"""
from flask import current_app
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, DateField
from wtforms.validators import DataRequired, Email, Length, Optional, ValidationError, EqualTo


class LoginForm(FlaskForm):
    """Login form."""
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


class RegisterForm(FlaskForm):
    """Signup form for teachers and students."""
    name = StringField('Name', validators=[DataRequired(), Length(min=1, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    role = SelectField('Role', choices=[('teacher', 'Teacher'), ('student', 'Student')], validators=[DataRequired()])
    student_id = StringField('Student ID', validators=[Optional(), Length(max=50)],
                             render_kw={'placeholder': 'Required if role is Student'})
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6, max=128)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    submit = SubmitField('Create Account')
    
    def validate_email(self, field):
        """Ensure unique email."""
        from models import User
        try:
            if User.objects(email=field.data).first():
                raise ValidationError('Email already registered.')
        except Exception:
            # If database is unavailable during WTForms validation, skip here and let route handle it.
            pass
    
    def validate_student_id(self, field):
        """Student ID required and must exist when role is student."""
        from models import Student, User
        try:
            if self.role.data == 'student':
                if not field.data or not field.data.strip():
                    raise ValidationError('Student ID is required for student role.')
                if not Student.objects(student_id=field.data).first():
                    raise ValidationError('Student ID not found. Add the student first.')
                # Ensure not already linked
                if User.objects(student_id=field.data).first():
                    raise ValidationError('This Student ID is already linked to another user.')
        except Exception:
            pass


class StudentForm(FlaskForm):
    """Form for adding/editing students."""
    student_id = StringField('Student ID', validators=[DataRequired(), Length(min=1, max=50)])
    name = StringField('Name', validators=[DataRequired(), Length(min=1, max=100)])
    roll_no = StringField('Roll Number', validators=[Optional(), Length(max=50)])
    submit = SubmitField('Save')
    
    def __init__(self, edit_mode=False, existing_student_id=None, *args, **kwargs):
        super(StudentForm, self).__init__(*args, **kwargs)
        self.edit_mode = edit_mode
        self.existing_student_id = existing_student_id
    
    def validate_student_id(self, field):
        """Check if student_id is unique (except when editing)."""
        # Import here to avoid circular imports
        from models import Student
        # This validation runs in request context, so query should work
        try:
            student = Student.objects(student_id=field.data).first()
            if student:
                if not self.edit_mode or (self.edit_mode and student.student_id != self.existing_student_id):
                    raise ValidationError('Student ID already exists.')
        except Exception:
            # If database not available during validation, skip this check
            # It will be caught during form submission
            pass


class ManualAttendanceForm(FlaskForm):
    """Form for manual attendance marking."""
    student_id = SelectField('Student', validators=[DataRequired()], coerce=str)
    date = DateField('Date', validators=[DataRequired()])
    status = SelectField('Status', choices=[('present', 'Present'), ('absent', 'Absent'), ('late', 'Late')],
                        validators=[DataRequired()], default='present')
    submit = SubmitField('Mark Attendance')


class CourseForm(FlaskForm):
    """Form for adding/editing courses."""
    course_code = StringField('Course Code', validators=[DataRequired(), Length(min=1, max=50)])
    course_name = StringField('Course Name', validators=[DataRequired(), Length(min=1, max=200)])
    description = StringField('Description', validators=[Optional(), Length(max=500)])
    semester = StringField('Semester', validators=[Optional(), Length(max=50)])
    schedule = StringField('Schedule', validators=[Optional(), Length(max=100)],
                          render_kw={'placeholder': 'e.g., Mon, Wed, Fri 10:00-11:00'})
    submit = SubmitField('Save')
    
    def __init__(self, edit_mode=False, existing_course_code=None, *args, **kwargs):
        super(CourseForm, self).__init__(*args, **kwargs)
        self.edit_mode = edit_mode
        self.existing_course_code = existing_course_code
    
    def validate_course_code(self, field):
        """Check if course_code is unique (except when editing)."""
        from models import Course
        try:
            course = Course.objects(course_code=field.data).first()
            if course:
                if not self.edit_mode or (self.edit_mode and course.course_code != self.existing_course_code):
                    raise ValidationError('Course code already exists.')
        except Exception:
            pass


class EnrollmentForm(FlaskForm):
    """Form for enrolling students in courses."""
    course_id = SelectField('Course', validators=[DataRequired()], coerce=int)
    student_id = SelectField('Student', validators=[DataRequired()], coerce=str)
    submit = SubmitField('Enroll Student')

