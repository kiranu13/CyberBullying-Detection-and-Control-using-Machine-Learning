import { useState, useEffect } from 'react'
import axios from 'axios'
import Navbar from '../components/Navbar'

const AdminDashboard = () => {
  const [stats, setStats] = useState(null)
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(true)
  const [statusFilter, setStatusFilter] = useState('ALL')

  useEffect(() => {
    fetchDashboardData()
    fetchReports()
  }, [])

  const fetchDashboardData = async () => {
    try {
      const response = await axios.get('/api/comments/admin/dashboard/')
      setStats(response.data)
    } catch (error) {
      console.error('Error fetching dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchReports = async () => {
    try {
      const response = await axios.get('/api/comments/reports/')
      // Handle paginated or non-paginated responses
      const reportsData = response.data.results || response.data
      setReports(Array.isArray(reportsData) ? reportsData : [])
    } catch (error) {
      console.error('Error fetching reports:', error)
      if (error.response?.status === 403) {
        alert('You do not have permission to access the admin dashboard.')
      }
    }
  }

  const handleReviewReport = async (reportId, action) => {
    try {
      await axios.patch(`/api/comments/reports/${reportId}/review/`, { action })
      fetchReports()
      fetchDashboardData()
    } catch (error) {
      console.error('Error reviewing report:', error)
      alert('Error processing report')
    }
  }

  const handleDeleteComment = async (commentId) => {
    if (!window.confirm('Are you sure you want to delete this comment?')) {
      return
    }

    try {
      await axios.delete(`/api/comments/${commentId}/admin/`)
      fetchReports()
      fetchDashboardData()
    } catch (error) {
      console.error('Error deleting comment:', error)
      alert('Error deleting comment')
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
        <Navbar />
        <div className="text-center py-12">
          <div className="text-xl text-gray-500 dark:text-gray-400">Loading...</div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      <Navbar />
      <div className="max-w-6xl mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white mb-6">Admin Dashboard</h1>

        {stats && (
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
              <div className="text-sm text-gray-500 dark:text-gray-400">Total Comments</div>
              <div className="text-3xl font-bold text-gray-900 dark:text-white">{stats.total_comments}</div>
            </div>
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
              <div className="text-sm text-gray-500 dark:text-gray-400">Safe Comments</div>
              <div className="text-3xl font-bold text-green-600 dark:text-green-400">{stats.safe_comments}</div>
            </div>
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
              <div className="text-sm text-gray-500 dark:text-gray-400">Toxic Comments</div>
              <div className="text-3xl font-bold text-red-600 dark:text-red-400">{stats.toxic_comments}</div>
            </div>
            <div className="bg-white dark:bg-gray-800 rounded-lg shadow p-6">
              <div className="text-sm text-gray-500 dark:text-gray-400">Total Reports</div>
              <div className="text-3xl font-bold text-blue-600 dark:text-blue-400">{stats.total_reports}</div>
            </div>
          </div>
        )}

        <div className="bg-white dark:bg-gray-800 rounded-lg shadow">
          <div className="p-6 border-b border-gray-200 dark:border-gray-700">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-2xl font-bold text-gray-900 dark:text-white">Comment Reports</h2>
              <div className="flex items-center space-x-2">
                <label className="text-sm text-gray-600">Filter by status:</label>
                <select
                  value={statusFilter}
                  onChange={(e) => setStatusFilter(e.target.value)}
                  className="border border-gray-300 rounded-md px-3 py-1 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="ALL">All Reports</option>
                  <option value="PENDING">Pending</option>
                  <option value="ACCEPTED">Accepted</option>
                  <option value="REJECTED">Rejected</option>
                  <option value="DELETED">Deleted</option>
                </select>
              </div>
            </div>
          </div>
          <div className="divide-y divide-gray-200">
            {reports.length === 0 ? (
              <div className="p-6 text-center text-gray-500">No reports</div>
            ) : (
              reports
                .filter(report => statusFilter === 'ALL' || report.status === statusFilter)
                .map((report) => (
                <div key={report.id} className="p-6">
                  <div className="flex justify-between items-start mb-4">
                    <div className="flex-1">
                      <div className="flex items-center space-x-2 mb-2">
                        <span className={`px-2 py-1 rounded text-xs font-semibold ${
                          report.status === 'PENDING' ? 'bg-yellow-100 text-yellow-800' :
                          report.status === 'ACCEPTED' ? 'bg-green-100 text-green-800' :
                          report.status === 'REJECTED' ? 'bg-gray-100 text-gray-800' :
                          'bg-red-100 text-red-800'
                        }`}>
                          {report.status}
                        </span>
                        {report.comment && report.comment.is_toxic && (
                          <span className="px-2 py-1 rounded text-xs font-semibold bg-red-100 text-red-800">
                            TOXIC ({report.comment.severity})
                          </span>
                        )}
                        {report.comment && !report.comment.is_toxic && (
                          <span className="px-2 py-1 rounded text-xs font-semibold bg-green-100 text-green-800">
                            SAFE
                          </span>
                        )}
                      </div>
                      <p className="text-gray-900 font-semibold mb-2">Comment:</p>
                      <p className="text-gray-700 mb-2 bg-gray-50 p-3 rounded border">
                        {report.comment && report.comment.text ? report.comment.text : 'Comment has been deleted'}
                      </p>
                      <div className="grid grid-cols-2 gap-2 text-sm text-gray-600 mb-2">
                        <div>
                          <span className="font-semibold">Comment by:</span> {report.comment && report.comment.user ? report.comment.user.username : 'N/A (Deleted)'}
                        </div>
                        <div>
                          <span className="font-semibold">Reported by:</span> {report.reported_by.username}
                        </div>
                        <div>
                          <span className="font-semibold">Reported on:</span> {new Date(report.created_at).toLocaleString()}
                        </div>
                        <div>
                          <span className="font-semibold">Last updated:</span> {new Date(report.updated_at).toLocaleString()}
                        </div>
                      </div>
                      <p className="text-sm text-gray-700 mb-2">
                        <span className="font-semibold">Reason:</span> {report.reason}
                      </p>
                    </div>
                  </div>
                  <div className="mt-4">
                    {report.status === 'PENDING' ? (
                      <div className="flex flex-wrap gap-2">
                        <button
                          onClick={() => handleReviewReport(report.id, 'accept')}
                          className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-md text-sm font-medium"
                        >
                          Accept Report
                        </button>
                        <button
                          onClick={() => handleReviewReport(report.id, 'reject')}
                          className="bg-gray-600 hover:bg-gray-700 text-white px-4 py-2 rounded-md text-sm font-medium"
                        >
                          Reject Report
                        </button>
                        <button
                          onClick={() => handleReviewReport(report.id, 'delete')}
                          className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-md text-sm font-medium"
                        >
                          Delete Comment (via Report)
                        </button>
                        {report.comment && (
                          <button
                            onClick={() => handleDeleteComment(report.comment.id)}
                            className="bg-red-800 hover:bg-red-900 text-white px-4 py-2 rounded-md text-sm font-medium"
                          >
                            Delete Comment (Direct)
                          </button>
                        )}
                      </div>
                    ) : (
                      <div className="text-sm text-gray-500 italic">
                        {report.status === 'ACCEPTED' && 'This report has been accepted.'}
                        {report.status === 'REJECTED' && 'This report has been rejected.'}
                        {report.status === 'DELETED' && 'The comment has been deleted. Report remains for audit trail.'}
                      </div>
                    )}
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default AdminDashboard

