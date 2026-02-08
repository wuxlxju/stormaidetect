import React, { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useDropzone } from 'react-dropzone'
import axios from 'axios'
import { useAuth } from '../contexts/AuthContext'
import './Upload.css'

const Upload = () => {
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [progress, setProgress] = useState(0)
  const [error, setError] = useState('')
  const [pointsRequired, setPointsRequired] = useState(10)
  const [showConfirm, setShowConfirm] = useState(false)
  const navigate = useNavigate()
  const { user, fetchUser } = useAuth()

  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      const selectedFile = acceptedFiles[0]
      
      // 检查文件大小（10MB）
      if (selectedFile.size > 10 * 1024 * 1024) {
        setError('文件大小不能超过10MB')
        return
      }
      
      // 检查文件类型
      const ext = selectedFile.name.split('.').pop().toLowerCase()
      if (!['docx', 'txt'].includes(ext)) {
        setError('仅支持.docx和.txt文件')
        return
      }
      
      setFile(selectedFile)
      setError('')
      setShowConfirm(true)
    }
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt']
    },
    multiple: false
  })

  const handleUpload = async () => {
    if (!file) return
    
    if (user.points < pointsRequired) {
      setError(`点数不足，需要${pointsRequired}点，当前有${user.points}点`)
      setShowConfirm(false)
      return
    }

    setUploading(true)
    setError('')
    setProgress(0)

    const formData = new FormData()
    formData.append('file', file)

    try {
      // 模拟进度
      const progressInterval = setInterval(() => {
        setProgress(prev => {
          if (prev >= 90) {
            clearInterval(progressInterval)
            return 90
          }
          return prev + 10
        })
      }, 500)

      const response = await axios.post('/api/files/upload', formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        },
        onUploadProgress: (progressEvent) => {
          const percentCompleted = Math.round(
            (progressEvent.loaded * 90) / progressEvent.total
          )
          setProgress(percentCompleted)
        }
      })

      clearInterval(progressInterval)
      setProgress(100)
      
      // 更新用户点数
      await fetchUser()
      
      // 跳转到结果页
      setTimeout(() => {
        navigate(`/result/${response.data.file.id}`)
      }, 1000)
    } catch (err) {
      setError(err.response?.data?.error || '上传失败，请重试')
      setProgress(0)
    } finally {
      setUploading(false)
      setShowConfirm(false)
    }
  }

  const cancelUpload = () => {
    setFile(null)
    setShowConfirm(false)
    setError('')
  }

  return (
    <div className="upload-page">
      <div className="container">
        <h2>上传文件进行AI检测</h2>
        
        {error && <div className="error">{error}</div>}
        
        {!showConfirm && !uploading && (
          <div className="upload-area">
            <div {...getRootProps()} className={`dropzone ${isDragActive ? 'active' : ''}`}>
              <input {...getInputProps()} />
              <div className="dropzone-content">
                <p className="dropzone-icon">📄</p>
                <p>拖拽文件到此处，或点击选择文件</p>
                <p className="dropzone-hint">支持 .docx 和 .txt 格式，最大10MB</p>
              </div>
            </div>
            
            {file && (
              <div className="file-info">
                <p><strong>已选择文件：</strong>{file.name}</p>
                <p><strong>文件大小：</strong>{(file.size / 1024).toFixed(2)} KB</p>
              </div>
            )}
          </div>
        )}

        {showConfirm && !uploading && (
          <div className="confirm-dialog card">
            <h3>确认检测</h3>
            <p>文件：{file.name}</p>
            <p>本次检测将消耗 <strong>{pointsRequired}</strong> 点数</p>
            <p>当前点数：{user.points}</p>
            <p>检测后剩余点数：{user.points - pointsRequired}</p>
            <div className="confirm-actions">
              <button onClick={handleUpload} className="btn btn-primary">
                确认检测
              </button>
              <button onClick={cancelUpload} className="btn btn-secondary">
                取消
              </button>
            </div>
          </div>
        )}

        {uploading && (
          <div className="upload-progress card">
            <h3>正在处理文件...</h3>
            <div className="progress-bar">
              <div className="progress-bar-fill" style={{ width: `${progress}%` }}></div>
            </div>
            <p>{progress}%</p>
            <p className="upload-hint">请稍候，正在生成检测报告...</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default Upload

