import React, { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import axios from 'axios'
import './Result.css'

const Result = () => {
  const { fileId } = useParams()
  const navigate = useNavigate()
  const [file, setFile] = useState(null)
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [downloading, setDownloading] = useState(false)

  useEffect(() => {
    fetchFileData()
  }, [fileId])

  const fetchFileData = async () => {
    try {
      const response = await axios.get(`/api/files/${fileId}`)
      setFile(response.data.file)
      
      // 如果有summary数据，也获取
      if (response.data.summary) {
        setSummary(response.data.summary)
      }
    } catch (error) {
      console.error('获取文件信息失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleDownload = async () => {
    setDownloading(true)
    try {
      const response = await axios.get(`/api/files/download/${fileId}`, {
        responseType: 'blob'
      })
      
      // 创建下载链接
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `AI检测报告_${file.original_filename}.pdf`)
      document.body.appendChild(link)
      link.click()
      link.remove()
      window.URL.revokeObjectURL(url)
    } catch (error) {
      alert('下载失败，请重试')
    } finally {
      setDownloading(false)
    }
  }

  if (loading) {
    return <div className="loading"><div className="spinner"></div></div>
  }

  if (!file) {
    return (
      <div className="result-page">
        <div className="container">
          <div className="error">文件不存在</div>
        </div>
      </div>
    )
  }

  if (file.status !== 'completed') {
    return (
      <div className="result-page">
        <div className="container">
          <div className="card">
            <h2>文件处理中</h2>
            <p>文件正在处理中，请稍候...</p>
            <button onClick={() => navigate('/dashboard')} className="btn btn-secondary">
              返回控制台
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="result-page">
      <div className="container">
        <div className="result-header">
          <h2>检测结果</h2>
          <button onClick={() => navigate('/dashboard')} className="btn btn-secondary">
            返回控制台
          </button>
        </div>

        <div className="result-summary card">
          <h3>检测简报</h3>
          <div className="summary-grid">
            <div className="summary-item">
              <div className="summary-label">文件名</div>
              <div className="summary-value">{file.original_filename}</div>
            </div>
            <div className="summary-item">
              <div className="summary-label">字数</div>
              <div className="summary-value">{file.word_count}</div>
            </div>
            {summary && (
              <>
                <div className="summary-item">
                  <div className="summary-label">AI生成概率</div>
                  <div className="summary-value highlight">
                    {(summary.ai_score * 100).toFixed(1)}%
                  </div>
                </div>
                <div className="summary-item">
                  <div className="summary-label">人工撰写概率</div>
                  <div className="summary-value highlight success">
                    {(summary.human_score * 100).toFixed(1)}%
                  </div>
                </div>
              </>
            )}
          </div>
        </div>

        <div className="result-actions card">
          <h3>下载完整报告</h3>
          <p>点击下方按钮下载包含详细分析的PDF报告</p>
          <button 
            onClick={handleDownload} 
            className="btn btn-primary btn-large"
            disabled={downloading}
          >
            {downloading ? '下载中...' : '下载PDF报告'}
          </button>
        </div>

        <div className="result-note card">
          <h4>注意事项</h4>
          <ul>
            <li>PDF报告将在24小时后自动删除</li>
            <li>请及时下载并保存报告</li>
            <li>报告仅供参考，不构成任何法律意见</li>
          </ul>
        </div>
      </div>
    </div>
  )
}

export default Result

