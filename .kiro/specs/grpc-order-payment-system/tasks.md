# Implementation Plan: gRPC Order & Payment Microservices System

## Overview

This implementation plan breaks down the gRPC-based microservices system into discrete coding tasks. The system consists of three services (API Gateway, Order Service, Payment Service) and a React frontend. Tasks are organized to build incrementally, starting with Protocol Buffers definitions, then each service, and finally integration.

## Tasks

- [ ] 1. Set up project structure and Protocol Buffers definitions
  - Create directory structure for all services (api-gateway/, order-service/, payment-service/, frontend/)
  - Define shared Protocol Buffers schema in `protos/ecommerce.proto`
  - Generate Python gRPC code from proto files for all services
  - Set up Python virtual environments and install dependencies (grpcio, grpcio-tools, fastapi, uvicorn)
  - _Requirements: 5.1, 5.2, 8.2, 8.3, 8.4_

- [ ] 2. Implement Payment Service (gRPC Server)
  - [ ] 2.1 Create Payment Service gRPC server with ProcessPayment endpoint
    - Implement gRPC server setup and service registration
    - Create in-memory storage for payment transactions (dictionary)
    - Implement ProcessPayment RPC handler with random success/failure logic
    - Add 1-2 second processing delay simulation
    - Generate unique transaction IDs (UUID)
    - Store transaction records with status
    - _Requirements: 4.1, 4.3, 4.4, 4.5_
  
  - [ ]* 2.2 Write property test for payment transaction persistence
    - **Property 6: Payment Transaction Persistence**
    - **Validates: Requirements 4.1, 4.4, 4.5**
  
  - [ ]* 2.3 Write property test for payment randomness
    - **Property 7: Payment Randomness Property**
    - **Validates: Requirements 4.3**
  
  - [ ]* 2.4 Write unit tests for Payment Service
    - Test transaction record creation
    - Test response format includes transaction_id and status
    - _Requirements: 4.1, 4.5_

- [ ] 3. Implement Order Service (gRPC Server and Client)
  - [ ] 3.1 Create Order Service gRPC server with CreateOrder endpoint
    - Implement gRPC server setup and service registration
    - Create in-memory storage for orders (dictionary)
    - Implement order creation with CREATED state
    - Generate unique order IDs (UUID)
    - _Requirements: 3.1, 6.1_
  
  - [ ] 3.2 Implement Payment Service gRPC client in Order Service
    - Create gRPC channel to Payment Service (port 50052)
    - Implement ProcessPayment call with proper request formatting
    - _Requirements: 3.3, 5.1, 8.3_
  
  - [ ] 3.3 Implement order state machine and payment orchestration
    - Transition order from CREATED to PAYMENT_PROCESSING
    - Call Payment Service via gRPC
    - Update order state to CONFIRMED on payment success
    - Update order state to FAILED on payment failure
    - Store transaction_id in order record
    - Return final order state in response
    - _Requirements: 3.2, 3.3, 3.4, 3.5, 3.6_
  
  - [ ]* 3.4 Write property test for order state transitions
    - **Property 1: Order State Transitions Follow Valid Paths**
    - **Validates: Requirements 3.1, 3.2, 3.4, 3.5**
  
  - [ ]* 3.5 Write property test for payment result determining order state
    - **Property 2: Payment Result Determines Final Order State**
    - **Validates: Requirements 3.4, 3.5, 7.1**
  
  - [ ]* 3.6 Write property test for order service orchestration
    - **Property 8: Order Service Orchestration**
    - **Validates: Requirements 3.3**
  
  - [ ]* 3.7 Write property test for order service returns final state
    - **Property 13: Order Service Returns Final State to Caller**
    - **Validates: Requirements 3.6**
  
  - [ ]* 3.8 Write unit tests for Order Service
    - Test order creation with CREATED state
    - Test state transitions
    - Test error handling when Payment Service unavailable
    - _Requirements: 3.1, 3.2, 3.4, 3.5_

- [ ] 4. Checkpoint - Test Payment and Order Services integration
  - Start Payment Service on port 50052
  - Start Order Service on port 50051
  - Manually test CreateOrder call using grpcurl or Python client
  - Verify orders transition through states correctly
  - Verify both CONFIRMED and FAILED outcomes occur
  - Ensure all tests pass, ask the user if questions arise

- [ ] 5. Implement API Gateway (FastAPI with gRPC Client)
  - [ ] 5.1 Create FastAPI application with REST endpoint
    - Set up FastAPI app with CORS middleware
    - Define POST /api/orders endpoint
    - Create request/response models (Pydantic)
    - _Requirements: 2.1, 2.6_
  
  - [ ] 5.2 Implement request validation in API Gateway
    - Validate required fields (name, amount, card_number, expiry, cvv)
    - Validate data types
    - Return HTTP 400 for invalid requests
    - _Requirements: 2.1_
  
  - [ ] 5.3 Implement Order Service gRPC client in API Gateway
    - Create gRPC channel to Order Service (port 50051)
    - Implement HTTP to gRPC request conversion
    - Implement gRPC to HTTP response conversion
    - _Requirements: 2.2, 2.3, 2.4, 5.2_
  
  - [ ] 5.4 Implement error handling and HTTP status code mapping
    - Map gRPC errors to HTTP status codes (503 for unavailable, 500 for internal errors)
    - Handle connection errors and timeouts
    - Return appropriate error messages in JSON format
    - _Requirements: 2.5, 7.2, 7.3_
  
  - [ ]* 5.5 Write property test for HTTP to gRPC round-trip consistency
    - **Property 5: HTTP to gRPC Round-Trip Consistency**
    - **Validates: Requirements 2.2, 2.4**
  
  - [ ]* 5.6 Write property test for API Gateway validation
    - **Property 9: API Gateway Validation Rejects Invalid Requests**
    - **Validates: Requirements 2.1**
  
  - [ ]* 5.7 Write property test for API Gateway HTTP status codes
    - **Property 14: API Gateway Returns Appropriate HTTP Status Codes**
    - **Validates: Requirements 2.5**
  
  - [ ]* 5.8 Write unit tests for API Gateway
    - Test request validation with missing fields
    - Test successful request conversion
    - Test error response formatting
    - _Requirements: 2.1, 2.2, 2.4, 2.5_

- [ ] 6. Checkpoint - Test full backend integration
  - Start all three services (Payment Service, Order Service, API Gateway)
  - Test POST /api/orders endpoint using curl or Postman
  - Verify successful orders return HTTP 200 with order_id
  - Verify failed payments return HTTP 200 with failure status
  - Verify invalid requests return HTTP 400
  - Ensure all tests pass, ask the user if questions arise

- [ ] 7. Implement React Frontend
  - [ ] 7.1 Create React application with order form
    - Set up React project with create-react-app or Vite
    - Create order form component with input fields (name, amount, card_number, expiry, cvv)
    - Add form validation (basic client-side checks)
    - Style the form with CSS
    - _Requirements: 1.1_
  
  - [ ] 7.2 Implement form submission and API communication
    - Implement form submit handler
    - Send HTTP POST request to API Gateway (/api/orders)
    - Include all form data in request body
    - Handle loading state during submission
    - _Requirements: 1.2, 1.4_
  
  - [ ] 7.3 Implement response handling and message display
    - Display "order confirmed" message on success (state CONFIRMED)
    - Display "payment failed" message on failure (state FAILED or error)
    - Display order ID when available
    - Handle network errors gracefully
    - _Requirements: 1.3, 7.4_
  
  - [ ]* 7.4 Write property test for frontend HTTP request contains all form data
    - **Property 12: Frontend HTTP Request Contains All Form Data**
    - **Validates: Requirements 1.2**
  
  - [ ]* 7.5 Write property test for frontend displays correct message
    - **Property 11: Frontend Displays Correct Message Based on Response**
    - **Validates: Requirements 1.3, 7.4**
  
  - [ ]* 7.6 Write unit tests for Frontend
    - Test form renders with all required fields
    - Test form submission creates HTTP request
    - Test success message display
    - Test failure message display
    - _Requirements: 1.1, 1.2, 1.3_

- [ ] 8. Implement end-to-end property tests
  - [ ]* 8.1 Write property test for request data completeness through service chain
    - **Property 3: Request Data Completeness Through Service Chain**
    - **Validates: Requirements 8.1, 8.2, 8.3**
  
  - [ ]* 8.2 Write property test for response data completeness through service chain
    - **Property 4: Response Data Completeness Through Service Chain**
    - **Validates: Requirements 8.4, 8.5, 8.6**
  
  - [ ]* 8.3 Write property test for error propagation through service chain
    - **Property 10: Error Propagation Through Service Chain**
    - **Validates: Requirements 7.2, 7.3, 7.4, 7.5**

- [ ] 9. Create service startup scripts and documentation
  - Create startup script for Payment Service (payment-service/start.sh or start.py)
  - Create startup script for Order Service (order-service/start.sh or start.py)
  - Create startup script for API Gateway (api-gateway/start.sh or start.py)
  - Create README.md with setup instructions and service architecture diagram
  - Document API endpoints and gRPC service definitions
  - Add example curl commands for testing
  - _Requirements: All_

- [ ] 10. Final checkpoint - End-to-end system validation
  - Start all services in correct order (Payment → Order → API Gateway)
  - Start React frontend
  - Submit multiple orders through the UI
  - Verify both successful and failed payment scenarios
  - Verify all data flows correctly through the system
  - Verify error handling works correctly
  - Run all property tests and unit tests
  - Ensure all tests pass, ask the user if questions arise

## Notes

- Tasks marked with `*` are optional and can be skipped for faster MVP
- Each task references specific requirements for traceability
- Services should be started in order: Payment Service → Order Service → API Gateway → Frontend
- Property tests validate universal correctness properties across all inputs
- Unit tests validate specific examples and edge cases
- gRPC services run on ports: Payment (50052), Order (50051), API Gateway (8000)
- Frontend communicates only with API Gateway, never directly with gRPC services
