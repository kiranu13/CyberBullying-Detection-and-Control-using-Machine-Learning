import { useEffect, useState } from 'react'
import { useParams, Link } from 'react-router-dom'
import axios from 'axios'
import { useAuth } from '../contexts/AuthContext'
import PostCard from '../components/PostCard'
import { renderTextWithHashtags } from '../utils/hashtags'
import { resolveMediaUrl } from '../utils/media'

const Profile = () => {
  const { userId } = useParams()
  const { user: currentUser, checkAuth } = useAuth()
  const [user, setUser] = useState(null)
  const [posts, setPosts] = useState([])
  const [savedPosts, setSavedPosts] = useState([])
  const [loading, setLoading] = useState(true)
  const [followLoading, setFollowLoading] = useState(false)
  const [activeTab, setActiveTab] = useState('posts')
  const [editingProfile, setEditingProfile] = useState(false)
  const [savingProfile, setSavingProfile] = useState(false)
  const [profileForm, setProfileForm] = useState({
    username: '',
    email: '',
    bio: '',
  })
  const [profileImageFile, setProfileImageFile] = useState(null)
  const [profileImagePreview, setProfileImagePreview] = useState('')
  const [connectionsOpen, setConnectionsOpen] = useState('')
  const [connections, setConnections] = useState([])
  const [connectionsLoading, setConnectionsLoading] = useState(false)

  const targetUserId = userId || currentUser?.id

  useEffect(() => {
    if (targetUserId) {
      fetchUserProfile()
      fetchUserPosts()
      if (targetUserId === currentUser?.id) {
        fetchSavedPosts()
      }
    }
  }, [targetUserId])

  useEffect(() => {
    return () => {
      if (profileImagePreview) {
        URL.revokeObjectURL(profileImagePreview)
      }
    }
  }, [profileImagePreview])

  const fetchUserProfile = async () => {
    try {
      const response = await axios.get(`/api/auth/users/${targetUserId}/`)
      setUser(response.data)
    } catch (error) {
      console.error('Error fetching user profile:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchUserPosts = async () => {
    try {
      const response = await axios.get(`/api/posts/user/${targetUserId}/`)
      setPosts(response.data.results || response.data)
    } catch (error) {
      console.error('Error fetching user posts:', error)
    }
  }

  const fetchSavedPosts = async () => {
    try {
      const response = await axios.get('/api/posts/saved/')
      setSavedPosts(response.data.results || response.data)
    } catch (error) {
      console.error('Error fetching saved posts:', error)
    }
  }

  const handleFollowToggle = async () => {
    if (!user || user.is_self) {
      return
    }

    setFollowLoading(true)
    try {
      if (user.is_following) {
        await axios.delete(`/api/auth/users/${user.id}/follow/`)
      } else {
        await axios.post(`/api/auth/users/${user.id}/follow/`)
      }

      await Promise.all([fetchUserProfile(), checkAuth()])
    } catch (error) {
      const errorMessage =
        error.response?.data?.error ||
        error.response?.data?.detail ||
        error.message ||
        'Unknown error'
      alert(`Error updating follow status: ${errorMessage}`)
    } finally {
      setFollowLoading(false)
    }
  }

  const openConnections = async (type) => {
    if (!user) {
      return
    }

    setConnectionsOpen(type)
    setConnectionsLoading(true)
    try {
      const response = await axios.get(`/api/auth/users/${user.id}/${type}/`)
      setConnections(response.data)
    } catch (error) {
      console.error(`Error fetching ${type}:`, error)
      setConnections([])
    } finally {
      setConnectionsLoading(false)
    }
  }

  const closeConnections = () => {
    setConnectionsOpen('')
    setConnections([])
  }

  const startEditingProfile = () => {
    if (!user) {
      return
    }

    setProfileForm({
      username: user.username || '',
      email: user.email || '',
      bio: user.bio || '',
    })
    setProfileImageFile(null)
    if (profileImagePreview) {
      URL.revokeObjectURL(profileImagePreview)
      setProfileImagePreview('')
    }
    setEditingProfile(true)
  }

  const cancelEditingProfile = () => {
    if (profileImagePreview) {
      URL.revokeObjectURL(profileImagePreview)
      setProfileImagePreview('')
    }
    setProfileImageFile(null)
    setEditingProfile(false)
  }

  const handleProfileFieldChange = (event) => {
    const { name, value } = event.target
    setProfileForm((prev) => ({
      ...prev,
      [name]: value,
    }))
  }

  const handleProfileImageChange = (event) => {
    const file = event.target.files?.[0]
    if (!file) {
      return
    }

    if (profileImagePreview) {
      URL.revokeObjectURL(profileImagePreview)
    }

    setProfileImageFile(file)
    setProfileImagePreview(URL.createObjectURL(file))
  }

  const handleProfileSave = async (event) => {
    event.preventDefault()

    setSavingProfile(true)
    try {
      const formData = new FormData()
      formData.append('username', profileForm.username.trim())
      formData.append('email', profileForm.email.trim())
      formData.append('bio', profileForm.bio)
      if (profileImageFile) {
        formData.append('profile_picture', profileImageFile)
      }

      const response = await axios.patch('/api/auth/profile/', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })

      setUser(response.data)
      if (profileImagePreview) {
        URL.revokeObjectURL(profileImagePreview)
      }
      setProfileImagePreview('')
      setProfileImageFile(null)
      setEditingProfile(false)
      await checkAuth()
    } catch (error) {
      const responseData = error.response?.data
      const errorMessage =
        responseData?.username?.[0] ||
        responseData?.email?.[0] ||
        responseData?.profile_picture?.[0] ||
        responseData?.detail ||
        error.message ||
        'Unknown error'
      alert(`Error updating profile: ${errorMessage}`)
    } finally {
      setSavingProfile(false)
    }
  }

  if (loading) {
    return (
      <div className="bg-gray-50 dark:bg-gray-900 rounded-lg">
        <div className="text-center py-12">
          <div className="text-xl text-gray-500 dark:text-gray-400">Loading...</div>
        </div>
      </div>
    )
  }

  if (!user) {
    return (
      <div className="bg-gray-50 dark:bg-gray-900 rounded-lg">
        <div className="text-center py-12">
          <div className="text-xl text-red-500 dark:text-red-400">User not found</div>
        </div>
      </div>
    )
  }

  const displayedProfilePicture = profileImagePreview || resolveMediaUrl(user.profile_picture)
  const isOwnProfile = user.is_self
  const visiblePosts = isOwnProfile && activeTab === 'saved' ? savedPosts : posts

  return (
    <div className="bg-gray-50 dark:bg-gray-900 rounded-lg">
      <div className="max-w-4xl mx-auto px-4 py-8">
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 mb-6">
          <div className="flex flex-col gap-6 md:flex-row md:items-start md:justify-between">
            <div className="flex items-start space-x-6">
              {displayedProfilePicture ? (
                <img
                  src={displayedProfilePicture}
                  alt={user.username}
                  className="w-24 h-24 rounded-full object-cover"
                />
              ) : (
                <div className="w-24 h-24 rounded-full bg-gray-300 flex items-center justify-center text-3xl font-bold text-gray-600">
                  {user.username[0].toUpperCase()}
                </div>
              )}

              <div className="flex-1">
                {editingProfile ? (
                  <form onSubmit={handleProfileSave} className="space-y-3">
                    <input
                      type="text"
                      name="username"
                      value={profileForm.username}
                      onChange={handleProfileFieldChange}
                      placeholder="Username"
                      className="w-full rounded-lg border border-gray-300 px-3 py-2 text-gray-900"
                      required
                    />
                    <input
                      type="email"
                      name="email"
                      value={profileForm.email}
                      onChange={handleProfileFieldChange}
                      placeholder="Email"
                      className="w-full rounded-lg border border-gray-300 px-3 py-2 text-gray-900"
                      required
                    />
                    <textarea
                      name="bio"
                      value={profileForm.bio}
                      onChange={handleProfileFieldChange}
                      placeholder="Bio"
                      rows="4"
                      className="w-full rounded-lg border border-gray-300 px-3 py-2 text-gray-900"
                    />
                    <input
                      type="file"
                      accept="image/*"
                      onChange={handleProfileImageChange}
                      className="w-full text-sm text-gray-600"
                    />
                    <div className="flex flex-wrap gap-3">
                      <button
                        type="submit"
                        disabled={savingProfile}
                        className="rounded-lg bg-blue-600 px-5 py-2 font-semibold text-white hover:bg-blue-700 disabled:opacity-50"
                      >
                        {savingProfile ? 'Saving...' : 'Save Profile'}
                      </button>
                      <button
                        type="button"
                        onClick={cancelEditingProfile}
                        disabled={savingProfile}
                        className="rounded-lg bg-gray-200 px-5 py-2 font-semibold text-gray-700 hover:bg-gray-300 disabled:opacity-50"
                      >
                        Cancel
                      </button>
                    </div>
                  </form>
                ) : (
                  <>
                    <h1 className="text-3xl font-bold text-gray-900 dark:text-white">{user.username}</h1>
                    <p className="mt-1 text-sm text-gray-500 dark:text-gray-400">{user.email}</p>
                    {user.bio && (
                      <p className="text-gray-600 dark:text-gray-300 mt-2">
                        {renderTextWithHashtags(user.bio)}
                      </p>
                    )}
                  </>
                )}

                <div className="mt-4 flex flex-wrap gap-6">
                  <button
                    type="button"
                    className="text-left"
                    onClick={() => document.getElementById('profile-posts')?.scrollIntoView({ behavior: 'smooth' })}
                  >
                    <span className="block text-lg font-bold text-gray-900 dark:text-white">
                      {user.posts_count}
                    </span>
                    <span className="text-sm text-gray-500 dark:text-gray-400">Posts</span>
                  </button>
                  <button type="button" className="text-left" onClick={() => openConnections('followers')}>
                    <span className="block text-lg font-bold text-gray-900 dark:text-white">
                      {user.followers_count}
                    </span>
                    <span className="text-sm text-gray-500 dark:text-gray-400">Followers</span>
                  </button>
                  <button type="button" className="text-left" onClick={() => openConnections('following')}>
                    <span className="block text-lg font-bold text-gray-900 dark:text-white">
                      {user.following_count}
                    </span>
                    <span className="text-sm text-gray-500 dark:text-gray-400">Following</span>
                  </button>
                </div>
                {isOwnProfile && (
                  <div className="mt-4 flex gap-2">
                    <button
                      type="button"
                      onClick={() => setActiveTab('posts')}
                      className={`rounded-md px-3 py-1 text-sm font-semibold ${
                        activeTab === 'posts'
                          ? 'bg-blue-600 text-white'
                          : 'bg-gray-100 text-gray-700'
                      }`}
                    >
                      My Posts
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setActiveTab('saved')
                        fetchSavedPosts()
                      }}
                      className={`rounded-md px-3 py-1 text-sm font-semibold ${
                        activeTab === 'saved'
                          ? 'bg-blue-600 text-white'
                          : 'bg-gray-100 text-gray-700'
                      }`}
                    >
                      Saved Posts
                    </button>
                  </div>
                )}
                <div className="mt-4 space-y-1">
                  <p className="text-sm text-gray-500 dark:text-gray-400">
                    Harassment Strikes: <span className="font-semibold">{user.harassment_strikes}/5</span>
                  </p>
                  {!user.can_comment && (
                    <p className="text-sm text-red-600 dark:text-red-400 font-semibold">
                      Commenting disabled due to excessive strikes
                    </p>
                  )}
                </div>
              </div>
            </div>

            {user.is_self ? (
              !editingProfile && (
                <button
                  type="button"
                  onClick={startEditingProfile}
                  className="rounded-lg bg-blue-600 px-5 py-2 font-semibold text-white hover:bg-blue-700"
                >
                  Edit Profile
                </button>
              )
            ) : (
              <button
                type="button"
                onClick={handleFollowToggle}
                disabled={followLoading}
                className={`rounded-lg px-5 py-2 font-semibold text-white transition ${
                  user.is_following
                    ? 'bg-gray-600 hover:bg-gray-700'
                    : 'bg-blue-600 hover:bg-blue-700'
                } disabled:opacity-50`}
              >
                {followLoading ? 'Updating...' : user.is_following ? 'Unfollow' : 'Follow'}
              </button>
            )}
          </div>
        </div>

        <h2 id="profile-posts" className="text-2xl font-bold text-gray-900 dark:text-white mb-4">
          {isOwnProfile && activeTab === 'saved' ? 'Saved Posts' : 'Posts'}
        </h2>
        {visiblePosts.length === 0 ? (
          <div className="text-center py-12 bg-white dark:bg-gray-800 rounded-lg shadow">
            <div className="text-xl text-gray-500 dark:text-gray-400">
              {isOwnProfile && activeTab === 'saved' ? 'No saved posts yet' : 'No posts yet'}
            </div>
          </div>
        ) : (
          <div className="space-y-6">
            {visiblePosts.map((post) => (
              <PostCard
                key={`${activeTab}-${post.id}`}
                post={post}
                onUpdate={activeTab === 'saved' ? fetchSavedPosts : fetchUserPosts}
              />
            ))}
          </div>
        )}
      </div>

      {connectionsOpen && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 px-4"
          onClick={closeConnections}
        >
          <div
            className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl dark:bg-gray-800"
            onClick={(event) => event.stopPropagation()}
          >
            <div className="mb-4 flex items-center justify-between">
              <h3 className="text-xl font-bold text-gray-900 dark:text-white">
                {connectionsOpen === 'followers' ? 'Followers' : 'Following'}
              </h3>
              <button
                type="button"
                onClick={closeConnections}
                className="text-2xl leading-none text-gray-500 hover:text-gray-700 dark:text-gray-300"
              >
                x
              </button>
            </div>

            {connectionsLoading ? (
              <p className="text-gray-500 dark:text-gray-400">Loading...</p>
            ) : connections.length === 0 ? (
              <p className="text-gray-500 dark:text-gray-400">
                No {connectionsOpen} yet.
              </p>
            ) : (
              <div className="max-h-96 space-y-3 overflow-y-auto">
                {connections.map((connection) => (
                  <Link
                    key={connection.id}
                    to={`/profile/${connection.id}`}
                    className="flex items-center gap-3 rounded-lg px-2 py-2 hover:bg-gray-100 dark:hover:bg-gray-700"
                    onClick={closeConnections}
                  >
                    {connection.profile_picture ? (
                      <img
                        src={resolveMediaUrl(connection.profile_picture)}
                        alt={connection.username}
                        className="h-12 w-12 rounded-full object-cover"
                      />
                    ) : (
                      <div className="flex h-12 w-12 items-center justify-center rounded-full bg-gray-300 font-bold text-gray-700">
                        {connection.username[0].toUpperCase()}
                      </div>
                    )}
                    <div>
                      <p className="font-semibold text-gray-900 dark:text-white">
                        {connection.username}
                      </p>
                      {connection.bio ? (
                        <p className="text-sm text-gray-500 dark:text-gray-400">
                          {connection.bio}
                        </p>
                      ) : null}
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default Profile
