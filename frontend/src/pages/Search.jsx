import { useEffect, useState } from 'react'
import axios from 'axios'
import { Link, useSearchParams } from 'react-router-dom'
import { renderTextWithHashtags } from '../utils/hashtags'
import { resolveMediaUrl } from '../utils/media'

const Search = () => {
  const [searchParams, setSearchParams] = useSearchParams()
  const [query, setQuery] = useState(searchParams.get('q') || '')
  const [users, setUsers] = useState([])
  const [hashtags, setHashtags] = useState([])
  const [posts, setPosts] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    setQuery(searchParams.get('q') || '')
  }, [searchParams])

  useEffect(() => {
    let isCancelled = false

    const fetchResults = async () => {
      setLoading(true)
      try {
        const trimmedQuery = query.trim()
        const [usersResponse, exploreResponse] = await Promise.all([
          trimmedQuery
            ? axios.get(`/api/auth/search/?q=${encodeURIComponent(trimmedQuery)}`)
            : Promise.resolve({ data: [] }),
          axios.get(`/api/posts/explore/${trimmedQuery ? `?q=${encodeURIComponent(trimmedQuery)}` : ''}`),
        ])

        if (isCancelled) {
          return
        }

        setUsers(usersResponse.data)
        setHashtags(exploreResponse.data.hashtags || [])
        setPosts(exploreResponse.data.posts || [])
      } catch (error) {
        if (!isCancelled) {
          console.error('Error loading explore results:', error)
          setUsers([])
          setHashtags([])
          setPosts([])
        }
      } finally {
        if (!isCancelled) {
          setLoading(false)
        }
      }
    }

    fetchResults()

    return () => {
      isCancelled = true
    }
  }, [query])

  const handleSearch = async (e) => {
    e.preventDefault()
    const trimmedQuery = query.trim()
    if (trimmedQuery) {
      setSearchParams({ q: trimmedQuery })
    } else {
      setSearchParams({})
    }
  }

  const handleHashtagClick = (tag) => {
    setSearchParams({ q: tag })
  }

  return (
    <div className="bg-gray-50 dark:bg-gray-900 rounded-lg p-6">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-2">Explore</h1>
        <p className="text-sm text-gray-500 dark:text-gray-400 mb-6">
          Search users and discover live hashtags from recent posts.
        </p>

        <form onSubmit={handleSearch} className="mb-6">
          <div className="flex space-x-2">
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
                  placeholder="Search username or hashtag..."
                  className="flex-1 px-4 py-2 border border-gray-300 dark:border-gray-600 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 dark:bg-gray-700 dark:text-white"
                />
                <button
                  type="submit"
                  disabled={loading}
                  className="bg-blue-600 hover:bg-blue-700 dark:bg-blue-500 dark:hover:bg-blue-600 text-white px-6 py-2 rounded-md font-medium disabled:opacity-50"
                >
                  {loading ? 'Searching...' : 'Search'}
                </button>
              </div>
            </form>

        <div className="mb-6">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
              {query.trim() ? 'Matching Hashtags' : 'Trending Hashtags'}
            </h2>
          </div>
          {hashtags.length > 0 ? (
            <div className="flex flex-wrap gap-3">
              {hashtags.map((hashtag) => (
                <button
                  key={hashtag.tag}
                  type="button"
                  onClick={() => handleHashtagClick(hashtag.tag)}
                  className="rounded-full bg-blue-100 px-4 py-2 text-sm font-semibold text-blue-700 hover:bg-blue-200"
                >
                  {hashtag.tag} <span className="text-blue-500">({hashtag.posts_count})</span>
                </button>
              ))}
            </div>
          ) : (
            !loading && (
              <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6 text-gray-500 dark:text-gray-400">
                No hashtags found yet.
              </div>
            )
          )}
        </div>

        {users.length > 0 && (
          <div className="bg-white dark:bg-gray-800 rounded-lg shadow mb-6">
            <div className="p-4 border-b border-gray-200 dark:border-gray-700">
              <h2 className="text-lg font-semibold text-gray-900 dark:text-white">Users</h2>
            </div>
            <div className="divide-y divide-gray-200">
              {users.map((user) => (
                <Link
                  key={user.id}
                  to={`/profile/${user.id}`}
                  className="block p-4 hover:bg-gray-50 dark:hover:bg-gray-700 transition"
                >
                  <div className="flex items-center space-x-4">
                    {user.profile_picture ? (
                      <img
                        src={resolveMediaUrl(user.profile_picture)}
                        alt={user.username}
                        className="w-12 h-12 rounded-full object-cover"
                      />
                    ) : (
                      <div className="w-12 h-12 rounded-full bg-gray-300 dark:bg-gray-600 flex items-center justify-center font-bold text-gray-600 dark:text-gray-300">
                        {user.username[0].toUpperCase()}
                      </div>
                    )}
                    <div>
                      <div className="font-semibold text-gray-900 dark:text-white">{user.username}</div>
                      {user.bio && (
                        <div className="text-sm text-gray-500 dark:text-gray-400">
                          {renderTextWithHashtags(user.bio)}
                        </div>
                      )}
                    </div>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        )}

        {users.length === 0 && query && !loading && (
          <div className="mb-6 text-center py-6 bg-white dark:bg-gray-800 rounded-lg shadow">
            <div className="text-base text-gray-500 dark:text-gray-400">No users found</div>
          </div>
        )}

        <div className="bg-white dark:bg-gray-800 rounded-lg shadow">
          <div className="p-4 border-b border-gray-200 dark:border-gray-700">
            <h2 className="text-lg font-semibold text-gray-900 dark:text-white">
              {query.trim() ? 'Posts For This Hashtag' : 'Explore Posts'}
            </h2>
          </div>
          {posts.length > 0 ? (
            <div className="grid grid-cols-2 gap-2 p-2 md:grid-cols-3">
              {posts.map((post) => (
                <div key={post.id} className="overflow-hidden rounded-lg bg-gray-100">
                  {post.media_type === 'video' || post.video ? (
                    <video
                      src={resolveMediaUrl(post.media_url || post.video)}
                      className="h-48 w-full object-cover bg-black"
                      muted
                    />
                  ) : (
                    <img
                      src={resolveMediaUrl(post.media_url || post.image)}
                      alt={post.caption || 'Post'}
                      className="h-48 w-full object-cover"
                    />
                  )}
                  <div className="p-3">
                    <Link
                      to={`/profile/${post.user.id}`}
                      className="block text-sm font-semibold text-gray-900 dark:text-white"
                    >
                      {post.user.username}
                    </Link>
                    {post.caption && (
                      <div className="mt-1 text-sm text-gray-600 dark:text-gray-300 line-clamp-3">
                        {renderTextWithHashtags(post.caption, 'text-blue-600 dark:text-blue-400 font-medium')}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            !loading && (
              <div className="p-6 text-gray-500 dark:text-gray-400">
                No posts found for this hashtag yet.
              </div>
            )
          )}
        </div>
      </div>
    </div>
  )
}

export default Search
