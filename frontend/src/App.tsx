import { useState } from 'react'
import OrderForm from './components/OrderForm'
import OrderResult from './components/OrderResult'
import './App.css'

export interface OrderResponse {
    order_id: string
    status: string
    message: string
    payment_id?: string
}

function App() {
    const [orderResult, setOrderResult] = useState<OrderResponse | null>(null)

    const handleOrderComplete = (result: OrderResponse) => {
        setOrderResult(result)
    }

    const handleNewOrder = () => {
        setOrderResult(null)
    }

    return (
        <div className="app">
            <header className="app-header">
                <h1>🛍️ Order & Payment System</h1>
                <p>gRPC-Based Microservices Demo</p>
            </header>

            <main className="app-main">
                {!orderResult ? (
                    <OrderForm onOrderComplete={handleOrderComplete} />
                ) : (
                    <OrderResult result={orderResult} onNewOrder={handleNewOrder} />
                )}
            </main>

            <footer className="app-footer">
                <p>Built with React + FastAPI + gRPC + PostgreSQL</p>
            </footer>
        </div>
    )
}

export default App
