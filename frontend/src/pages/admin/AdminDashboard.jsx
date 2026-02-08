import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import axios from 'axios'
import '../Dashboard.css'

const AdminDashboard = () => {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchStats()
  }, [])

  const fetchStats = async () => {
    try {
      const response = await axios.get('/api/admin/dashboard')
      setStats(response.data)
    } catch (error) {
      console.error('获取统计数据失败:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="loading"><div className="spinner"></div></div>
  }

  if (!stats) {
    return <div className="error">无法加载统计数据</div>
  }

  return (
    <div className="dashboard-page">
      <div className="container">
        <div className="dashboard-header">
          <h2>管理后台</h2>
          <div>
            <Link to="/admin/users" className="btn btn-primary">用户管理</Link>
          </div>
        </div>

        <div className="stats-grid">
          <div className="stat-card card">
            <h3>总用户数</h3>
            <div className="stat-value">{stats.total_users}</div>
          </div>
          
          <div className="stat-card card">
            <h3>今日新增用户</h3>
            <div className="stat-value">{stats.new_users_today}</div>
            {stats.new_users_yesterday > 0 && (
              <div className="stat-change">
                较昨日: {stats.new_users_today - stats.new_users_yesterday > 0 ? '+' : ''}
                {stats.new_users_today - stats.new_users_yesterday}
              </div>
            )}
          </div>
          
          <div className="stat-card card">
            <h3>今日检测文件数</h3>
            <div className="stat-value">{stats.files_today}</div>
            {stats.files_yesterday > 0 && (
              <div className="stat-change">
                较昨日: {stats.files_today - stats.files_yesterday > 0 ? '+' : ''}
                {stats.files_today - stats.files_yesterday}
              </div>
            )}
          </div>
          
          <div className="stat-card card">
            <h3>今日访问量</h3>
            <div className="stat-value">{stats.checks_today}</div>
            {stats.checks_yesterday > 0 && (
              <div className="stat-change">
                较昨日: {stats.checks_today - stats.checks_yesterday > 0 ? '+' : ''}
                {stats.checks_today - stats.checks_yesterday}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default AdminDashboard

