import { useState, FormEvent } from 'react'
import { createOrder, CreateOrderResponse } from '../api'
import './OrderForm.css'

interface OrderFormProps {
    onOrderComplete: (result: CreateOrderResponse) => void
}

function OrderForm({ onOrderComplete }: OrderFormProps) {
    const [formData, setFormData] = useState({
        name: '',
        amount: '',
        card_number: '',
        expiry: '',
        cvv: '',
    })
    const [loading, setLoading] = useState(false)
    const [error, setError] = useState<string | null>(null)

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault()
        setLoading(true)
        setError(null)

        try {
            const result = await createOrder({
                name: formData.name,
                amount: parseFloat(formData.amount),
                card_number: formData.card_number,
                expiry: formData.expiry,
                cvv: formData.cvv,
            })

            onOrderComplete(result)
        } catch (err) {
            setError(err instanceof Error ? err.message : 'Failed to create order')
        } finally {
            setLoading(false)
        }
    }

    const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
        setFormData({
            ...formData,
            [e.target.name]: e.target.value,
        })
    }

    return (
        <div className="order-form-container">
            <h2>Place Your Order</h2>
            <p className="form-subtitle">Fill in your details to complete the purchase</p>

            <form onSubmit={handleSubmit} className="order-form">
                <div className="form-section">
                    <h3>Customer Information</h3>
                    <div className="form-group">
                        <label htmlFor="name">Full Name</label>
                        <input
                            type="text"
                            id="name"
                            name="name"
                            value={formData.name}
                            onChange={handleChange}
                            placeholder="John Doe"
                            required
                        />
                    </div>

                    <div className="form-group">
                        <label htmlFor="amount">Order Amount ($)</label>
                        <input
                            type="number"
                            id="amount"
                            name="amount"
                            value={formData.amount}
                            onChange={handleChange}
                            placeholder="99.99"
                            step="0.01"
                            min="0.01"
                            required
                        />
                    </div>
                </div>

                <div className="form-section">
                    <h3>Payment Details</h3>
                    <div className="form-group">
                        <label htmlFor="card_number">Card Number</label>
                        <input
                            type="text"
                            id="card_number"
                            name="card_number"
                            value={formData.card_number}
                            onChange={handleChange}
                            placeholder="1234 5678 9012 3456"
                            minLength={13}
                            maxLength={19}
                            required
                        />
                    </div>

                    <div className="form-row">
                        <div className="form-group">
                            <label htmlFor="expiry">Expiry Date</label>
                            <input
                                type="text"
                                id="expiry"
                                name="expiry"
                                value={formData.expiry}
                                onChange={handleChange}
                                placeholder="MM/YY"
                                required
                            />
                        </div>

                        <div className="form-group">
                            <label htmlFor="cvv">CVV</label>
                            <input
                                type="text"
                                id="cvv"
                                name="cvv"
                                value={formData.cvv}
                                onChange={handleChange}
                                placeholder="123"
                                minLength={3}
                                maxLength={4}
                                required
                            />
                        </div>
                    </div>
                </div>

                {error && (
                    <div className="error-message">
                        <strong>Error:</strong> {error}
                    </div>
                )}

                <button type="submit" className="submit-button" disabled={loading}>
                    {loading ? 'Processing...' : 'Place Order'}
                </button>
            </form>
        </div>
    )
}

export default OrderForm
