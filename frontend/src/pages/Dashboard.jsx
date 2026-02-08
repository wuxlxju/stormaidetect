import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import axios from 'axios'
import './Dashboard.css'

const Dashboard = () => {
  const [files, setFiles] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchFiles()
  }, [])

  const fetchFiles = async () => {
    try {
      const response = await axios.get('/api/files/list')
      setFiles(response.data.files)
    } catch (error) {
      console.error('获取文件列表失败:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="loading"><div className="spinner"></div></div>
  }

  return (
    <div className="dashboard-page">
      <div className="container">
        <div className="dashboard-header">
          <h2>我的控制台</h2>
          <Link to="/upload" className="btn btn-primary">上传新文件</Link>
        </div>

        <div className="files-list">
          {files.length === 0 ? (
            <div className="empty-state">
              <p>还没有检测记录</p>
              <Link to="/upload" className="btn btn-primary">开始第一次检测</Link>
            </div>
          ) : (
            <div className="files-grid">
              {files.map(file => (
                <div key={file.id} className="file-card card">
                  <h3>{file.original_filename}</h3>
                  <div className="file-meta">
                    <p>字数: {file.word_count}</p>
                    <p>大小: {(file.file_size / 1024).toFixed(2)} KB</p>
                    <p>状态: <span className={`status status-${file.status}`}>
                      {file.status === 'completed' ? '已完成' : 
                       file.status === 'processing' ? '处理中' : '失败'}
                    </span></p>
                    <p>上传时间: {new Date(file.created_at).toLocaleString('zh-CN')}</p>
                  </div>
                  {file.status === 'completed' && file.pdf_path && (
                    <Link 
                      to={`/result/${file.id}`} 
                      className="btn btn-success"
                    >
                      查看报告
                    </Link>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default Dashboard

