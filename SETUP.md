# Quick Setup Guide

## Step 1: Backend Setup

1. **Activate virtual environment**:
   ```bash
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

2. **Install backend dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

   **Important**: If `dlib` or `face_recognition` installation fails:
   - **Windows**: Install Visual C++ Build Tools first
   - **Linux**: `sudo apt-get install build-essential cmake libopenblas-dev liblapack-dev`
   - **Mac**: `brew install cmake`

3. **Create .env file**:
   ```bash
   # Copy the example file
   copy .env.example .env  # Windows
   cp .env.example .env    # Linux/Mac
   ```

4. **Initialize database**:
   ```bash
   python init_db.py
   ```

5. **Start backend server**:
   ```bash
   python app.py
   ```
   Backend runs on: http://localhost:5000

## Step 2: Frontend Setup

1. **Open a new terminal** (keep backend running)

2. **Navigate to frontend**:
   ```bash
   cd frontend
   ```

3. **Install dependencies**:
   ```bash
   npm install
   ```

4. **Start frontend server**:
   ```bash
   npm run dev
   ```
   Frontend runs on: http://localhost:3000

## Step 3: First Use

1. Open browser to http://localhost:3000
2. Go to "Employees" → "Add Employee"
3. Add your first employee with a photo
4. Go to "Mark Attendance" to test face recognition

## Troubleshooting

### Backend won't start
- Check if port 5000 is already in use
- Ensure virtual environment is activated
- Verify all dependencies are installed

### Frontend won't start
- Check if port 3000 is already in use
- Ensure Node.js is installed (version 16+)
- Delete `node_modules` and run `npm install` again

### Face recognition not working
- Ensure good lighting
- Face should be clearly visible
- Check browser camera permissions
- Try a different browser
