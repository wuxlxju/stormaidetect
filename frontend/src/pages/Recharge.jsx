import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'
import { useAuth } from '../contexts/AuthContext'
import './Recharge.css'

const Recharge = () => {
  const [amount, setAmount] = useState('')
  const [paymentMethod, setPaymentMethod] = useState('wechat')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const { user, fetchUser } = useAuth()
  const navigate = useNavigate()

  // 预设充值套餐
  const packages = [
    { amount: 10, points: 100, bonus: 0, label: '入门套餐' },
    { amount: 50, points: 500, bonus: 50, label: '标准套餐', popular: true },
    { amount: 100, points: 1000, bonus: 150, label: '超值套餐' },
    { amount: 200, points: 2000, bonus: 400, label: '豪华套餐' }
  ]

  const handlePackageSelect = (pkg) => {
    setAmount(pkg.amount)
  }

  const calculatePoints = (amt) => {
    const basePoints = amt * 10
    let bonus = 0
    if (amt >= 200) bonus = 400
    else if (amt >= 100) bonus = 150
    else if (amt >= 50) bonus = 50
    return basePoints + bonus
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')

    const amountNum = parseFloat(amount)
    if (!amountNum || amountNum < 1) {
      setError('充值金额至少为1元')
      return
    }

    if (amountNum > 10000) {
      setError('单次充值金额不能超过10000元')
      return
    }

    setLoading(true)

    try {
      const response = await axios.post('/api/payment/create-order', {
        amount: amountNum,
        payment_method: paymentMethod
      })

      // 跳转到支付页面
      navigate(`/payment/${response.data.payment.order_id}`, {
        state: { paymentData: response.data.payment }
      })
    } catch (err) {
      setError(err.response?.data?.error || '创建订单失败，请重试')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="recharge-page">
      <div className="container">
        <h2>充值点数</h2>
        
        <div className="current-points card">
          <div className="points-info">
            <span className="points-label">当前点数</span>
            <span className="points-value">{user?.points || 0}</span>
          </div>
          <p className="points-hint">每次检测消耗10点数</p>
        </div>

        {error && <div className="error">{error}</div>}

        <div className="packages-section">
          <h3>充值套餐</h3>
          <div className="packages-grid">
            {packages.map((pkg, index) => (
              <div
                key={index}
                className={`package-card ${pkg.popular ? 'popular' : ''}`}
                onClick={() => handlePackageSelect(pkg)}
              >
                {pkg.popular && <div className="popular-badge">推荐</div>}
                <h4>{pkg.label}</h4>
                <div className="package-amount">¥{pkg.amount}</div>
                <div className="package-points">
                  {pkg.points} 点数
                  {pkg.bonus > 0 && (
                    <span className="bonus">+{pkg.bonus} 赠送</span>
                  )}
                </div>
                <div className="package-total">
                  共 {pkg.points + pkg.bonus} 点
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="custom-recharge card">
          <h3>自定义充值</h3>
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label>充值金额（元）</label>
              <input
                type="number"
                className="input"
                value={amount}
                onChange={(e) => setAmount(e.target.value)}
                placeholder="请输入充值金额"
                min="1"
                max="10000"
                step="0.01"
                required
              />
              {amount && (
                <div className="points-preview">
                  将获得 <strong>{calculatePoints(parseFloat(amount))}</strong> 点数
                </div>
              )}
            </div>

            <div className="form-group">
              <label>支付方式</label>
              <div className="payment-methods">
                <label className={`payment-method ${paymentMethod === 'wechat' ? 'active' : ''}`}>
                  <input
                    type="radio"
                    name="payment"
                    value="wechat"
                    checked={paymentMethod === 'wechat'}
                    onChange={(e) => setPaymentMethod(e.target.value)}
                  />
                  <span className="payment-icon">💚</span>
                  <span>微信支付</span>
                </label>
                <label className={`payment-method ${paymentMethod === 'alipay' ? 'active' : ''}`}>
                  <input
                    type="radio"
                    name="payment"
                    value="alipay"
                    checked={paymentMethod === 'alipay'}
                    onChange={(e) => setPaymentMethod(e.target.value)}
                  />
                  <span className="payment-icon">💙</span>
                  <span>支付宝</span>
                </label>
              </div>
            </div>

            <button type="submit" className="btn btn-primary btn-large" disabled={loading}>
              {loading ? '创建订单中...' : '立即充值'}
            </button>
          </form>
        </div>

        <div className="recharge-info card">
          <h4>充值说明</h4>
          <ul>
            <li>充值比例：1元 = 10点数</li>
            <li>充值满50元赠送50点，满100元赠送150点，满200元赠送400点</li>
            <li>点数永久有效，不会过期</li>
            <li>每次AI检测消耗10点数</li>
            <li>充值成功后点数立即到账</li>
            <li>如有问题请联系客服</li>
          </ul>
        </div>
      </div>
    </div>
  )
}

export default Recharge

