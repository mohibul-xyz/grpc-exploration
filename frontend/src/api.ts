const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export interface CreateOrderRequest {
    name: string
    amount: number
    card_number: string
    expiry: string
    cvv: string
}

export interface CreateOrderResponse {
    order_id: string
    status: string
    message: string
    payment_id?: string
}

export async function createOrder(orderData: CreateOrderRequest): Promise<CreateOrderResponse> {
    const response = await fetch(`${API_BASE_URL}/api/orders`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(orderData),
    })

    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'Unknown error' }))
        throw new Error(error.detail || 'Failed to create order')
    }

    return response.json()
}
