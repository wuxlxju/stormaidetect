import React from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import './Navbar.css'

const Navbar = () => {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/')
  }

  return (
    <nav className="navbar">
      <div className="container">
        <div className="navbar-content">
          <Link to="/" className="navbar-brand">
            AI检测平台
          </Link>
          <div className="navbar-links">
            {user ? (
              <>
                <Link to="/dashboard">控制台</Link>
                <Link to="/upload">上传文件</Link>
                <Link to="/recharge" className="navbar-recharge">充值</Link>
                <span className="navbar-points">点数: {user.points}</span>
                {user.is_admin && (
                  <Link to="/admin">管理后台</Link>
                )}
                <button onClick={handleLogout} className="btn btn-secondary">
                  退出
                </button>
              </>
            ) : (
              <>
                <Link to="/login">登录</Link>
                <Link to="/register">注册</Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  )
}

export default Navbar
