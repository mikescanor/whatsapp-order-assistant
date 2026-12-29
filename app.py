#!/usr/bin/env python3
"""WhatsApp + Instagram Order Assistant — full server.
One order flow, two channels: WhatsApp Cloud API and Instagram DMs,
plus a Monnify invoice per order and a payment webhook that confirms
payment automatically. No receipt screenshots.
Run: pip install -r requirements.txt && python3 app.py
Keys go in a .env file next to this script (copy .env.example).
"""
import os, pathlib, uuid
from flask import Flask, request, jsonify
import requests
from monnify import create_invoice, verify_webhook, handle_webhook

# Load .env (KEY=value lines) without an extra dependency.
_env = pathlib.Path(__file__).with_name(".env")
if _env.exists():
    for line in _env.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())

app = Flask(__name__)
CATALOG = {"air force 1": 45000, "jordan 1": 65000, "samba": 38000, "running shoes": 30000}
DELIVERY = 2500
sessions, orders = {}, {}

def naira(amount):
    return f"₦{float(amount):,.0f}"

def send_whatsapp(to, text):
    requests.post(
        f"https://graph.facebook.com/v21.0/{os.environ['WHATSAPP_PHONE_ID']}/messages",
        headers={"Authorization": f"Bearer {os.environ['WHATSAPP_TOKEN']}"},
        json={"messaging_product": "whatsapp", "to": to,
              "type": "text", "text": {"body": text}}, timeout=30)

def send_instagram(to, text):
    requests.post(
        "https://graph.facebook.com/v21.0/me/messages",
        headers={"Authorization": f"Bearer {os.environ['INSTAGRAM_TOKEN']}"},
        json={"recipient": {"id": to}, "message": {"text": text}}, timeout=30)

SENDERS = {"whatsapp": send_whatsapp, "instagram": send_instagram}

def flow(channel, user_id, text):
    """Same brain for both channels. Sessions are keyed per channel+user."""
    s = sessions.setdefault((channel, user_id), {})
    t = text.lower().strip()
    # Discount / yes replies come before the address step, otherwise
    # "can I get a discount" gets stored as the delivery address.
    if "discount" in t and s.get("item"):
        s["free_delivery"] = True; s["step"] = "address"
        return (f"I can't drop the price, but pay now and delivery is free — "
                f"{naira(s['price'])} total instead of {naira(s['price'] + DELIVERY)}. "
                f"Send your name and delivery address to lock it in.")
    if s.get("step") == "address" and t in (
            "yes", "yes thank you", "yes please", "ok", "okay", "sure", "thank you"):
        return "Locked in ✅ Send your name and delivery address and I'll send payment details."
    if s.get("step") == "address":
        # Expect "Name, address" — fall back to treating it all as address.
        name, _, address = text.partition(",")
        s["name"] = name.strip() or "Customer"
        s["address"] = address.strip() or text
        total = s["price"] + (0 if s.get("free_delivery") else DELIVERY)
        item, size = s.get("item", ""), s.get("size", "")
        ref = "ORD-" + uuid.uuid4().hex[:8].upper()
        inv = create_invoice(ref, total, s["name"],
                             f"{user_id}@example.com", f"acct-{channel}-{user_id}")
        orders[ref] = {"channel": channel, "user_id": user_id, **s,
                       "total": total, "paid": False}
        s.clear()
        return (f"Order confirmed ✅ {item.title()}{' size ' + size if size else ''}\n"
                f"Total: {naira(total)}\n\nPay by transfer to:\n{inv.get('bankName','')} "
                f"{inv.get('accountNumber','')}\nAccount name: {inv.get('accountName','')}\n\n"
                f"Once payment lands I'll confirm here automatically. No need to send a receipt.")
    for item, price in CATALOG.items():
        if item in t:
            s.update(item=item, price=price, step="address")
            size = next((w for w in t.split() if w.isdigit()), "")
            s["size"] = size
            return (f"{item.title()}{' size ' + size if size else ''} — {naira(price)}. "
                    f"Delivery {naira(DELIVERY)}, total {naira(price + DELIVERY)}.\n"
                    f"Send your name and delivery address, or ask me for a discount 😉")
    lines = "\n".join(f"• {k.title()} — {naira(v)}" for k, v in CATALOG.items())
    return f"Welcome! 👟\n{lines}\n\nWhich one, and what size?"

def _verify():
    if request.args.get("hub.verify_token") == os.environ.get("WHATSAPP_VERIFY_TOKEN"):
        return request.args.get("hub.challenge", "")
    return "forbidden", 403

@app.get("/webhook/whatsapp")
def verify_whatsapp():
    return _verify()

@app.post("/webhook/whatsapp")
def whatsapp_in():
    data = request.get_json(silent=True) or {}
    try:
        msg = data["entry"][0]["changes"][0]["value"]["messages"][0]
        reply = flow("whatsapp", msg["from"], msg["text"]["body"])
        send_whatsapp(msg["from"], reply)
    except (KeyError, IndexError):
        pass
    return jsonify(ok=True)

@app.get("/webhook/instagram")
def verify_instagram():
    return _verify()

@app.post("/webhook/instagram")
def instagram_in():
    data = request.get_json(silent=True) or {}
    try:
        event = data["entry"][0]["messaging"][0]
        sender, text = event["sender"]["id"], event["message"]["text"]
        reply = flow("instagram", sender, text)
        send_instagram(sender, reply)
    except (KeyError, IndexError):
        pass
    return jsonify(ok=True)

@app.post("/webhook/monnify")
def monnify_in():
    if not verify_webhook(request.get_data(), request.headers.get("monnify-signature", "")):
        return "bad signature", 403
    result = handle_webhook(request.get_json(silent=True) or {})
    if result:
        ref, amount = result
        order = orders.get(ref)
        # Confirm once, and only when the amount actually covers the order.
        if order and not order["paid"] and float(amount or 0) >= order["total"]:
            order["paid"] = True
            SENDERS[order["channel"]](
                order["user_id"],
                f"Payment confirmed ✅ {naira(amount)} received. "
                f"Your {order['item'].title()} will be dispatched today. Thank you!")
    return jsonify(ok=True)

if __name__ == "__main__":
    app.run(port=int(os.environ.get("PORT", "5000")))
