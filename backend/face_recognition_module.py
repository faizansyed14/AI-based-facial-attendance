import face_recognition
import cv2
import numpy as np
import pickle
import os
from PIL import Image
import io

class FaceRecognitionModule:
    def __init__(self, encodings_folder='face_encodings/employees'):
        self.encodings_folder = encodings_folder
        os.makedirs(encodings_folder, exist_ok=True)
        self._known_encodings = {}
        self._known_employee_ids = []
        self._load_all_encodings()
    
    def _load_all_encodings(self):
        """Load all face encodings from disk into memory"""
        self._known_encodings = {}
        self._known_employee_ids = []
        
        if not os.path.exists(self.encodings_folder):
            return
        
        for filename in os.listdir(self.encodings_folder):
            if filename.endswith('.pkl'):
                employee_id = int(filename.replace('.pkl', ''))
                filepath = os.path.join(self.encodings_folder, filename)
                
                try:
                    with open(filepath, 'rb') as f:
                        encoding = pickle.load(f)
                    self._known_encodings[employee_id] = encoding
                    self._known_employee_ids.append(employee_id)
                except Exception as e:
                    print(f"Error loading encoding for employee {employee_id}: {e}")
    
    def detect_faces(self, image):
        """
        Detect faces in image using HOG model (CPU-optimized)
        Returns list of face locations in (top, right, bottom, left) format
        """
        # Convert to RGB if needed
        if isinstance(image, np.ndarray):
            if len(image.shape) == 3 and image.shape[2] == 3:
                rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                rgb_image = image
        else:
            rgb_image = np.array(image)
            if len(rgb_image.shape) == 3 and rgb_image.shape[2] == 3:
                rgb_image = cv2.cvtColor(rgb_image, cv2.COLOR_BGR2RGB)
        
        # Use HOG model for faster CPU processing
        face_locations = face_recognition.face_locations(rgb_image, model="hog")
        return face_locations
    
    def encode_face(self, image, num_jitters=1):
        """
        Extract 128-d face encoding from image
        Args:
            image: PIL Image or numpy array
            num_jitters: Number of times to re-sample the face (1 for speed, 10 for accuracy)
        Returns:
            List of 128-d face encodings
        """
        # Convert to RGB if needed
        if isinstance(image, np.ndarray):
            if len(image.shape) == 3 and image.shape[2] == 3:
                rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            else:
                rgb_image = image
        elif isinstance(image, Image.Image):
            rgb_image = np.array(image.convert('RGB'))
        else:
            rgb_image = np.array(image)
        
        # Optimize image size for faster processing
        height, width = rgb_image.shape[:2]
        if width > 800:
            scale = 800 / width
            new_width = int(width * scale)
            new_height = int(height * scale)
            rgb_image = cv2.resize(rgb_image, (new_width, new_height))
        
        # Extract face encodings
        face_encodings = face_recognition.face_encodings(rgb_image, num_jitters=num_jitters)
        return face_encodings
    
    def match_face(self, unknown_encoding, tolerance=0.6):
        """
        Match face against database
        Args:
            unknown_encoding: 128-d face encoding to match
            tolerance: Lower is more strict (0.6 is default)
        Returns:
            (employee_id, distance) if match found, (None, None) otherwise
        """
        if not self._known_encodings:
            return None, None
        
        # Get all known encodings and IDs
        known_encodings_list = []
        known_ids_list = []
        
        for emp_id, encoding in self._known_encodings.items():
            known_encodings_list.append(encoding)
            known_ids_list.append(emp_id)
        
        if not known_encodings_list:
            return None, None
        
        # Calculate face distances
        face_distances = face_recognition.face_distance(known_encodings_list, unknown_encoding)
        best_match_index = np.argmin(face_distances)
        best_distance = face_distances[best_match_index]
        
        # Check if distance is below threshold
        if best_distance < tolerance:
            matched_employee_id = known_ids_list[best_match_index]
            return matched_employee_id, float(best_distance)
        
        return None, None
    
    def save_face_encoding(self, employee_id, encoding):
        """Save encoding as pickle file"""
        filename = f"{employee_id}.pkl"
        filepath = os.path.join(self.encodings_folder, filename)
        
        with open(filepath, 'wb') as f:
            pickle.dump(encoding, f)
        
        # Update in-memory cache
        self._known_encodings[employee_id] = encoding
        if employee_id not in self._known_employee_ids:
            self._known_employee_ids.append(employee_id)
    
    def delete_face_encoding(self, employee_id):
        """Delete encoding file"""
        filename = f"{employee_id}.pkl"
        filepath = os.path.join(self.encodings_folder, filename)
        
        if os.path.exists(filepath):
            os.remove(filepath)
        
        # Remove from in-memory cache
        if employee_id in self._known_encodings:
            del self._known_encodings[employee_id]
        if employee_id in self._known_employee_ids:
            self._known_employee_ids.remove(employee_id)
    
    def load_all_encodings(self):
        """Public method to reload all encodings"""
        self._load_all_encodings()
        return self._known_encodings
    
    def check_duplicate_face(self, new_encoding, tolerance=0.5):
        """
        Check if face already exists in database (for duplicate detection)
        Returns employee_id if duplicate found, None otherwise
        """
        employee_id, distance = self.match_face(new_encoding, tolerance=tolerance)
        return employee_id
