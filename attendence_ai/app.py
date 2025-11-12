"""
Main Flask application for the Attendance AI system.
"""
import os
from datetime import datetime, timedelta
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, Response, abort
from flask_cors import CORS
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash, generate_password_hash
from mongoengine import connect
import cv2
import numpy as np
from models import db, User, Student, Attendance, SessionLog, Course, Enrollment
from forms import LoginForm, RegisterForm, StudentForm, ManualAttendanceForm, CourseForm, EnrollmentForm
from utils import teacher_required, student_required, ensure_dir, get_dataset_path, get_encodings_path
from recognition import recognizer
import csv
from io import StringIO

app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Enable CORS for API endpoints (if running frontend on different port)
CORS(app, resources={r"/api/*": {"origins": "*"}})

# MongoDB Configuration
MONGODB_USERNAME = os.environ.get('MONGODB_USERNAME', 'root')
MONGODB_PASSWORD = os.environ.get('MONGODB_PASSWORD', 'root123')
MONGODB_HOST = os.environ.get('MONGODB_HOST', 'localhost')
MONGODB_PORT = os.environ.get('MONGODB_PORT', '27017')
MONGODB_DB = os.environ.get('MONGODB_DB', 'attendance_ai')

# Connect MongoEngine directly
# Try connections in order: no auth -> local -> with auth
connection_established = False

# First try: Local connection without authentication (most common for development)
try:
    connect(db=MONGODB_DB, host=f'mongodb://{MONGODB_HOST}:{MONGODB_PORT}/{MONGODB_DB}', alias='default')
    # Test the connection by trying a simple query
    try:
        User.objects().limit(1).count()
        connection_established = True
        print(f"✅ Connected to MongoDB (no auth) at {MONGODB_HOST}:{MONGODB_PORT}/{MONGODB_DB}")
    except:
        # Connection might work but query failed, try next method
        raise
except Exception as e1:
    # Second try: With authentication
    try:
        connect(
            db=MONGODB_DB,
            host=f'mongodb://{MONGODB_USERNAME}:{MONGODB_PASSWORD}@{MONGODB_HOST}:{MONGODB_PORT}/{MONGODB_DB}?authSource=admin',
            alias='default'
        )
        # Test the connection
        try:
            User.objects().limit(1).count()
            connection_established = True
            print(f"✅ Connected to MongoDB (with auth) at {MONGODB_HOST}:{MONGODB_PORT}/{MONGODB_DB}")
        except:
            raise
    except Exception as e2:
        # Third try: Default local connection
        try:
            connect(db=MONGODB_DB, alias='default')
            try:
                User.objects().limit(1).count()
                connection_established = True
                print(f"✅ Connected to MongoDB (default) at {MONGODB_DB}")
            except:
                raise
        except Exception as e3:
            print(f"⚠️  MongoDB connection warning: {e3}")
            print(f"   Attempting simple connection without test...")
            # Final attempt - simple connection
            try:
                connect(db=MONGODB_DB, host=f'mongodb://{MONGODB_HOST}:{MONGODB_PORT}/{MONGODB_DB}', alias='default')
            except Exception as e4:
                print(f"❌ Could not connect to MongoDB: {e4}")
                print(f"   Please ensure MongoDB is running and accessible")
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'


@login_manager.user_loader
def load_user(user_id):
    try:
        return User.objects(id=user_id).first()
    except Exception as e:
        app.logger.error(f"Error loading user: {e}")
        return None


# Global video capture (will be initialized when needed)
video_capture = None
frame_count = 0


def init_video_capture():
    """Initialize video capture."""
    global video_capture
    if video_capture is None:
        video_capture = cv2.VideoCapture(0)
        if not video_capture.isOpened():
            # Try different camera indices
            for i in range(1, 5):
                video_capture = cv2.VideoCapture(i)
                if video_capture.isOpened():
                    break
    return video_capture


def mark_attendance_db(student_id, method='auto', status='present'):
    """Mark attendance for a student (prevents duplicates for same date)."""
    today = datetime.now().strftime('%Y-%m-%d')
    time_str = datetime.now().strftime('%H:%M:%S')
    
    # Check if already marked today
    existing = Attendance.objects(student_id=student_id, date=today).first()
    if existing:
        # Update existing record
        existing.time = time_str
        existing.status = status
        existing.method = method
        existing.save()
        return existing
    
    # Create new attendance record
    attendance = Attendance(
        student_id=student_id,
        date=today,
        time=time_str,
        status=status,
        method=method
    )
    attendance.save()
    return attendance


def generate_frames():
    """Generate video frames with face recognition."""
    global frame_count, video_capture
    cap = init_video_capture()
    
    if not cap or not cap.isOpened():
        # Return error frame
        error_frame = cv2.imread('static/no_camera.jpg') if os.path.exists('static/no_camera.jpg') else None
        if error_frame is None:
            error_frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(error_frame, "Camera not available", (50, 240),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        ret, buffer = cv2.imencode('.jpg', error_frame)
        frame = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')
        return
    
    # Load encodings if not loaded
    if not recognizer.loaded:
        recognizer.load_encodings()
    
    today = datetime.now().strftime('%Y-%m-%d')
    recognized_today = set()  # Track recognized students for today
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Process every Nth frame for performance
            if frame_count % 2 == 0:
                if recognizer.loaded:
                    results = recognizer.recognize_faces(frame)
                    frame = recognizer.draw_results(frame, results)
                    
                    # Mark attendance for recognized students
                    for student_id, confidence, _ in results:
                        # Check if already marked today (to avoid duplicate DB checks)
                        today_date = datetime.now().strftime('%Y-%m-%d')
                        if student_id not in recognized_today:
                            # Check if student exists and not already marked today
                            student = Student.objects(student_id=student_id).first()
                            if student:
                                # Check if already marked today
                                existing = Attendance.objects(
                                    student_id=student_id,
                                    date=today_date
                                ).first()
                                if not existing:
                                    try:
                                        mark_attendance_db(student_id, method='auto', status='present')
                                        recognized_today.add(student_id)
                                        
                                        # Log recognition
                                        log = SessionLog(
                                            student_id=student_id,
                                            recognized=True,
                                            confidence=confidence
                                        )
                                        log.save()
                                    except Exception as e:
                                        app.logger.error(f"Error marking attendance: {e}")
                                else:
                                    recognized_today.add(student_id)  # Already marked, track it
                else:
                    frame = recognizer.draw_no_encodings_message(frame)
            
            # Draw timestamp
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            cv2.putText(frame, timestamp, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Encode frame
            ret, buffer = cv2.imencode('.jpg', frame)
            frame_bytes = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
    except GeneratorExit:
        # Client disconnected, cleanup
        pass
    except Exception as e:
        app.logger.error(f"Error in video stream: {e}")
    finally:
        # Note: We don't release the camera here as it might be used by other requests
        # In production, consider using a camera manager with proper cleanup
        pass


# Routes
@app.route('/')
def index():
    """Home page - redirect to login or dashboard."""
    if current_user.is_authenticated:
        if current_user.role == 'teacher':
            return redirect(url_for('teacher_dashboard'))
        else:
            return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page."""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        try:
            user = User.objects(email=form.email.data).first()
            if user and check_password_hash(user.password_hash, form.password.data):
                login_user(user)
                next_page = request.args.get('next')
                return redirect(next_page) if next_page else redirect(url_for('index'))
            else:
                flash('Invalid email or password.', 'error')
        except Exception as e:
            app.logger.error(f"Database error during login: {e}")
            flash('Database connection error. Please check MongoDB configuration.', 'error')
    
    return render_template('login.html', form=form)


@app.route('/register', methods=['GET', 'POST'])
def register():
    """Signup page for teachers and students."""
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        try:
            # Enforce student_id requirement for student role
            role = form.role.data
            student_id = form.student_id.data.strip() if form.student_id.data else None
            if role == 'student':
                if not student_id:
                    flash('Student ID is required for student role.', 'error')
                    return render_template('register.html', form=form)
                # Verify student exists
                if not Student.objects(student_id=student_id).first():
                    flash('Student ID not found. Please add the student first.', 'error')
                    return render_template('register.html', form=form)
                # Ensure not already used
                if User.objects(student_id=student_id).first():
                    flash('Student ID already linked to another user.', 'error')
                    return render_template('register.html', form=form)
            
            if User.objects(email=form.email.data).first():
                flash('Email already registered.', 'error')
                return render_template('register.html', form=form)
            
            user = User(
                email=form.email.data,
                name=form.name.data,
                password_hash=generate_password_hash(form.password.data),
                role=role,
                student_id=student_id if role == 'student' else None
            )
            user.save()
            flash('Account created successfully. You can now log in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            app.logger.error(f"Error during registration: {e}")
            flash('Registration failed due to a server/database error.', 'error')
    
    return render_template('register.html', form=form)


@app.route('/logout')
@login_required
def logout():
    """Logout."""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


@app.route('/teacher')
@login_required
@teacher_required
def teacher_dashboard():
    """Teacher dashboard."""
    today = datetime.now().strftime('%Y-%m-%d')
    
    # Get today's attendance stats
    total_students = Student.objects.count()
    present_count = Attendance.objects(date=today, status='present').count()
    absent_count = total_students - present_count
    
    # Get recent recognitions (last hour)
    one_hour_ago = datetime.now() - timedelta(hours=1)
    recent_logs = SessionLog.objects(
        timestamp__gte=one_hour_ago,
        recognized=True
    ).order_by('-timestamp').limit(20)
    # Prepare simple, template-safe data
    recent_logs_data = []
    for log in recent_logs:
        try:
            time_str = log.timestamp.strftime('%H:%M:%S') if getattr(log, 'timestamp', None) else 'N/A'
        except Exception:
            time_str = 'N/A'
        confidence_str = f"{getattr(log, 'confidence', 0.0):.2f}" if getattr(log, 'confidence', None) is not None else 'N/A'
        recent_logs_data.append({
            'student_id': getattr(log, 'student_id', ''),
            'time': time_str,
            'confidence_str': confidence_str
        })
    
    # Get attendance data for chart (last 30 days)
    chart_data = []
    for i in range(30):
        date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        present = Attendance.objects(date=date, status='present').count()
        percentage = (present / total_students * 100) if total_students > 0 else 0
        chart_data.append({'date': date, 'percentage': round(percentage, 2)})
    chart_data.reverse()
    chart_labels = [d['date'] for d in chart_data]
    chart_values = [d['percentage'] for d in chart_data]
    
    return render_template('teacher_dashboard.html',
                         total_students=total_students,
                         present_count=present_count,
                         absent_count=absent_count,
                         recent_logs_data=recent_logs_data,
                         chart_labels=chart_labels,
                         chart_values=chart_values)


@app.route('/teacher/start_attendance')
@login_required
@teacher_required
def start_attendance():
    """Start attendance page with live video stream."""
    # Ensure encodings are loaded
    encodings_path = get_encodings_path()
    if not os.path.exists(encodings_path):
        flash('Encodings not found! Please run train_encodings.py first.', 'error')
    
    return render_template('start_attendance.html')


@app.route('/video_feed')
@login_required
@teacher_required
def video_feed():
    """Video streaming route."""
    return Response(generate_frames(),
                   mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/teacher/students', methods=['GET', 'POST'])
@login_required
@teacher_required
def students_list():
    """List and manage students."""
    form = StudentForm()
    
    if form.validate_on_submit():
        student_id = form.student_id.data
        student = Student.objects(student_id=student_id).first()
        
        if student:
            # Update existing
            student.name = form.name.data
            student.roll_no = form.roll_no.data
            student.save()
            flash('Student updated successfully.', 'success')
        else:
            # Create new
            student = Student(
                student_id=student_id,
                name=form.name.data,
                roll_no=form.roll_no.data
            )
            student.save()
            
            # Create dataset directory
            dataset_path = get_dataset_path()
            student_dir = os.path.join(dataset_path, student_id)
            ensure_dir(student_dir)
            
            flash('Student added successfully. Please capture images using capture_images.py', 'success')
        
        return redirect(url_for('students_list'))
    
    students = Student.objects.order_by('+student_id')
    return render_template('students_list.html', students=students, form=form)


@app.route('/teacher/students/<student_id>/delete', methods=['POST'])
@login_required
@teacher_required
def delete_student(student_id):
    """Delete a student."""
    student = Student.objects(student_id=student_id).first()
    if not student:
        abort(404)
    student.delete()
    flash('Student deleted successfully.', 'success')
    return redirect(url_for('students_list'))


@app.route('/teacher/mark_manual', methods=['GET', 'POST'])
@login_required
@teacher_required
def mark_manual():
    """Manual attendance marking."""
    form = ManualAttendanceForm()
    form.student_id.choices = [(s.student_id, f"{s.name} ({s.student_id})") 
                               for s in Student.objects.order_by('+name')]
    
    # Set default date to today
    if not form.date.data:
        form.date.data = datetime.now().date()
    
    if form.validate_on_submit():
        date_str = form.date.data.strftime('%Y-%m-%d')
        time_str = datetime.now().strftime('%H:%M:%S')
        
        # Check if exists
        existing = Attendance.objects(
            student_id=form.student_id.data,
            date=date_str
        ).first()
        
        if existing:
            existing.time = time_str
            existing.status = form.status.data
            existing.method = 'manual'
            existing.save()
            flash('Attendance updated.', 'success')
        else:
            attendance = Attendance(
                student_id=form.student_id.data,
                date=date_str,
                time=time_str,
                status=form.status.data,
                method='manual'
            )
            attendance.save()
            flash('Attendance marked.', 'success')
        
        return redirect(url_for('mark_manual'))
    
    return render_template('mark_manual.html', form=form)


@app.route('/student')
@login_required
@student_required
def student_dashboard():
    """Student dashboard."""
    student_id = current_user.student_id
    
    # Get last 30 days of attendance
    date_from = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    attendances = Attendance.objects(
        student_id=student_id,
        date__gte=date_from
    ).order_by('-date', '-time')
    
    return render_template('student_view.html', attendances=attendances)


@app.route('/api/attendance')
@login_required
def api_attendance():
    """API endpoint for attendance data (JSON/CSV export)."""
    student_id = request.args.get('student_id')
    date_from = request.args.get('date_from')
    date_to = request.args.get('date_to', datetime.now().strftime('%Y-%m-%d'))
    format_type = request.args.get('format', 'json')
    
    # Security: Students can only view their own attendance
    if current_user.role == 'student':
        student_id = current_user.student_id
    elif current_user.role != 'teacher':
        abort(403)
    
    query_params = {}
    if student_id:
        query_params['student_id'] = student_id
    if date_from:
        query_params['date__gte'] = date_from
    if date_to:
        query_params['date__lte'] = date_to
    
    attendances = Attendance.objects(**query_params).order_by('-date', '-time')
    
    if format_type == 'csv':
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(['Student ID', 'Date', 'Time', 'Status', 'Method'])
        for att in attendances:
            writer.writerow([att.student_id, att.date, att.time, att.status, att.method])
        
        return Response(
            output.getvalue(),
            mimetype='text/csv',
            headers={'Content-Disposition': f'attachment; filename=attendance_{date_from}_{date_to}.csv'}
        )
    else:
        # JSON format
        data = [{
            'id': att.id,
            'student_id': att.student_id,
            'date': att.date,
            'time': att.time,
            'status': att.status,
            'method': att.method
        } for att in attendances]
        return jsonify(data)


@app.route('/teacher/attendance/view')
@login_required
@teacher_required
def view_attendance():
    """View attendance records."""
    date_from = request.args.get('date_from', (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'))
    date_to = request.args.get('date_to', datetime.now().strftime('%Y-%m-%d'))
    student_id = request.args.get('student_id', '')
    
    query_params = {'date__gte': date_from, 'date__lte': date_to}
    if student_id:
        query_params['student_id'] = student_id
    
    attendances = Attendance.objects(**query_params).order_by('-date', '-time')
    students = Student.objects.order_by('+name')
    
    return render_template('view_attendance.html', attendances=attendances, 
                         students=students, date_from=date_from, date_to=date_to)


@app.cli.command('create-teacher')
def create_teacher():
    """Create a teacher user via CLI."""
    import getpass
    email = input('Email: ')
    name = input('Name: ')
    password = getpass.getpass('Password: ')
    password_confirm = getpass.getpass('Confirm Password: ')
    
    if password != password_confirm:
        print('Passwords do not match!')
        return
    
    if User.objects(email=email).first():
        print('User already exists!')
        return
    
    user = User(
        email=email,
        name=name,
        password_hash=generate_password_hash(password),
        role='teacher'
    )
    user.save()
    print(f'Teacher {email} created successfully!')


# ============================================================================
# FEATURE 2: COURSE MANAGEMENT ROUTES
# ============================================================================

@app.route('/teacher/courses', methods=['GET', 'POST'])
@login_required
@teacher_required
def courses_list():
    """List and manage courses."""
    form = CourseForm()
    
    if form.validate_on_submit():
        course_code = form.course_code.data
        course = Course.objects(course_code=course_code).first()
        
        if course:
            # Update existing
            course.course_name = form.course_name.data
            course.description = form.description.data
            course.semester = form.semester.data
            course.schedule = form.schedule.data
            course.save()
            flash('Course updated successfully.', 'success')
        else:
            # Create new
            course = Course(
                course_code=course_code,
                course_name=form.course_name.data,
                description=form.description.data,
                teacher_id=str(current_user.id),
                semester=form.semester.data,
                schedule=form.schedule.data
            )
            course.save()
            flash('Course added successfully.', 'success')
        
        return redirect(url_for('courses_list'))
    
    # Get courses for current teacher
    courses = Course.objects(teacher_id=str(current_user.id)).order_by('+course_code')
    return render_template('courses_list.html', courses=courses, form=form)


@app.route('/teacher/courses/<course_id>/delete', methods=['POST'])
@login_required
@teacher_required
def delete_course(course_id):
    """Delete a course."""
    from bson import ObjectId
    try:
        course = Course.objects(id=ObjectId(course_id)).first()
    except:
        course = Course.objects(id=course_id).first()
    
    if not course:
        abort(404)
    # Security: Only allow deleting own courses
    if course.teacher_id != str(current_user.id):
        abort(403)
    course.delete()
    flash('Course deleted successfully.', 'success')
    return redirect(url_for('courses_list'))


@app.route('/teacher/courses/<course_id>/enrollments', methods=['GET', 'POST'])
@login_required
@teacher_required
def course_enrollments(course_id):
    """Manage enrollments for a course."""
    from bson import ObjectId
    try:
        course = Course.objects(id=ObjectId(course_id)).first()
    except:
        course = Course.objects(id=course_id).first()
    
    if not course:
        abort(404)
    # Security: Only allow managing own courses
    if course.teacher_id != str(current_user.id):
        abort(403)
    
    form = EnrollmentForm()
    teacher_courses = Course.objects(teacher_id=str(current_user.id))
    form.course_id.choices = [(str(c.id), f"{c.course_code} - {c.course_name}") 
                              for c in teacher_courses]
    form.course_id.data = str(course.id)
    form.student_id.choices = [(s.student_id, f"{s.name} ({s.student_id})") 
                               for s in Student.objects.order_by('+name')]
    
    if form.validate_on_submit():
        # Check if already enrolled
        existing = Enrollment.objects(
            course_id=str(form.course_id.data),
            student_id=form.student_id.data
        ).first()
        
        if existing:
            flash('Student is already enrolled in this course.', 'error')
        else:
            enrollment = Enrollment(
                course_id=str(form.course_id.data),
                student_id=form.student_id.data,
                status='active'
            )
            enrollment.save()
            flash('Student enrolled successfully.', 'success')
        return redirect(url_for('course_enrollments', course_id=course_id))
    
    enrollments = Enrollment.objects(course_id=str(course.id))
    # Get student details for each enrollment
    enrollments_with_students = []
    for enrollment in enrollments:
        student = Student.objects(student_id=enrollment.student_id).first()
        enrollments_with_students.append({
            'enrollment': enrollment,
            'student': student
        })
    return render_template('course_enrollments.html', course=course, enrollments=enrollments_with_students, form=form)


@app.route('/teacher/enrollments/<enrollment_id>/delete', methods=['POST'])
@login_required
@teacher_required
def delete_enrollment(enrollment_id):
    """Delete an enrollment."""
    from bson import ObjectId
    try:
        enrollment = Enrollment.objects(id=ObjectId(enrollment_id)).first()
    except:
        enrollment = Enrollment.objects(id=enrollment_id).first()
    
    if not enrollment:
        abort(404)
    
    try:
        course = Course.objects(id=ObjectId(enrollment.course_id)).first()
    except:
        course = Course.objects(id=enrollment.course_id).first()
    
    if not course:
        abort(404)
    # Security: Only allow managing own courses
    if course.teacher_id != str(current_user.id):
        abort(403)
    enrollment.delete()
    flash('Enrollment removed successfully.', 'success')
    return redirect(url_for('course_enrollments', course_id=str(course.id)))


@app.route('/student/courses')
@login_required
@student_required
def student_courses():
    """Student view of enrolled courses."""
    student_id = current_user.student_id
    enrollments = Enrollment.objects(student_id=student_id, status='active')
    # Get course details for each enrollment
    enrollments_with_courses = []
    for enrollment in enrollments:
        try:
            from bson import ObjectId
            course = Course.objects(id=ObjectId(enrollment.course_id)).first()
        except:
            course = Course.objects(id=enrollment.course_id).first()
        enrollments_with_courses.append({
            'enrollment': enrollment,
            'course': course
        })
    return render_template('student_courses.html', enrollments_with_courses=enrollments_with_courses)


@app.cli.command('init-db')
def init_db():
    """Initialize the database (MongoDB collections are created automatically)."""
    # MongoDB collections are created automatically on first document insertion
    # Indexes are created automatically by MongoEngine based on meta definitions
    print('Database initialized! Collections and indexes will be created automatically on first use.')


if __name__ == '__main__':
    import sys
    
    with app.app_context():
        # MongoDB collections are created automatically
        # Ensure indexes are created
        try:
            # Create indexes - MongoEngine creates indexes automatically on first use
            # But we can ensure they exist by accessing the meta indexes
            User._meta.get('indexes', [])
            Student._meta.get('indexes', [])
            Attendance._meta.get('indexes', [])
            Course._meta.get('indexes', [])
            Enrollment._meta.get('indexes', [])
            SessionLog._meta.get('indexes', [])
        except Exception as e:
            print(f"Note: Index creation: {e}")
        ensure_dir(get_dataset_path())
    
    # Get port from environment variable or command line argument
    # Default: 5000 for full app, 8000 for backend API only
    port = int(os.environ.get('PORT', 5000))
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
        except ValueError:
            pass
    
    # Get mode from environment or command line
    mode = os.environ.get('MODE', 'full')  # 'full' or 'api'
    if len(sys.argv) > 2:
        mode = sys.argv[2]
    
    if mode == 'api':
        print(f"🚀 Starting BACKEND API server on port {port}")
        print(f"   API endpoints available at: http://localhost:{port}/api/*")
    else:
        print(f"🚀 Starting FULL application (Frontend + Backend) on port {port}")
        print(f"   Frontend: http://localhost:{port}")
        print(f"   API: http://localhost:{port}/api/*")
    
    app.run(debug=True, host='0.0.0.0', port=port)

    