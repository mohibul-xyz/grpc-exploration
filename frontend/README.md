# Order Frontend

React + TypeScript + Vite frontend for the Order & Payment System.

## Features

- Modern, responsive UI
- Order form with customer and payment details
- Real-time order result display
- Success/failure handling
- Clean, gradient design

## Components

### App.tsx
Main application component that manages order flow state.

### OrderForm.tsx
Form component for collecting:
- Customer name
- Order amount
- Card number
- Expiry date
- CVV

### OrderResult.tsx
Result display component showing:
- Order confirmation or failure
- Order ID and status
- Payment ID
- User-friendly messages

### api.ts
API client for communicating with the API Gateway.

## Running Locally

1. Install dependencies:
   ```bash
   npm install
   ```

2. Set environment variable (optional):
   ```bash
   export VITE_API_URL="http://localhost:8000"
   ```

3. Start dev server:
   ```bash
   npm run dev
   ```

4. Open browser:
   ```
   http://localhost:5173
   ```

## Building for Production

```bash
npm run build
```

The built files will be in the `dist/` directory.

## Environment Variables

- `VITE_API_URL`: API Gateway URL (default: http://localhost:8000)

## Testing the Flow

1. Fill in the order form with any values
2. Click "Place Order"
3. Observe the processing state
4. See the result (50% chance of success)
5. Click "Place Another Order" to try again

## Technology Stack

- React 18
- TypeScript
- Vite
- CSS Modules
- Fetch API
