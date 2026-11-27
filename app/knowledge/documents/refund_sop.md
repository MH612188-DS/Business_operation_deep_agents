# SOP 106: Payment Gateway and Refund Execution

## 1. Supported Payment Gateways
All customer transactions are processed through Stripe or PayPal. Refunds must be routed through the `payment_gateway_api` action tool.

## 2. Execution Protocol
- Always specify an `idempotency_key` (e.g., `refund_{order_id}_{timestamp}`) to prevent double-charging or duplicate credits.
- Always include the internal `reason_code`: `DAMAGED_IN_TRANSIT`, `CUSTOMER_CANCELLATION`, or `LOST_PACKAGE`.
- When refund is successfully executed, generate an RMA (Return Merchandise Authorization) number and dispatch a confirmation notification to the customer's registered email address.
