#!/bin/bash
# Setup script for Attendance AI system

echo "=== Attendance AI Setup ==="
echo ""

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo "Installing dependencies (this may take a while, especially for dlib)..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "Please edit .env and set your SECRET_KEY"
    echo "Generate a secret key with: python -c 'import secrets; print(secrets.token_hex(32))'"
fi

# Create dataset directory
echo "Creating dataset directory..."
mkdir -p dataset

# Initialize database
echo "Initializing database..."
python -c "from app import app, db; app.app_context().push(); db.create_all(); print('Database initialized!')"

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "1. Edit .env and set your SECRET_KEY"
echo "2. Create a teacher user: flask create-teacher"
echo "3. Start the application: python app.py"
echo "4. Add students via the web interface"
echo "5. Capture images: python capture_images.py <student_id>"
echo "6. Train encodings: python train_encodings.py"
echo "7. Start attendance recognition via web interface"
echo ""

