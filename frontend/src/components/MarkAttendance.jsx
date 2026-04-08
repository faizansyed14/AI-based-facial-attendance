import React, { useState, useRef, useCallback } from 'react'
import Webcam from 'react-webcam'
import api from '../api/axios'

const MarkAttendance = () => {
  const webcamRef = useRef(null)
  const [capturedImage, setCapturedImage] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [showWebcam, setShowWebcam] = useState(false)

  const capture = useCallback(() => {
    const imageSrc = webcamRef.current?.getScreenshot()
    if (imageSrc) {
      setCapturedImage(imageSrc)
      setShowWebcam(false)
      markAttendance(imageSrc)
    }
  }, [])

  const markAttendance = async (imageBase64) => {
    try {
      setLoading(true)
      setError(null)
      setResult(null)

      const response = await api.post('/attendance/mark', {
        photo_base64: imageBase64
      })

      setResult(response.data)
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to mark attendance')
    } finally {
      setLoading(false)
    }
  }

  const handleFileUpload = (e) => {
    const file = e.target.files[0]
    if (file) {
      const reader = new FileReader()
      reader.onloadend = () => {
        const base64String = reader.result
        setCapturedImage(base64String)
        markAttendance(base64String)
      }
      reader.readAsDataURL(file)
    }
  }

  const reset = () => {
    setCapturedImage(null)
    setResult(null)
    setError(null)
  }

  const videoConstraints = {
    width: 1280,
    height: 720,
    facingMode: 'user',
  }

  return (
    <div className="p-6">
      <h1 className="text-3xl font-bold mb-6">Mark Attendance</h1>

      {!showWebcam && !capturedImage && (
        <div className="bg-white p-6 rounded-lg shadow-md max-w-2xl">
          <div className="space-y-4">
            <button
              onClick={() => setShowWebcam(true)}
              className="w-full bg-blue-500 hover:bg-blue-600 text-white px-6 py-3 rounded-lg font-semibold text-lg"
            >
              Open Camera
            </button>
            <div className="relative">
              <div className="absolute inset-0 flex items-center">
                <div className="w-full border-t border-gray-300"></div>
              </div>
              <div className="relative flex justify-center text-sm">
                <span className="px-2 bg-white text-gray-500">OR</span>
              </div>
            </div>
            <label className="block">
              <span className="sr-only">Choose photo</span>
              <input
                type="file"
                accept="image/*"
                onChange={handleFileUpload}
                className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
              />
            </label>
          </div>
        </div>
      )}

      {showWebcam && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-2xl w-full mx-4">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-bold">Camera</h2>
              <button
                onClick={() => setShowWebcam(false)}
                className="text-gray-500 hover:text-gray-700 text-2xl"
              >
                ×
              </button>
            </div>
            <Webcam
              audio={false}
              ref={webcamRef}
              screenshotFormat="image/jpeg"
              videoConstraints={videoConstraints}
              className="w-full rounded-lg"
            />
            <div className="mt-4 flex gap-4 justify-center">
              <button
                onClick={capture}
                className="bg-blue-500 hover:bg-blue-600 text-white px-6 py-2 rounded-lg font-semibold"
              >
                Capture & Recognize
              </button>
              <button
                onClick={() => setShowWebcam(false)}
                className="bg-gray-500 hover:bg-gray-600 text-white px-6 py-2 rounded-lg font-semibold"
              >
                Cancel
              </button>
            </div>
          </div>
        </div>
      )}

      {loading && (
        <div className="bg-white p-6 rounded-lg shadow-md max-w-2xl mt-6">
          <div className="text-center">
            <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-500"></div>
            <p className="mt-2 text-gray-600">Processing face recognition...</p>
          </div>
        </div>
      )}

      {error && (
        <div className="bg-white p-6 rounded-lg shadow-md max-w-2xl mt-6">
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
            {error}
          </div>
          <button
            onClick={reset}
            className="mt-4 bg-blue-500 hover:bg-blue-600 text-white px-6 py-2 rounded-lg font-semibold"
          >
            Try Again
          </button>
        </div>
      )}

      {result && !loading && (
        <div className="bg-white p-6 rounded-lg shadow-md max-w-2xl mt-6">
          <div className="bg-green-100 border border-green-400 text-green-700 px-4 py-3 rounded mb-4">
            <p className="font-semibold">{result.message}</p>
          </div>
          
          {result.employee && (
            <div className="space-y-4">
              <div>
                <h3 className="text-lg font-semibold mb-2">Employee Details</h3>
                <div className="bg-gray-50 p-4 rounded-lg">
                  <p><span className="font-medium">Name:</span> {result.employee.name}</p>
                  <p><span className="font-medium">Email:</span> {result.employee.email}</p>
                  <p><span className="font-medium">Department:</span> {result.employee.department}</p>
                </div>
              </div>

              {result.attendance && (
                <div>
                  <h3 className="text-lg font-semibold mb-2">Attendance Record</h3>
                  <div className="bg-gray-50 p-4 rounded-lg">
                    <p><span className="font-medium">Date:</span> {result.attendance.date}</p>
                    <p><span className="font-medium">Time In:</span> {result.attendance.time_in || '-'}</p>
                    <p><span className="font-medium">Time Out:</span> {result.attendance.time_out || '-'}</p>
                    <p><span className="font-medium">Status:</span> {result.attendance.status}</p>
                  </div>
                </div>
              )}

              <button
                onClick={reset}
                className="w-full bg-blue-500 hover:bg-blue-600 text-white px-6 py-2 rounded-lg font-semibold"
              >
                Mark Another Attendance
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default MarkAttendance
