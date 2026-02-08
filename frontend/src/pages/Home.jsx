import React from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import './Home.css'

const Home = () => {
  const { user } = useAuth()

  return (
    <div className="home">
      <div className="hero">
        <div className="container">
          <h1>AI检测平台</h1>
          <p className="subtitle">专为留学生打造的AI内容检测服务</p>
          {!user ? (
            <div className="hero-actions">
              <Link to="/register" className="btn btn-primary">立即注册</Link>
              <Link to="/login" className="btn btn-secondary">登录</Link>
            </div>
          ) : (
            <div className="hero-actions">
              <Link to="/upload" className="btn btn-primary">开始检测</Link>
              <Link to="/dashboard" className="btn btn-secondary">我的控制台</Link>
            </div>
          )}
        </div>
      </div>
      
      <div className="features">
        <div className="container">
          <h2>功能特点</h2>
          <div className="features-grid">
            <div className="feature-card">
              <h3>高精度检测</h3>
              <p>采用先进的AI算法，准确识别AI生成内容</p>
            </div>
            <div className="feature-card">
              <h3>详细报告</h3>
              <p>生成专业的PDF检测报告，包含详细分析</p>
            </div>
            <div className="feature-card">
              <h3>安全可靠</h3>
              <p>文件24小时自动销毁，保护您的隐私</p>
            </div>
            <div className="feature-card">
              <h3>快速处理</h3>
              <p>支持并发处理，快速生成检测结果</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Home

