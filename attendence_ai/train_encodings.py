"""
Train face encodings from dataset images.
Run this script after capturing student images.
"""
import os
import pickle
import face_recognition
import cv2
from pathlib import Path


def train_encodings(dataset_path='dataset', output_path='dataset/encodings.pkl'):
    """
    Train face encodings from dataset.
    
    Args:
        dataset_path: Path to dataset directory
        output_path: Path to save encodings.pkl
    """
    print("Starting face encoding training...")
    
    # Ensure dataset directory exists
    if not os.path.exists(dataset_path):
        print(f"Error: Dataset directory '{dataset_path}' not found!")
        return False
    
    # Get all student directories
    student_dirs = [d for d in os.listdir(dataset_path) 
                   if os.path.isdir(os.path.join(dataset_path, d)) and d != '__pycache__']
    
    if not student_dirs:
        print(f"Error: No student directories found in '{dataset_path}'!")
        return False
    
    encodings = []
    ids = []
    
    print(f"Found {len(student_dirs)} students. Processing...")
    
    for student_id in student_dirs:
        student_path = os.path.join(dataset_path, student_id)
        image_files = [f for f in os.listdir(student_path) 
                      if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        if not image_files:
            print(f"Warning: No images found for student {student_id}")
            continue
        
        print(f"Processing {student_id} ({len(image_files)} images)...")
        student_encodings_count = 0
        
        for image_file in image_files:
            image_path = os.path.join(student_path, image_file)
            
            try:
                # Load image
                image = face_recognition.load_image_file(image_path)
                
                # Find face encodings
                face_encodings = face_recognition.face_encodings(image)
                
                if len(face_encodings) == 0:
                    print(f"  Warning: No face found in {image_file}")
                    continue
                
                # Use the first face encoding (if multiple faces, use first)
                encoding = face_encodings[0]
                encodings.append(encoding)
                ids.append(student_id)
                student_encodings_count += 1
                
            except Exception as e:
                print(f"  Error processing {image_file}: {e}")
                continue
        
        print(f"  Added {student_encodings_count} encodings for {student_id}")
    
    if not encodings:
        print("Error: No encodings generated!")
        return False
    
    # Save encodings
    print(f"\nSaving {len(encodings)} encodings to {output_path}...")
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else '.', exist_ok=True)
    
    data = {
        'encodings': encodings,
        'ids': ids
    }
    
    with open(output_path, 'wb') as f:
        pickle.dump(data, f)
    
    print(f"Successfully saved encodings to {output_path}")
    print(f"Total encodings: {len(encodings)}")
    print(f"Unique students: {len(set(ids))}")
    
    return True


if __name__ == '__main__':
    import sys
    
    dataset_path = sys.argv[1] if len(sys.argv) > 1 else 'dataset'
    output_path = sys.argv[2] if len(sys.argv) > 2 else 'dataset/encodings.pkl'
    
    success = train_encodings(dataset_path, output_path)
    sys.exit(0 if success else 1)

