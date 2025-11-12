"""
Face recognition utilities for the Attendance AI system.
"""
import os
import pickle
import cv2
import numpy as np
from datetime import datetime
from flask import current_app

# Try to import face_recognition, but handle gracefully if not available
try:
    import face_recognition
    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    FACE_RECOGNITION_AVAILABLE = False
    # Note: face_recognition module not available. Face recognition features will be disabled.


# Configuration
TOLERANCE = 0.5  # Lower is more strict (0.6 is default, 0.5 is more strict)
FRAME_SKIP = 2  # Process every Nth frame for performance
MIN_FACE_SIZE = 100  # Minimum face size in pixels


class FaceRecognizer:
    """Face recognition handler."""
    
    def __init__(self):
        self.encodings = None
        self.ids = None
        self.loaded = False
    
    def load_encodings(self, encodings_path=None):
        """Load face encodings from pickle file."""
        if encodings_path is None:
            from utils import get_encodings_path
            encodings_path = get_encodings_path()
        
        if not os.path.exists(encodings_path):
            current_app.logger.warning(f"Encodings file not found: {encodings_path}")
            return False
        
        try:
            with open(encodings_path, 'rb') as f:
                data = pickle.load(f)
                self.encodings = np.array(data['encodings'])
                self.ids = data['ids']
            self.loaded = True
            current_app.logger.info(f"Loaded {len(self.ids)} encodings")
            return True
        except Exception as e:
            current_app.logger.error(f"Error loading encodings: {e}")
            return False
    
    def recognize_faces(self, frame):
        """Recognize faces in a frame.
        
        Returns:
            list: List of tuples (student_id, confidence, bbox)
        """
        if not FACE_RECOGNITION_AVAILABLE:
            return []
        
        if not self.loaded or self.encodings is None:
            return []
        
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Find face locations and encodings
        face_locations = face_recognition.face_locations(rgb_frame, model='hog')
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        
        results = []
        
        for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
            # Calculate face size
            face_width = right - left
            face_height = bottom - top
            
            if face_width < MIN_FACE_SIZE or face_height < MIN_FACE_SIZE:
                continue
            
            # Compare with known encodings
            if not FACE_RECOGNITION_AVAILABLE:
                continue
            distances = face_recognition.face_distance(self.encodings, face_encoding)
            
            if len(distances) > 0:
                min_distance = np.min(distances)
                best_match_idx = np.argmin(distances)
                
                if min_distance < TOLERANCE:
                    student_id = self.ids[best_match_idx]
                    confidence = 1 - min_distance  # Convert distance to confidence
                    bbox = (left, top, right, bottom)
                    results.append((student_id, confidence, bbox))
        
        return results
    
    def draw_results(self, frame, results):
        """Draw recognition results on frame.
        
        Args:
            frame: OpenCV frame
            results: List of (student_id, confidence, bbox) tuples
        
        Returns:
            frame with overlays
        """
        for student_id, confidence, (left, top, right, bottom) in results:
            # Draw rectangle
            color = (0, 255, 0) if confidence > 0.6 else (0, 165, 255)
            cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
            
            # Draw label
            label = f"{student_id} ({confidence:.2f})"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            label_y = top - 10 if top - 10 > 10 else top + label_size[1] + 10
            
            cv2.rectangle(frame, (left, label_y - label_size[1] - 5),
                         (left + label_size[0], label_y + 5), color, -1)
            cv2.putText(frame, label, (left, label_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    def draw_no_encodings_message(self, frame):
        """Draw message when encodings are not loaded."""
        h, w = frame.shape[:2]
        text = "Encodings not found! Run train_encodings.py first."
        font_scale = 0.7
        thickness = 2
        (text_w, text_h), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness)
        
        x = (w - text_w) // 2
        y = (h + text_h) // 2
        
        cv2.rectangle(frame, (x - 10, y - text_h - 10), (x + text_w + 10, y + 10), (0, 0, 0), -1)
        cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, font_scale, (0, 0, 255), thickness)
        
        return frame


# Global recognizer instance
recognizer = FaceRecognizer()
