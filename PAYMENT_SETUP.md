# Payments: current behavior and optional Razorpay

## Current implementation (mock / test mode)

The repository **does not** charge real money today.

- **`frontend/pricing.html`** — After the backend creates an order, the browser shows a **confirmation dialog** (simulated payment). No Stripe or Razorpay SDK runs in this flow.
- **`backend/app.py`** — `POST /api/create-order` inserts a **pending** row into the MongoDB **`orders`** collection, then returns `order_id` and amount. `POST /api/verify-payment` marks that order **completed** (`payment_kind: dummy_mock`, `mock_payment_id`) and upgrades the user’s plan in **`users`**.

Inspect payments in Atlas: database `interior_designer_db` (or your `MONGODB_DATABASE_NAME`) → collection **`orders`**.

This is intentional for local development and demos. User passwords and MongoDB credentials belong in **`backend/.env`** (see `backend/.env.example`).

---

## Optional: integrate Razorpay later

If you want real payments, you would need to:

1. Create a [Razorpay](https://dashboard.razorpay.com) account and obtain **Key ID** and **Key Secret**.
2. Add to `backend/.env` (do not commit secrets):

   ```
   RAZORPAY_KEY_ID=rzp_test_...
   RAZORPAY_KEY_SECRET=...
   ```

3. Change **`/api/create-order`** to call Razorpay’s Orders API and return the Razorpay `order_id`.
4. Change **`pricing.html`** to load the official Razorpay Checkout script and open checkout with that order.
5. Change **`/api/verify-payment`** to verify the payment signature on the server using the Key Secret, then update MongoDB.

Plan amounts (paise) are defined in `PLAN_PRICING` in `backend/app.py` (e.g. Pro ₹499 → `49900`).

---

## Troubleshooting (mock mode)

### "Backend error" on pricing page

- Run the Flask app from `backend/` with a valid `backend/.env`.
- Ensure `window.API_BASE` in `frontend/config.js` matches your API URL (default `http://127.0.0.1:5000`).

### Plan not updating

- Confirm the user email in `localStorage` matches a document in the `users` collection.
- Check backend logs for errors on `/api/verify-payment`.
