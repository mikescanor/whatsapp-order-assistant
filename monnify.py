#!/usr/bin/env python3
"""Monnify payment verification for the WhatsApp Order Assistant.
Each order gets a Monnify invoice with a dedicated virtual account.
Customer transfers to that account; Monnify fires a webhook; bot confirms.
No receipt screenshots, no fake alerts.

Env vars: MONNIFY_API_KEY, MONNIFY_SECRET_KEY, MONNIFY_CONTRACT_CODE
Sandbox base: https://sandbox.monnify.com  Live: https://api.monnify.com
"""
import base64, hashlib, hmac, json, os, urllib.request

BASE = os.environ.get("MONNIFY_BASE", "https://sandbox.monnify.com")

def _token():
    creds = base64.b64encode(
        f"{os.environ['MONNIFY_API_KEY']}:{os.environ['MONNIFY_SECRET_KEY']}".encode()).decode()
    req = urllib.request.Request(f"{BASE}/api/v1/auth/login", method="POST",
        headers={"Authorization": f"Basic {creds}", "Content-Type": "application/json"}, data=b"{}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)["responseBody"]["accessToken"]

def create_invoice(order_ref, amount, customer_name, customer_email, account_ref):
    """Returns virtual account details to send the customer on WhatsApp."""
    body = json.dumps({
        "amount": amount, "invoiceReference": order_ref,
        "description": f"Order {order_ref}", "currencyCode": "NGN",
        "contractCode": os.environ["MONNIFY_CONTRACT_CODE"],
        "customerEmail": customer_email, "customerName": customer_name,
        "accountReference": account_ref,
    }).encode()
    req = urllib.request.Request(f"{BASE}/api/v1/invoice/create", data=body,
        headers={"Authorization": f"Bearer {_token()}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        return json.load(r)["responseBody"]  # includes accountNumber, bankName

def verify_webhook(raw_body: bytes, signature: str) -> bool:
    expected = hmac.new(os.environ["MONNIFY_SECRET_KEY"].encode(),
                        raw_body, hashlib.sha512).hexdigest()
    return hmac.compare_digest(expected, signature or "")

def handle_webhook(payload: dict):
    """Call from your webhook route. Returns (order_ref, amount) on success."""
    if payload.get("eventType") == "SUCCESSFUL_TRANSACTION":
        d = payload["eventData"]
        return d.get("paymentReference"), d.get("amountPaid")
    return None
