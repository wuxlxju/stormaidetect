import React, { useState, useEffect } from 'react'
import { useParams, useLocation, useNavigate } from 'react-router-dom'
import axios from 'axios'
import { useAuth } from '../contexts/AuthContext'
import './Payment.css'

const Payment = () => {
  const { orderId } = useParams()
  const location = useLocation()
  const navigate = useNavigate()
  const { fetchUser } = useAuth()
  const [paymentData, setPaymentData] = useState(location.state?.paymentData || null)
  const [status, setStatus] = useState('pending')
  const [countdown, setCountdown] = useState(300) // 5分钟倒计时

  useEffect(() => {
    if (!paymentData) {
      navigate('/recharge')
      return
    }

    // 检查支付状态
    const interval = setInterval(checkPaymentStatus, 3000)
    
    // 倒计时
    const timer = setInterval(() => {
      setCountdown(prev => {
        if (prev <= 1) {
          clearInterval(timer)
          clearInterval(interval)
          setStatus('timeout')
          return 0
        }
        return prev - 1
      })
    }, 1000)

    return () => {
      clearInterval(interval)
      clearInterval(timer)
    }
  }, [orderId])

  const checkPaymentStatus = async () => {
    try {
      const response = await axios.get(`/api/payment/status/${orderId}`)
      if (response.data.status === 'completed') {
        setStatus('completed')
        await fetchUser() // 更新用户点数
        setTimeout(() => {
          navigate('/dashboard')
        }, 3000)
      } else if (response.data.status === 'failed') {
        setStatus('failed')
      }
    } catch (error) {
      console.error('检查支付状态失败:', error)
    }
  }

  const formatTime = (seconds) => {
    const mins = Math.floor(seconds / 60)
    const secs = seconds % 60
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  if (!paymentData) {
    return null
  }

  if (status === 'completed') {
    return (
      <div className="payment-page">
        <div className="container">
          <div className="payment-success card">
            <div className="success-icon">✓</div>
            <h2>支付成功！</h2>
            <p>点数已到账，正在跳转...</p>
          </div>
        </div>
      </div>
    )
  }

  if (status === 'failed') {
    return (
      <div className="payment-page">
        <div className="container">
          <div className="payment-failed card">
            <div className="failed-icon">✗</div>
            <h2>支付失败</h2>
            <p>请重新尝试或联系客服</p>
            <button onClick={() => navigate('/recharge')} className="btn btn-primary">
              返回充值
            </button>
          </div>
        </div>
      </div>
    )
  }

  if (status === 'timeout') {
    return (
      <div className="payment-page">
        <div className="container">
          <div className="payment-timeout card">
            <div className="timeout-icon">⏱</div>
            <h2>支付超时</h2>
            <p>订单已过期，请重新创建订单</p>
            <button onClick={() => navigate('/recharge')} className="btn btn-primary">
              返回充值
            </button>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="payment-page">
      <div className="container">
        <div className="payment-container card">
          <h2>扫码支付</h2>
          
          <div className="payment-info">
            <div className="info-row">
              <span>订单号：</span>
              <span>{paymentData.order_id}</span>
            </div>
            <div className="info-row">
              <span>支付金额：</span>
              <span className="amount">¥{paymentData.amount}</span>
            </div>
            <div className="info-row">
              <span>获得点数：</span>
              <span className="points">{paymentData.points} 点</span>
            </div>
          </div>

          <div className="payment-qrcode">
            {paymentData.payment_method === 'wechat' ? (
              <div className="qrcode-section">
                <h3>微信支付</h3>
                <div className="qrcode-placeholder">
                  <p>请使用微信扫描二维码支付</p>
                  <div className="qrcode-mock">
                    <p>📱</p>
                    <p style={{ fontSize: '12px', color: '#7f8c8d' }}>
                      模拟二维码<br/>
                      实际使用时会显示真实支付二维码
                    </p>
                  </div>
                </div>
              </div>
            ) : (
              <div className="qrcode-section">
                <h3>支付宝支付</h3>
                <div className="alipay-button">
                  <a 
                    href={paymentData.payment_url} 
                    target="_blank" 
                    rel="noopener noreferrer"
                    className="btn btn-primary btn-large"
                  >
                    跳转到支付宝支付
                  </a>
                  <p style={{ marginTop: '15px', color: '#7f8c8d', fontSize: '14px' }}>
                    点击按钮将跳转到支付宝支付页面
                  </p>
                </div>
              </div>
            )}
          </div>

          <div className="payment-countdown">
            <p>请在 <strong>{formatTime(countdown)}</strong> 内完成支付</p>
          </div>

          <div className="payment-status">
            <div className="spinner"></div>
            <p>等待支付中...</p>
          </div>

          <div className="payment-actions">
            <button onClick={() => navigate('/recharge')} className="btn btn-secondary">
              取消支付
            </button>
          </div>
        </div>

        <div className="payment-note card">
          <h4>支付说明</h4>
          <ul>
            <li>请在5分钟内完成支付，超时订单将自动取消</li>
            <li>支付成功后点数将立即到账</li>
            <li>如遇到问题请联系客服</li>
            <li>请勿重复支付</li>
          </ul>
        </div>
      </div>
    </div>
  )
}

export default Payment

