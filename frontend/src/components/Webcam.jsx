import React, { useRef, useState, useCallback } from 'react'
import Webcam from 'react-webcam'

const WebcamComponent = ({ onCapture, onClose, showPreview = true }) => {
  const webcamRef = useRef(null)
  const [capturedImage, setCapturedImage] = useState(null)
  const [error, setError] = useState(null)

  const capture = useCallback(() => {
    const imageSrc = webcamRef.current?.getScreenshot()
    if (imageSrc) {
      setCapturedImage(imageSrc)
      if (onCapture) {
        onCapture(imageSrc)
      }
    }
  }, [onCapture])

  const retake = () => {
    setCapturedImage(null)
    setError(null)
  }

  const videoConstraints = {
    width: 1280,
    height: 720,
    facingMode: 'user',
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg p-6 max-w-2xl w-full mx-4">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-2xl font-bold">Camera</h2>
          <button
            onClick={onClose}
            className="text-gray-500 hover:text-gray-700 text-2xl"
          >
            ×
          </button>
        </div>

        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}

        <div className="relative">
          {!capturedImage ? (
            <div>
              <Webcam
                audio={false}
                ref={webcamRef}
                screenshotFormat="image/jpeg"
                videoConstraints={videoConstraints}
                className="w-full rounded-lg"
                onUserMediaError={(error) => {
                  setError('Camera access denied. Please allow camera permissions.')
                }}
              />
              <div className="mt-4 flex gap-4 justify-center">
                <button
                  onClick={capture}
                  className="bg-blue-500 hover:bg-blue-600 text-white px-6 py-2 rounded-lg font-semibold"
                >
                  Capture Photo
                </button>
                <button
                  onClick={onClose}
                  className="bg-gray-500 hover:bg-gray-600 text-white px-6 py-2 rounded-lg font-semibold"
                >
                  Cancel
                </button>
              </div>
            </div>
          ) : (
            <div>
              {showPreview && (
                <img
                  src={capturedImage}
                  alt="Captured"
                  className="w-full rounded-lg mb-4"
                />
              )}
              <div className="flex gap-4 justify-center">
                <button
                  onClick={retake}
                  className="bg-yellow-500 hover:bg-yellow-600 text-white px-6 py-2 rounded-lg font-semibold"
                >
                  Retake
                </button>
                <button
                  onClick={onClose}
                  className="bg-green-500 hover:bg-green-600 text-white px-6 py-2 rounded-lg font-semibold"
                >
                  Use This Photo
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default WebcamComponent
