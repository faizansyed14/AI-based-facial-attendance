from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from sqlalchemy import create_engine, and_, func
from sqlalchemy.orm import sessionmaker
from models import Base, Employee, Attendance
try:
    from face_recognition_module_deepface import FaceRecognitionModule
    FACE_RECOGNITION_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Face recognition not available: {e}")
    print("Please install deepface: pip install deepface tensorflow")
    FACE_RECOGNITION_AVAILABLE = False
    FaceRecognitionModule = None
from utils import (
    save_uploaded_file, process_image_file, process_base64_image,
    get_current_date, get_current_time, validate_email, allowed_file
)
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import numpy as np
from PIL import Image
import io
import base64

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')
FACE_ENCODINGS_FOLDER = os.getenv('FACE_ENCODINGS_FOLDER', 'face_encodings/employees')
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///database/attendance.db')
FACE_MATCH_TOLERANCE = float(os.getenv('FACE_MATCH_TOLERANCE', '0.6'))
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# Create directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(FACE_ENCODINGS_FOLDER, exist_ok=True)
os.makedirs('database', exist_ok=True)

# Database setup
engine = create_engine(DATABASE_URL, connect_args={'check_same_thread': False} if 'sqlite' in DATABASE_URL else {})
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)

# Initialize face recognition module
if FACE_RECOGNITION_AVAILABLE:
    face_recognition_module = FaceRecognitionModule(encodings_folder=FACE_ENCODINGS_FOLDER)
else:
    face_recognition_module = None

@app.route('/')
def index():
    return jsonify({'message': 'Face Recognition Attendance System API', 'status': 'running'})

# ==================== EMPLOYEE MANAGEMENT ENDPOINTS ====================

@app.route('/api/employees', methods=['POST'])
def add_employee():
    """Add new employee with photo"""
    if not FACE_RECOGNITION_AVAILABLE:
        return jsonify({'error': 'Face recognition not available. Please install deepface: pip install deepface tensorflow'}), 503
    try:
        session = Session()
        
        # Get form data
        name = request.form.get('name')
        email = request.form.get('email')
        department = request.form.get('department')
        
        if not name or not email or not department:
            return jsonify({'error': 'Name, email, and department are required'}), 400
        
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Check if email already exists
        existing = session.query(Employee).filter_by(email=email).first()
        if existing:
            return jsonify({'error': 'Employee with this email already exists'}), 400
        
        # Handle photo upload
        photo_path = None
        face_encoding = None
        
        if 'photo' in request.files:
            file = request.files['photo']
            if file and allowed_file(file.filename):
                photo_path = save_uploaded_file(file, UPLOAD_FOLDER)
                image = process_image_file(photo_path)
                
                if image is not None:
                    # Detect faces
                    face_locations = face_recognition_module.detect_faces(image)
                    
                    if len(face_locations) == 0:
                        os.remove(photo_path)
                        return jsonify({'error': 'No face detected in the image'}), 400
                    
                    if len(face_locations) > 1:
                        os.remove(photo_path)
                        return jsonify({'error': 'Multiple faces detected. Please upload an image with only one face'}), 400
                    
                    # Encode face
                    encodings = face_recognition_module.encode_face(image)
                    if len(encodings) == 0:
                        os.remove(photo_path)
                        return jsonify({'error': 'Could not encode face'}), 400
                    
                    face_encoding = encodings[0]
                    
                    # Check for duplicate face
                    duplicate_id = face_recognition_module.check_duplicate_face(face_encoding, tolerance=0.5)
                    if duplicate_id:
                        os.remove(photo_path)
                        existing_emp = session.query(Employee).filter_by(id=duplicate_id).first()
                        return jsonify({
                            'error': f'Face already registered for employee: {existing_emp.name if existing_emp else "Unknown"}'
                        }), 400
        
        elif 'photo_base64' in request.form:
            # Handle base64 image
            photo_base64 = request.form.get('photo_base64')
            image = process_base64_image(photo_base64)
            
            if image is not None:
                # Detect faces
                face_locations = face_recognition_module.detect_faces(image)
                
                if len(face_locations) == 0:
                    return jsonify({'error': 'No face detected in the image'}), 400
                
                if len(face_locations) > 1:
                    return jsonify({'error': 'Multiple faces detected. Please upload an image with only one face'}), 400
                
                # Encode face
                encodings = face_recognition_module.encode_face(image)
                if len(encodings) == 0:
                    return jsonify({'error': 'Could not encode face'}), 400
                
                face_encoding = encodings[0]
                
                # Check for duplicate face
                duplicate_id = face_recognition_module.check_duplicate_face(face_encoding, tolerance=0.5)
                if duplicate_id:
                    existing_emp = session.query(Employee).filter_by(id=duplicate_id).first()
                    return jsonify({
                        'error': f'Face already registered for employee: {existing_emp.name if existing_emp else "Unknown"}'
                    }), 400
                
                # Save base64 image as file
                img = Image.fromarray(image)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"{timestamp}_{name.replace(' ', '_')}.jpg"
                photo_path = os.path.join(UPLOAD_FOLDER, filename)
                os.makedirs(UPLOAD_FOLDER, exist_ok=True)
                img.save(photo_path)
        
        if face_encoding is None:
            return jsonify({'error': 'Photo is required and must contain a detectable face'}), 400
        
        # Create employee
        employee = Employee(
            name=name,
            email=email,
            department=department,
            photo_path=photo_path
        )
        
        session.add(employee)
        session.commit()
        
        # Save face encoding
        face_encoding_path = face_recognition_module.save_face_encoding(employee.id, face_encoding)
        employee.face_encoding_path = face_encoding_path
        session.commit()
        
        return jsonify({
            'message': 'Employee added successfully',
            'employee': employee.to_dict()
        }), 201
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@app.route('/api/employees', methods=['GET'])
def get_employees():
    """Get all employees"""
    try:
        session = Session()
        employees = session.query(Employee).all()
        return jsonify({
            'employees': [emp.to_dict() for emp in employees],
            'count': len(employees)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@app.route('/api/employees/<int:employee_id>', methods=['GET'])
def get_employee(employee_id):
    """Get specific employee"""
    try:
        session = Session()
        employee = session.query(Employee).filter_by(id=employee_id).first()
        
        if not employee:
            return jsonify({'error': 'Employee not found'}), 404
        
        return jsonify({'employee': employee.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@app.route('/api/employees/<int:employee_id>', methods=['DELETE'])
def delete_employee(employee_id):
    """Delete employee"""
    try:
        session = Session()
        employee = session.query(Employee).filter_by(id=employee_id).first()
        
        if not employee:
            return jsonify({'error': 'Employee not found'}), 404
        
        # Delete photo file
        if employee.photo_path and os.path.exists(employee.photo_path):
            os.remove(employee.photo_path)
        
        # Delete face encoding
        face_recognition_module.delete_face_encoding(employee_id)
        
        # Delete employee (cascade will delete attendance records)
        session.delete(employee)
        session.commit()
        
        return jsonify({'message': 'Employee deleted successfully'}), 200
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@app.route('/api/employees/<int:employee_id>', methods=['PUT'])
def update_employee(employee_id):
    """Update employee info"""
    try:
        session = Session()
        employee = session.query(Employee).filter_by(id=employee_id).first()
        
        if not employee:
            return jsonify({'error': 'Employee not found'}), 404
        
        data = request.get_json()
        
        if 'name' in data:
            employee.name = data['name']
        if 'email' in data:
            if not validate_email(data['email']):
                return jsonify({'error': 'Invalid email format'}), 400
            # Check if email already exists for another employee
            existing = session.query(Employee).filter(
                and_(Employee.email == data['email'], Employee.id != employee_id)
            ).first()
            if existing:
                return jsonify({'error': 'Email already in use'}), 400
            employee.email = data['email']
        if 'department' in data:
            employee.department = data['department']
        
        session.commit()
        
        return jsonify({
            'message': 'Employee updated successfully',
            'employee': employee.to_dict()
        }), 200
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

# ==================== ATTENDANCE ENDPOINTS ====================

@app.route('/api/attendance/mark', methods=['POST'])
def mark_attendance():
    """Mark attendance via face recognition"""
    if not FACE_RECOGNITION_AVAILABLE:
        return jsonify({'error': 'Face recognition not available. Please install deepface: pip install deepface tensorflow'}), 503
    try:
        session = Session()
        current_date = get_current_date()
        current_time = get_current_time()
        
        # Get image from request
        image = None
        
        if 'photo' in request.files:
            file = request.files['photo']
            if file and allowed_file(file.filename):
                image = process_image_file(save_uploaded_file(file, UPLOAD_FOLDER))
        
        elif 'photo_base64' in request.form:
            image = process_base64_image(request.form.get('photo_base64'))
        
        elif 'photo_base64' in request.get_json() or request.get_json():
            data = request.get_json()
            if data and 'photo_base64' in data:
                image = process_base64_image(data['photo_base64'])
        
        if image is None:
            return jsonify({'error': 'No image provided'}), 400
        
        # Detect faces
        face_locations = face_recognition_module.detect_faces(image)
        
        if len(face_locations) == 0:
            return jsonify({'error': 'No face detected'}), 400
        
        if len(face_locations) > 1:
            return jsonify({'error': 'Multiple faces detected. Please ensure only one person is in frame'}), 400
        
        # Encode face
        encodings = face_recognition_module.encode_face(image)
        if len(encodings) == 0:
            return jsonify({'error': 'Could not encode face'}), 400
        
        unknown_encoding = encodings[0]
        
        # Match face
        employee_id, distance = face_recognition_module.match_face(unknown_encoding, tolerance=FACE_MATCH_TOLERANCE)
        
        if employee_id is None:
            return jsonify({'error': 'Face not recognized. Please register first'}), 404
        
        # Get employee
        employee = session.query(Employee).filter_by(id=employee_id).first()
        if not employee:
            return jsonify({'error': 'Employee not found'}), 404
        
        # Check existing attendance for today
        existing_attendance = session.query(Attendance).filter(
            and_(
                Attendance.employee_id == employee_id,
                Attendance.date == current_date
            )
        ).first()
        
        if existing_attendance:
            # Already checked in, mark as check-out
            if existing_attendance.time_out:
                return jsonify({
                    'message': 'Already checked out for today',
                    'attendance': existing_attendance.to_dict(),
                    'employee': employee.to_dict()
                }), 200
            
            existing_attendance.time_out = current_time
            session.commit()
            
            return jsonify({
                'message': 'Check-out successful',
                'attendance': existing_attendance.to_dict(),
                'employee': employee.to_dict(),
                'action': 'checkout'
            }), 200
        else:
            # New check-in
            attendance = Attendance(
                employee_id=employee_id,
                date=current_date,
                time_in=current_time,
                status='present'
            )
            session.add(attendance)
            session.commit()
            
            return jsonify({
                'message': 'Check-in successful',
                'attendance': attendance.to_dict(),
                'employee': employee.to_dict(),
                'action': 'checkin'
            }), 201
        
    except Exception as e:
        session.rollback()
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@app.route('/api/attendance/today', methods=['GET'])
def get_today_attendance():
    """Get today's attendance"""
    try:
        session = Session()
        current_date = get_current_date()
        
        attendances = session.query(Attendance).filter(
            Attendance.date == current_date
        ).all()
        
        return jsonify({
            'date': current_date,
            'attendances': [att.to_dict() for att in attendances],
            'count': len(attendances)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@app.route('/api/attendance/employee/<int:employee_id>', methods=['GET'])
def get_employee_attendance(employee_id):
    """Get employee attendance history"""
    try:
        session = Session()
        employee = session.query(Employee).filter_by(id=employee_id).first()
        
        if not employee:
            return jsonify({'error': 'Employee not found'}), 404
        
        attendances = session.query(Attendance).filter(
            Attendance.employee_id == employee_id
        ).order_by(Attendance.date.desc(), Attendance.time_in.desc()).all()
        
        return jsonify({
            'employee': employee.to_dict(),
            'attendances': [att.to_dict() for att in attendances],
            'count': len(attendances)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@app.route('/api/attendance/report', methods=['GET'])
def get_attendance_report():
    """Get attendance report with filters"""
    try:
        session = Session()
        
        # Get query parameters
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        employee_id = request.args.get('employee_id', type=int)
        department = request.args.get('department')
        
        query = session.query(Attendance)
        
        # Apply filters
        if start_date:
            query = query.filter(Attendance.date >= start_date)
        if end_date:
            query = query.filter(Attendance.date <= end_date)
        if employee_id:
            query = query.filter(Attendance.employee_id == employee_id)
        if department:
            query = query.join(Employee).filter(Employee.department == department)
        
        attendances = query.order_by(Attendance.date.desc(), Attendance.time_in.desc()).all()
        
        return jsonify({
            'filters': {
                'start_date': start_date,
                'end_date': end_date,
                'employee_id': employee_id,
                'department': department
            },
            'attendances': [att.to_dict() for att in attendances],
            'count': len(attendances)
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

@app.route('/api/attendance/stats', methods=['GET'])
def get_attendance_stats():
    """Get attendance statistics"""
    try:
        session = Session()
        current_date = get_current_date()
        
        # Total employees
        total_employees = session.query(Employee).count()
        
        # Today's attendance
        today_attendance = session.query(Attendance).filter(
            Attendance.date == current_date
        ).count()
        
        # Today's present count
        today_present = session.query(Attendance).filter(
            and_(
                Attendance.date == current_date,
                Attendance.status == 'present'
            )
        ).count()
        
        # Calculate percentage
        attendance_percentage = (today_present / total_employees * 100) if total_employees > 0 else 0
        
        # Weekly stats (last 7 days)
        week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        weekly_attendance = session.query(Attendance).filter(
            Attendance.date >= week_ago
        ).count()
        
        return jsonify({
            'total_employees': total_employees,
            'today_attendance': today_attendance,
            'today_present': today_present,
            'today_absent': total_employees - today_present,
            'attendance_percentage': round(attendance_percentage, 2),
            'weekly_attendance': weekly_attendance
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        session.close()

# ==================== FACE RECOGNITION ENDPOINTS ====================

@app.route('/api/recognize', methods=['POST'])
def recognize_face():
    """Recognize face from uploaded image/webcam"""
    if not FACE_RECOGNITION_AVAILABLE:
        return jsonify({'error': 'Face recognition not available. Please install deepface: pip install deepface tensorflow'}), 503
    try:
        # Get image from request
        image = None
        
        if 'photo' in request.files:
            file = request.files['photo']
            if file and allowed_file(file.filename):
                image = process_image_file(save_uploaded_file(file, UPLOAD_FOLDER))
        
        elif 'photo_base64' in request.form:
            image = process_base64_image(request.form.get('photo_base64'))
        
        elif request.get_json() and 'photo_base64' in request.get_json():
            image = process_base64_image(request.get_json()['photo_base64'])
        
        if image is None:
            return jsonify({'error': 'No image provided'}), 400
        
        # Detect faces
        face_locations = face_recognition_module.detect_faces(image)
        
        if len(face_locations) == 0:
            return jsonify({'error': 'No face detected'}), 400
        
        # Encode all faces
        encodings = face_recognition_module.encode_face(image)
        
        results = []
        session = Session()
        
        for i, encoding in enumerate(encodings):
            employee_id, distance = face_recognition_module.match_face(encoding, tolerance=FACE_MATCH_TOLERANCE)
            
            if employee_id:
                employee = session.query(Employee).filter_by(id=employee_id).first()
                results.append({
                    'face_index': i,
                    'employee_id': employee_id,
                    'employee_name': employee.name if employee else None,
                    'employee_email': employee.email if employee else None,
                    'confidence': round((1 - distance) * 100, 2),
                    'distance': round(distance, 4)
                })
            else:
                results.append({
                    'face_index': i,
                    'employee_id': None,
                    'employee_name': 'Unknown',
                    'confidence': 0
                })
        
        session.close()
        
        return jsonify({
            'faces_detected': len(face_locations),
            'results': results
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/verify/<int:employee_id>', methods=['POST'])
def verify_face(employee_id):
    """Verify if face matches employee"""
    if not FACE_RECOGNITION_AVAILABLE:
        return jsonify({'error': 'Face recognition not available. Please install deepface: pip install deepface tensorflow'}), 503
    try:
        session = Session()
        employee = session.query(Employee).filter_by(id=employee_id).first()
        
        if not employee:
            return jsonify({'error': 'Employee not found'}), 404
        
        # Get image from request
        image = None
        
        if 'photo' in request.files:
            file = request.files['photo']
            if file and allowed_file(file.filename):
                image = process_image_file(save_uploaded_file(file, UPLOAD_FOLDER))
        
        elif 'photo_base64' in request.form:
            image = process_base64_image(request.form.get('photo_base64'))
        
        elif request.get_json() and 'photo_base64' in request.get_json():
            image = process_base64_image(request.get_json()['photo_base64'])
        
        if image is None:
            return jsonify({'error': 'No image provided'}), 400
        
        # Encode face
        encodings = face_recognition_module.encode_face(image)
        if len(encodings) == 0:
            return jsonify({'error': 'No face detected'}), 400
        
        unknown_encoding = encodings[0]
        
        # Match against specific employee
        matched_id, distance = face_recognition_module.match_face(unknown_encoding, tolerance=FACE_MATCH_TOLERANCE)
        
        is_match = (matched_id == employee_id)
        confidence = round((1 - distance) * 100, 2) if is_match else 0
        
        session.close()
        
        return jsonify({
            'is_match': is_match,
            'employee_id': employee_id,
            'employee_name': employee.name,
            'confidence': confidence,
            'distance': round(distance, 4) if matched_id else None
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== STATIC FILES ====================

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serve uploaded files"""
    return send_from_directory(UPLOAD_FOLDER, filename)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
