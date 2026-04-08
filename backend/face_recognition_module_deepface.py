import cv2
import numpy as np
import pickle
import os
from PIL import Image
from deepface import DeepFace

class FaceRecognitionModule:
    def __init__(self, encodings_folder='face_encodings/employees', model_name='Facenet'):
        self.encodings_folder = encodings_folder
        self.model_name = model_name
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
        Detect faces in image using OpenCV (faster than DeepFace detector)
        Returns list of face locations in (top, right, bottom, left) format
        """
        # Convert to RGB if needed
        if isinstance(image, np.ndarray):
            if len(image.shape) == 3 and image.shape[2] == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
        else:
            rgb_image = np.array(image)
            if len(rgb_image.shape) == 3:
                gray = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)
            else:
                gray = rgb_image
        
        # Use OpenCV's Haar Cascade for face detection (fast and CPU-optimized)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30))
        
        # Convert from (x, y, w, h) to (top, right, bottom, left)
        face_locations = []
        for (x, y, w, h) in faces:
            top = y
            right = x + w
            bottom = y + h
            left = x
            face_locations.append((top, right, bottom, left))
        
        return face_locations
    
    def encode_face(self, image, num_jitters=1):
        """
        Extract face embedding from image using DeepFace
        Args:
            image: PIL Image or numpy array
            num_jitters: Not used with DeepFace, kept for compatibility
        Returns:
            List of face embeddings (128-d or 512-d depending on model)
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
        
        try:
            # Extract face embedding using DeepFace
            embedding = DeepFace.represent(
                img_path=rgb_image,
                model_name=self.model_name,
                detector_backend='opencv',  # Fast CPU-based detector
                enforce_detection=False,  # Don't fail if no face found
                align=True
            )
            
            if embedding and len(embedding) > 0:
                # DeepFace returns a list of dictionaries, get the first embedding
                face_encoding = np.array(embedding[0]['embedding'])
                return [face_encoding]
            return []
        except Exception as e:
            print(f"Error encoding face: {e}")
            # Try with enforce_detection=False if it failed
            try:
                embedding = DeepFace.represent(
                    img_path=rgb_image,
                    model_name=self.model_name,
                    detector_backend='opencv',
                    enforce_detection=False,
                    align=False
                )
                if embedding and len(embedding) > 0:
                    face_encoding = np.array(embedding[0]['embedding'])
                    return [face_encoding]
            except:
                pass
            return []
    
    def match_face(self, unknown_encoding, tolerance=0.6):
        """
        Match face against database using cosine similarity
        Args:
            unknown_encoding: Face embedding to match
            tolerance: Distance threshold (lower is more strict)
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
        
        # Calculate cosine distances
        unknown_encoding = np.array(unknown_encoding).flatten()
        best_match_index = None
        best_distance = float('inf')
        
        for i, known_encoding in enumerate(known_encodings_list):
            known_encoding = np.array(known_encoding).flatten()
            
            # Calculate cosine distance
            dot_product = np.dot(unknown_encoding, known_encoding)
            norm_unknown = np.linalg.norm(unknown_encoding)
            norm_known = np.linalg.norm(known_encoding)
            
            if norm_unknown > 0 and norm_known > 0:
                cosine_similarity = dot_product / (norm_unknown * norm_known)
                # Convert similarity to distance (0 = identical, 2 = opposite)
                distance = 1 - cosine_similarity
                
                if distance < best_distance:
                    best_distance = distance
                    best_match_index = i
        
        # Check if distance is below threshold
        # Note: DeepFace uses different distance scale, so adjust tolerance
        # Typical good matches are < 0.4, adjust accordingly
        adjusted_tolerance = tolerance * 0.7  # Scale down for DeepFace
        
        if best_match_index is not None and best_distance < adjusted_tolerance:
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
