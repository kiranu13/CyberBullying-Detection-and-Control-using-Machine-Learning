import { useState } from 'react'
import axios from 'axios'

const CreatePostModal = ({ onClose, onPostCreated }) => {
  const [mediaFile, setMediaFile] = useState(null)
  const [mediaType, setMediaType] = useState('')
  const [caption, setCaption] = useState('')
  const [loading, setLoading] = useState(false)
  const [preview, setPreview] = useState(null)

  const handleMediaChange = (e) => {
    const file = e.target.files[0]
    if (file) {
      const nextMediaType = file.type.startsWith('video/') ? 'video' : 'image'
      setMediaFile(file)
      setMediaType(nextMediaType)

      if (preview) {
        URL.revokeObjectURL(preview)
      }

      setPreview(URL.createObjectURL(file))
    } else {
      if (preview) {
        URL.revokeObjectURL(preview)
      }
      setMediaFile(null)
      setMediaType('')
      setPreview(null)
    }
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!mediaFile || !mediaType) {
      alert('Please select an image or video')
      return
    }

    setLoading(true)
    try {
      const formData = new FormData()
      formData.append(mediaType, mediaFile)
      if (caption) {
        formData.append('caption', caption)
      }

      await axios.post('/api/posts/create/', formData)

      onPostCreated()
    } catch (error) {
      console.error('Post creation error:', error)
      const errorMessage = error.response?.data?.error || 
                          error.response?.data?.detail || 
                          error.response?.data?.message ||
                          (error.response?.data ? JSON.stringify(error.response.data) : error.message) ||
                          'Unknown error'
      alert('Error creating post: ' + errorMessage)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white dark:bg-gray-800 rounded-lg max-w-2xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        <div className="p-6">
          <div className="flex justify-between items-center mb-4">
            <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Create Post</h2>
            <button
              onClick={onClose}
              className="text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300 text-2xl"
            >
              ×
            </button>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Image or Video
              </label>
              <input
                type="file"
                accept="image/*,video/*"
                onChange={handleMediaChange}
                required
                className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded-md file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100"
              />
              {preview && (
                mediaType === 'video' ? (
                  <video
                    src={preview}
                    controls
                    className="mt-4 w-full max-h-96 rounded-lg bg-black"
                  />
                ) : (
                  <img
                    src={preview}
                    alt="Preview"
                    className="mt-4 w-full max-h-96 object-contain rounded-lg"
                  />
                )
              )}
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                Caption (Optional)
              </label>
              <textarea
                value={caption}
                onChange={(e) => setCaption(e.target.value)}
                rows="4"
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-white"
                placeholder="Write a caption with hashtags like #travel #friends"
              />
            </div>

            <div className="flex justify-end space-x-3">
              <button
                type="button"
                onClick={onClose}
                className="px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-md text-gray-700 dark:text-gray-300 hover:bg-gray-50 dark:hover:bg-gray-700"
              >
                Cancel
              </button>
              <button
                type="submit"
                disabled={loading || !mediaFile}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-700 dark:bg-blue-500 dark:hover:bg-blue-600 text-white rounded-md disabled:opacity-50"
              >
                {loading ? 'Creating...' : 'Create Post'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}

export default CreatePostModal
