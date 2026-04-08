# Face Recognition Attendance System

A comprehensive full-stack face recognition attendance system for Alpha Data Company. This system uses CPU-optimized face recognition technology to automatically mark employee attendance through facial recognition.

## Features

- **Face Recognition**: CPU-optimized face detection and recognition using the `face_recognition` library
- **Employee Management**: Add, view, update, and delete employees with photo registration
- **Automatic Attendance**: Mark attendance via face recognition with check-in/check-out functionality
- **Real-time Dashboard**: View attendance statistics, today's attendance, and analytics
- **Attendance Reports**: Generate detailed attendance reports with filters and CSV export
- **Responsive UI**: Modern, responsive web interface built with React and Tailwind CSS

## Tech Stack

### Backend
- **Framework**: Flask
- **Face Recognition**: face_recognition (dlib-based, CPU-optimized)
- **Computer Vision**: OpenCV
- **Database**: SQLite
- **ORM**: SQLAlchemy

### Frontend
- **Framework**: React.js with Vite
- **UI**: Tailwind CSS
- **Charts**: Recharts
- **Camera**: react-webcam
- **HTTP Client**: Axios

## Project Structure

```
face-attendance-system/
├── backend/
│   ├── app.py                    # Main Flask application
│   ├── models.py                 # Database models
│   ├── face_recognition_module.py # Face recognition logic
│   ├── utils.py                  # Helper functions
│   ├── requirements.txt          # Python dependencies
│   ├── .env.example              # Environment variables template
│   ├── database/                 # SQLite database directory
│   ├── uploads/                  # Employee photos
│   └── face_encodings/           # Stored face encodings
├── frontend/
│   ├── src/
│   │   ├── components/           # React components
│   │   ├── api/                  # API client
│   │   ├── App.jsx               # Main app component
│   │   └── main.jsx              # Entry point
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Node.js 16 or higher
- npm or yarn
- Webcam (for face capture)

### Backend Setup

1. **Activate virtual environment** (if not already activated):
   ```bash
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

2. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

3. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

   **Note**: Installing `face_recognition` and `dlib` may take some time. On Windows, you may need to install Visual C++ Build Tools.

4. **Create `.env` file** (copy from `.env.example`):
   ```bash
   cp .env.example .env
   ```

5. **Update `.env` file** with your configuration (optional, defaults are fine for development)

6. **Run the Flask server**:
   ```bash
   python app.py
   ```

   The backend will run on `http://localhost:5000`

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start development server**:
   ```bash
   npm run dev
   ```

   The frontend will run on `http://localhost:3000`

## Usage

### 1. Add Employee

1. Navigate to "Employees" → "Add Employee"
2. Fill in employee details (Name, Email, Department)
3. Capture photo using webcam or upload an image
4. Click "Register Employee"
5. The system will:
   - Detect face in the image
   - Extract face encoding
   - Check for duplicates
   - Save employee and face encoding

### 2. Mark Attendance

1. Navigate to "Mark Attendance"
2. Click "Open Camera" or upload a photo
3. Click "Capture & Recognize"
4. The system will:
   - Detect face in the image
   - Match against registered employees
   - Mark check-in (first time) or check-out (if already checked in)
   - Display employee details and attendance record

### 3. View Dashboard

- View total employees count
- See today's attendance percentage
- Check present/absent counts
- View recent attendance list
- See weekly attendance trends

### 4. Generate Reports

1. Navigate to "Reports"
2. Select date range, employee, or department filters
3. Click "Apply Filters"
4. Export to CSV if needed

## API Endpoints

### Employee Management
- `POST /api/employees` - Add new employee
- `GET /api/employees` - Get all employees
- `GET /api/employees/<id>` - Get specific employee
- `PUT /api/employees/<id>` - Update employee
- `DELETE /api/employees/<id>` - Delete employee

### Attendance
- `POST /api/attendance/mark` - Mark attendance
- `GET /api/attendance/today` - Get today's attendance
- `GET /api/attendance/employee/<id>` - Get employee attendance history
- `GET /api/attendance/report` - Get attendance report with filters
- `GET /api/attendance/stats` - Get attendance statistics

### Face Recognition
- `POST /api/recognize` - Recognize face from image
- `POST /api/verify/<employee_id>` - Verify face matches employee

## Configuration

### Face Recognition Settings

In `backend/.env`:
- `FACE_MATCH_TOLERANCE`: Face matching threshold (default: 0.6)
  - Lower = more strict (fewer false positives)
  - Higher = more lenient (more false positives)

### CPU Optimization

The system is optimized for CPU usage:
- Uses HOG model for face detection (faster than CNN)
- Processes images at reduced resolution
- Uses minimal jitters for encoding (1 instead of 10)

## Troubleshooting

### Camera Not Working
- Ensure camera permissions are granted in browser
- Check if camera is being used by another application
- Try a different browser

### Face Not Detected
- Ensure good lighting
- Face should be clearly visible
- Remove glasses or masks if possible
- Try a different angle

### Installation Issues

**Windows - dlib installation fails:**
```bash
# Install Visual C++ Build Tools first, then:
pip install cmake
pip install dlib
pip install face_recognition
```

**Linux - Missing dependencies:**
```bash
sudo apt-get update
sudo apt-get install build-essential cmake
sudo apt-get install libopenblas-dev liblapack-dev
pip install dlib face_recognition
```

## Security Considerations

- **Production Deployment**:
  - Use HTTPS
  - Set strong `SECRET_KEY` in `.env`
  - Implement authentication/authorization
  - Validate and sanitize all inputs
  - Use PostgreSQL instead of SQLite for production
  - Set up proper CORS configuration

## Performance Tips

1. **Reduce image size** before processing (already implemented)
2. **Use SSD** for faster database operations
3. **Limit concurrent requests** in production
4. **Cache face encodings** in memory (already implemented)
5. **Use GPU** if available (requires modifications)

## License

This project is created for Alpha Data Company.

## Support

For issues or questions, please contact the development team.
