"""
Capture images for student face recognition dataset.
This script opens webcam and captures N images for a student.
"""
import os
import cv2
import argparse
from datetime import datetime


def capture_images(student_id, num_images=30, dataset_path='dataset', delay=500):
    """
    Capture images for a student.
    
    Args:
        student_id: Student ID (will create folder dataset/student_id/)
        num_images: Number of images to capture
        dataset_path: Path to dataset directory
        delay: Delay between captures in milliseconds
    """
    print(f"Capturing {num_images} images for student: {student_id}")
    print("Press SPACE to capture an image, 'q' to quit early")
    
    # Create student directory
    student_dir = os.path.join(dataset_path, student_id)
    os.makedirs(student_dir, exist_ok=True)
    print(f"Images will be saved to: {student_dir}")
    
    # Initialize webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam!")
        return False
    
    # Set camera resolution (optional)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    count = 0
    frame_count = 0
    
    print("\nStarting capture...")
    
    while count < num_images:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame!")
            break
        
        frame_count += 1
        
        # Draw instructions on frame
        cv2.putText(frame, f"Captured: {count}/{num_images}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.putText(frame, "Press SPACE to capture, 'q' to quit", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Detect face and draw rectangle
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        for (x, y, w, h) in faces:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(frame, "Face detected", (x, y-10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        cv2.imshow('Capture Images', frame)
        
        # Wait for key press
        key = cv2.waitKey(delay) & 0xFF
        
        if key == ord(' '):  # Space bar to capture
            if len(faces) > 0:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = os.path.join(student_dir, f"{student_id}_{timestamp}_{count+1:03d}.jpg")
                cv2.imwrite(filename, frame)
                count += 1
                print(f"Captured image {count}/{num_images}: {filename}")
            else:
                print("Warning: No face detected. Please position face in frame.")
        
        elif key == ord('q'):  # 'q' to quit
            print("Quitting early...")
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    print(f"\nCapture complete! Saved {count} images to {student_dir}")
    print(f"Next step: Run train_encodings.py to generate face encodings")
    
    return True


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Capture images for face recognition dataset')
    parser.add_argument('student_id', help='Student ID')
    parser.add_argument('-n', '--num-images', type=int, default=30,
                       help='Number of images to capture (default: 30)')
    parser.add_argument('-d', '--dataset-path', default='dataset',
                       help='Dataset directory path (default: dataset)')
    parser.add_argument('--delay', type=int, default=100,
                       help='Delay between frames in milliseconds (default: 100)')
    
    args = parser.parse_args()
    
    # Ensure dataset directory exists
    os.makedirs(args.dataset_path, exist_ok=True)
    
    capture_images(args.student_id, args.num_images, args.dataset_path, args.delay)

