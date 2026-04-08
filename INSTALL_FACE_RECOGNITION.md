# Installing Face Recognition on Windows

## Option 1: Install Visual C++ Build Tools (Recommended for face_recognition)

### Step 1: Download Visual Studio Build Tools
1. Go to: https://visualstudio.microsoft.com/downloads/
2. Scroll down to "All Downloads" → "Tools for Visual Studio"
3. Download **"Build Tools for Visual Studio 2022"**

### Step 2: Install Build Tools
1. Run the installer
2. Select **"Desktop development with C++"** workload
3. Make sure these components are checked:
   - MSVC v143 - VS 2022 C++ x64/x86 build tools
   - Windows 10/11 SDK
   - CMake tools for Windows
4. Click "Install"
5. **Restart your computer** after installation

### Step 3: Install CMake
1. Download from: https://cmake.org/download/
2. Download the Windows x64 Installer
3. During installation, **check "Add CMake to system PATH"**
4. Restart your terminal/PowerShell

### Step 4: Install dlib and face-recognition
```powershell
cd "C:\Users\FAIZAN\Desktop\Ai based attendace"
.\venv\Scripts\activate
pip install dlib
pip install face-recognition
```

## Option 2: Use DeepFace (Easier - No Build Tools Required)

This is an alternative that doesn't require dlib or build tools:

```powershell
cd "C:\Users\FAIZAN\Desktop\Ai based attendace"
.\venv\Scripts\activate
pip install deepface tensorflow
```

Then we'll need to update the code to use DeepFace instead of face_recognition.

## Option 3: Use Pre-built dlib Wheel (If Available)

Sometimes there are unofficial pre-built wheels. Try:
```powershell
pip install https://github.com/sachadee/Dlib/releases/download/v19.22/dlib-19.22.99-cp39-cp39-win_amd64.whl
```

But this might not work for Python 3.13.

## Quick Test

After installation, test:
```python
python -c "import dlib; import face_recognition; print('Success!')"
```
