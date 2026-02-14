import { OrderResponse } from '../App'
import './OrderResult.css'

interface OrderResultProps {
  result: OrderResponse
  onNewOrder: () => void
}

function OrderResult({ result, onNewOrder }: OrderResultProps) {
  const isSuccess = result.status === 'CONFIRMED'

  return (
    <div className="order-result-container">
      <div className={`result-icon ${isSuccess ? 'success' : 'failure'}`}>
        {isSuccess ? '✓' : '✗'}
      </div>

      <h2 className={`result-title ${isSuccess ? 'success' : 'failure'}`}>
        {isSuccess ? 'Order Confirmed!' : 'Order Failed'}
      </h2>

      <p className="result-message">{result.message}</p>

      <div className="result-details">
        <div className="detail-row">
          <span className="detail-label">Order ID:</span>
          <span className="detail-value">{result.order_id}</span>
        </div>

        <div className="detail-row">
          <span className="detail-label">Status:</span>
          <span className={`detail-value status-${result.status.toLowerCase()}`}>
            {result.status}
          </span>
        </div>

        {result.payment_id && (
          <div className="detail-row">
            <span className="detail-label">Payment ID:</span>
            <span className="detail-value">{result.payment_id}</span>
          </div>
        )}
      </div>

      {isSuccess ? (
        <div className="success-info">
          <p>🎉 Your order has been successfully processed!</p>
          <p>You will receive a confirmation email shortly.</p>
        </div>
      ) : (
        <div className="failure-info">
          <p>😔 We couldn't process your payment.</p>
          <p>Please check your payment details and try again.</p>
        </div>
      )}

      <button onClick={onNewOrder} className="new-order-button">
        Place Another Order
      </button>
    </div>
  )
}

export default OrderResult
