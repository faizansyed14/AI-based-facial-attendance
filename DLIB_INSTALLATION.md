# Installing dlib and face-recognition on Windows

## Option 1: Install Visual C++ Build Tools (Recommended)

1. **Download Visual Studio Build Tools**:
   - Go to: https://visualstudio.microsoft.com/downloads/
   - Download "Build Tools for Visual Studio 2022"
   - Run the installer

2. **Install CMake**:
   - Download from: https://cmake.org/download/
   - During installation, check "Add CMake to system PATH"
   - Restart your terminal after installation

3. **Install dlib**:
   ```bash
   pip install dlib
   ```

4. **Install face-recognition**:
   ```bash
   pip install face-recognition
   ```

## Option 2: Use Pre-built Wheel (Easier, if available)

Try installing from an unofficial source that has pre-built wheels:

```bash
pip install dlib-binary
```

Then:
```bash
pip install face-recognition
```

## Option 3: Use Conda (Alternative)

If you have Anaconda/Miniconda:

```bash
conda install -c conda-forge dlib
pip install face-recognition
```

## Quick Test

After installation, test if it works:

```python
python -c "import dlib; import face_recognition; print('Success!')"
```

## Note

The app can run without face-recognition for testing other features, but face recognition functionality will not work until dlib is installed.
