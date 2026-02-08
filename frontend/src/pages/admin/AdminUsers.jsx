import React, { useState, useEffect } from 'react'
import axios from 'axios'
import '../Dashboard.css'

const AdminUsers = () => {
  const [users, setUsers] = useState([])
  const [loading, setLoading] = useState(true)
  const [search, setSearch] = useState('')
  const [editingUser, setEditingUser] = useState(null)
  const [points, setPoints] = useState('')

  useEffect(() => {
    fetchUsers()
  }, [])

  const fetchUsers = async () => {
    try {
      const response = await axios.get('/api/admin/users', {
        params: { search }
      })
      setUsers(response.data.users)
    } catch (error) {
      console.error('获取用户列表失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleBlock = async (userId, isBlocked) => {
    try {
      await axios.post(`/api/admin/users/${userId}/block`, { is_blocked: !isBlocked })
      fetchUsers()
    } catch (error) {
      alert('操作失败: ' + (error.response?.data?.error || '未知错误'))
    }
  }

  const handleUpdatePoints = async (userId) => {
    try {
      await axios.post(`/api/admin/users/${userId}/points`, { points: parseInt(points) })
      setEditingUser(null)
      setPoints('')
      fetchUsers()
    } catch (error) {
      alert('更新失败: ' + (error.response?.data?.error || '未知错误'))
    }
  }

  if (loading) {
    return <div className="loading"><div className="spinner"></div></div>
  }

  return (
    <div className="dashboard-page">
      <div className="container">
        <div className="dashboard-header">
          <h2>用户管理</h2>
          <div>
            <input
              type="text"
              className="input"
              placeholder="搜索邮箱..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              onKeyPress={(e) => e.key === 'Enter' && fetchUsers()}
              style={{ width: '300px', marginRight: '10px' }}
            />
            <button onClick={fetchUsers} className="btn btn-primary">搜索</button>
          </div>
        </div>

        <div className="users-table card">
          <table style={{ width: '100%', borderCollapse: 'collapse' }}>
            <thead>
              <tr style={{ borderBottom: '2px solid #ddd' }}>
                <th style={{ padding: '12px', textAlign: 'left' }}>邮箱</th>
                <th style={{ padding: '12px', textAlign: 'left' }}>点数</th>
                <th style={{ padding: '12px', textAlign: 'left' }}>状态</th>
                <th style={{ padding: '12px', textAlign: 'left' }}>注册时间</th>
                <th style={{ padding: '12px', textAlign: 'left' }}>操作</th>
              </tr>
            </thead>
            <tbody>
              {users.map(user => (
                <tr key={user.id} style={{ borderBottom: '1px solid #eee' }}>
                  <td style={{ padding: '12px' }}>{user.email}</td>
                  <td style={{ padding: '12px' }}>
                    {editingUser === user.id ? (
                      <input
                        type="number"
                        className="input"
                        value={points}
                        onChange={(e) => setPoints(e.target.value)}
                        style={{ width: '100px' }}
                      />
                    ) : (
                      user.points
                    )}
                  </td>
                  <td style={{ padding: '12px' }}>
                    {user.is_blocked ? (
                      <span className="status status-failed">已封禁</span>
                    ) : (
                      <span className="status status-completed">正常</span>
                    )}
                  </td>
                  <td style={{ padding: '12px' }}>
                    {new Date(user.created_at).toLocaleDateString('zh-CN')}
                  </td>
                  <td style={{ padding: '12px' }}>
                    <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
                      {editingUser === user.id ? (
                        <>
                          <button
                            onClick={() => handleUpdatePoints(user.id)}
                            className="btn btn-success"
                            style={{ fontSize: '12px', padding: '6px 12px' }}
                          >
                            保存
                          </button>
                          <button
                            onClick={() => {
                              setEditingUser(null)
                              setPoints('')
                            }}
                            className="btn btn-secondary"
                            style={{ fontSize: '12px', padding: '6px 12px' }}
                          >
                            取消
                          </button>
                        </>
                      ) : (
                        <>
                          <button
                            onClick={() => {
                              setEditingUser(user.id)
                              setPoints(user.points)
                            }}
                            className="btn btn-primary"
                            style={{ fontSize: '12px', padding: '6px 12px' }}
                          >
                            修改点数
                          </button>
                          <button
                            onClick={() => handleBlock(user.id, user.is_blocked)}
                            className={`btn ${user.is_blocked ? 'btn-success' : 'btn-danger'}`}
                            style={{ fontSize: '12px', padding: '6px 12px' }}
                          >
                            {user.is_blocked ? '解封' : '封禁'}
                          </button>
                        </>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

export default AdminUsers

