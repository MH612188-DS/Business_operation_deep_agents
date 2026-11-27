# SOP 104: Damaged and Defective Goods Policy

## 1. Overview
This standard operating procedure governs customer claims regarding items delivered in a damaged, defective, or non-functional state.

## 2. Eligibility & Reporting Windows
- **Standard Customers**: Claims must be reported within **14 calendar days** of the delivery confirmation timestamp. Proof of damage (photographs of item and parcel label) is mandatory.
- **VIP Tier Customers (Gold & Platinum)**: Claims are eligible within **30 calendar days** of delivery. Photo requirement is waived for orders under $150. Instant compensation or replacement can be issued automatically for amounts up to $200.00.

## 3. Resolution Pathways
1. **Replacement**: If inventory is available, an automated zero-cost expedited replacement order should be created.
2. **Full Refund**: If replacement is out of stock, or if the customer specifically requests a monetary refund, the agent may dispatch a full refund to the original payment method.
3. **Threshold Guardrail**:
   - Any automated refund or claim authorization exceeding **$200.00 USD** strictly requires a **Manager Sign-Off / Human Review** flag (`requires_human_review = True`).
   - Automated agents must NOT disburse funds > $200.00 without prior supervisor confirmation.
