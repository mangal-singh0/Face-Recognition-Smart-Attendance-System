# Attendance AI - Smart Attendance System

A complete Flask-based web application for automated attendance marking using face recognition technology. The system allows teachers to mark attendance automatically through real-time face recognition and provides students with access to view their attendance records.

## Features

- **Face Recognition**: Automated attendance marking using real-time face recognition
- **Role-Based Access**: Separate dashboards for teachers and students
- **Real-Time Video Stream**: Live video feed with face detection and recognition overlays
- **Manual Attendance**: Teachers can manually mark or correct attendance records
- **Student Management**: Add, edit, and manage student profiles
- **Attendance Reports**: View attendance statistics, charts, and export data to CSV
- **Secure Authentication**: Password hashing and session management
- **Duplicate Prevention**: Automatic prevention of duplicate attendance entries

## Tech Stack

- **Backend**: Python 3.10+, Flask, Flask-Login, Flask-WTF, SQLAlchemy
- **Face Recognition**: face_recognition (dlib), OpenCV
- **Database**: SQLite (default, PostgreSQL supported)
- **Frontend**: Bootstrap 5, Chart.js
- **Testing**: pytest

## Prerequisites

- Python 3.10 or higher
- Webcam for face capture and recognition
- System dependencies for dlib and OpenCV (see installation section)

## Installation

### 1. Clone or Navigate to Project Directory

```bash
cd attendence_ai
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install System Dependencies (Linux)

For dlib and OpenCV, you may need to install system libraries:

```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install -y build-essential cmake
sudo apt-get install -y libopenblas-dev liblapack-dev
sudo apt-get install -y libx11-dev libgtk-3-dev
sudo apt-get install -y python3-dev

# For video codec support
sudo apt-get install -y libavcodec-dev libavformat-dev libswscale-dev
```

### 4. Install Python Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Note**: Installing `dlib` and `face-recognition` may take several minutes. If you encounter issues:

- For dlib: You may need to compile from source or use pre-built wheels
- For face-recognition: Ensure dlib is installed first

### 5. Environment Configuration

Create a `.env` file (copy from `.env.example`):

```bash
cp .env.example .env
```

Edit `.env` and set:

```env
SECRET_KEY=your-secret-key-here-change-in-production
DATABASE_URL=sqlite:///attendance.db
```

Generate a secret key:

```python
import secrets
print(secrets.token_hex(32))
```

### 6. Initialize Database

```bash
flask init-db
```

Or using Python:

```bash
python -c "from app import app, db; app.app_context().push(); db.create_all()"
```

### 7. Create a Teacher User

```bash
flask create-teacher
```

Follow the prompts to enter email, name, and password.

Alternatively, you can create a student user account using:

```bash
python create_student_user.py
```

**Note**: Student users require that the student profile already exists in the database (created via web interface).

## Usage

### 1. Start the Application

```bash
python app.py
```

Or using Flask:

```bash
export FLASK_APP=app.py
flask run
```

The application will be available at `http://localhost:5000`

### 2. Add Students

1. Log in as a teacher
2. Go to **Students** → **Manage Students**
3. Add a new student with:
   - Student ID (unique identifier)
   - Name
   - Roll Number (optional)

### 3. Capture Face Images

For each student, capture face images using the capture script:

```bash
python capture_images.py <student_id> -n 30
```

**Parameters:**
- `student_id`: The student ID (must match the one in the database)
- `-n, --num-images`: Number of images to capture (default: 30)
- `-d, --dataset-path`: Dataset directory path (default: dataset)
- `--delay`: Delay between frames in milliseconds (default: 100)

**Instructions:**
- Position the student in front of the webcam
- Press **SPACE** to capture an image (face detection helps align)
- Capture multiple images from different angles and lighting
- Press **Q** to quit early

Images will be saved to `dataset/<student_id>/`

### 4. Train Face Encodings

After capturing images for all students, generate face encodings:

```bash
python train_encodings.py
```

**Options:**
```bash
python train_encodings.py [dataset_path] [output_path]
```

This will:
- Process all images in the dataset directory
- Generate face encodings for each student
- Save encodings to `dataset/encodings.pkl`

**Important**: Re-run `train_encodings.py` whenever you add new students or update images.

### 5. Start Attendance Recognition

1. Log in as a teacher
2. Go to **Start Attendance**
3. The live video stream will start automatically
4. When a recognized student appears, attendance is automatically marked
5. Each student can only be marked once per day (duplicates are prevented)

### 6. View Attendance

**Teacher:**
- Dashboard: Overview of today's attendance
- View Attendance: Filter and view all attendance records
- Export CSV: Download attendance data

**Student:**
- My Attendance: View personal attendance records
- Filter by date range
- Export CSV of own records

### 7. Manual Attendance

Teachers can manually mark attendance:
1. Go to **Manual Attendance**
2. Select student, date, and status
3. Click **Mark Attendance**

## Project Structure

```
attendence_ai/
├── app.py                 # Main Flask application
├── models.py              # Database models
├── forms.py               # WTForms forms
├── recognition.py         # Face recognition utilities
├── utils.py               # Utility functions
├── train_encodings.py     # Script to generate face encodings
├── capture_images.py      # Script to capture student images
├── requirements.txt       # Python dependencies
├── .env.example          # Environment variables template
├── README.md             # This file
├── templates/            # HTML templates
│   ├── base.html
│   ├── login.html
│   ├── teacher_dashboard.html
│   ├── start_attendance.html
│   ├── students_list.html
│   ├── student_view.html
│   ├── mark_manual.html
│   └── view_attendance.html
├── static/               # Static files (CSS, JS)
├── dataset/              # Student images and encodings
│   ├── <student_id>/
│   │   └── *.jpg
│   └── encodings.pkl
└── tests/                # Test files
    ├── test_auth.py
    ├── test_attendance.py
    └── test_train_encodings.py
```

## API Endpoints

### Authentication
- `GET /login` - Login page
- `POST /login` - Login submission
- `GET /logout` - Logout

### Teacher Routes (require teacher role)
- `GET /teacher` - Teacher dashboard
- `GET /teacher/start_attendance` - Start attendance page
- `GET /video_feed` - Video stream endpoint
- `GET /teacher/students` - List students
- `POST /teacher/students` - Add student
- `POST /teacher/students/<id>/delete` - Delete student
- `GET /teacher/mark_manual` - Manual attendance page
- `POST /teacher/mark_manual` - Mark manual attendance
- `GET /teacher/attendance/view` - View attendance records

### Student Routes (require student role)
- `GET /student` - Student dashboard

### API Endpoints
- `GET /api/attendance` - Get attendance data (JSON/CSV)
  - Parameters: `student_id`, `date_from`, `date_to`, `format` (json/csv)

## Testing

Run tests using pytest:

```bash
pytest tests/
```

With coverage:

```bash
pytest tests/ --cov=. --cov-report=html
```

## Configuration

### Recognition Settings

Edit `recognition.py` to adjust:

- `TOLERANCE`: Face recognition threshold (default: 0.5, lower is more strict)
- `FRAME_SKIP`: Process every Nth frame (default: 2)
- `MIN_FACE_SIZE`: Minimum face size in pixels (default: 100)

### Database

Default: SQLite (`attendance.db`)

For PostgreSQL, update `.env`:

```env
DATABASE_URL=postgresql://user:password@localhost/attendance_db
```

## Troubleshooting

### 1. Encodings Not Found

**Error**: "Encodings not found! Run train_encodings.py first"

**Solution**: Run `python train_encodings.py` after capturing student images.

### 2. Camera Not Working

**Error**: Camera not available or black screen

**Solutions**:
- Check camera permissions
- Try different camera indices in `app.py` (modify `cv2.VideoCapture(0)` to try 1, 2, etc.)
- Ensure no other application is using the camera
- On Linux, check `v4l2` devices: `ls /dev/video*`

### 3. dlib Installation Issues

**Error**: Failed to install dlib

**Solutions**:
- Install CMake and build tools
- Use pre-built wheels: `pip install dlib-binary` (if available)
- Compile from source (see dlib documentation)

### 4. Face Recognition Not Working

**Symptoms**: No faces detected or poor recognition

**Solutions**:
- Ensure good lighting
- Capture more training images (30-50 per student)
- Capture images from different angles
- Adjust `TOLERANCE` in `recognition.py`
- Ensure faces are clearly visible and not occluded

### 5. Database Errors

**Error**: Database locked or migration issues

**Solutions**:
- Ensure only one instance is running
- Delete `attendance.db` and reinitialize: `flask init-db`
- Check file permissions

### 6. Import Errors

**Error**: Module not found

**Solutions**:
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`
- Check Python version: `python --version` (should be 3.10+)

## Security Considerations

1. **Secret Key**: Always change the `SECRET_KEY` in production
2. **Password Hashing**: Passwords are hashed using Werkzeug's secure hashing
3. **CSRF Protection**: Flask-WTF provides CSRF protection for forms
4. **Role-Based Access**: Routes are protected by role decorators
5. **GDPR/Privacy**: 
   - Obtain consent before capturing and storing face images
   - Implement data retention policies
   - Provide data deletion capabilities
   - Consider encryption for sensitive data

## Production Deployment

1. **Use a Production WSGI Server**:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 app:app
   ```

2. **Use PostgreSQL** instead of SQLite for better performance

3. **Set Environment Variables**:
   ```bash
   export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
   export DATABASE_URL=postgresql://user:pass@localhost/db
   ```

4. **Use a Reverse Proxy** (Nginx) for static files and SSL

5. **Enable HTTPS** for secure communication

6. **Set Up Logging**:
   ```python
   import logging
   logging.basicConfig(filename='app.log', level=logging.INFO)
   ```

## Future Enhancements

- Google OAuth integration for authentication
- Email notifications for attendance
- Mobile app for student check-in
- Advanced analytics and reporting
- Multi-classroom support
- Integration with student information systems
- Real-time notifications via WebSockets

## License

This project is provided as-is for educational and development purposes.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the code comments
3. Check Flask and face_recognition documentation

## Acknowledgments

- Built with Flask and face_recognition library
- Uses dlib for face detection
- Bootstrap for UI components
- Chart.js for data visualization

