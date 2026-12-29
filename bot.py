#!/usr/bin/env python3
"""WhatsApp Order Assistant for Nigerian SMEs — demo brain.
Plug this logic into Meta's WhatsApp Cloud API webhook (free test number to start).
Flow: greeting -> price list -> order -> name/address -> payment details -> logged.
"""
import csv, datetime, pathlib

MENU = {
    "jollof rice": 2500, "fried rice": 2500, "chicken": 2000,
    "small chops": 3000, "zobo": 1000, "chapman": 1500,
}
PAYMENT = "GTBank 0123456789 — Your Business Name"
LOG = pathlib.Path(__file__).with_name("orders.csv")

def handle(state, text):
    t = text.lower().strip()
    if state.get("step") == "address":
        state["address"] = text
        log_order(state)
        return state, (f"Order confirmed ✅\n{summary(state)}\n\n"
                       f"Pay to: {PAYMENT}\nSend your receipt here and we'll dispatch. Thank you!")
    if any(item in t for item in MENU):
        state["items"] = [i for i in MENU if i in t]
        state["step"] = "address"
        return state, f"{summary(state)}\n\nPlease send your name and delivery address."
    if t in ("hi", "hello", "hey") or "price" in t or "menu" in t:
        lines = "\n".join(f"• {k.title()} — ₦{v:,}" for k, v in MENU.items())
        return state, f"Welcome! Here's our price list:\n{lines}\n\nReply with what you'd like to order."
    return state, "Hi! Reply 'menu' to see prices, or tell me what you'd like to order."

def summary(state):
    items = state.get("items", [])
    total = sum(MENU[i] for i in items)
    return "\n".join([f"• {i.title()} — ₦{MENU[i]:,}" for i in items] + [f"Total: ₦{total:,}"])

def log_order(state):
    new = not LOG.exists()
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if new: w.writerow(["time", "items", "total", "address"])
        w.writerow([datetime.datetime.now().isoformat(timespec="minutes"),
                    "; ".join(state["items"]), sum(MENU[i] for i in state["items"]), state["address"]])

if __name__ == "__main__":
    state = {}
    for msg in ["hi", "I want jollof rice and chicken", "Nor, 12 Allen Avenue, Ikeja"]:
        state, reply = handle(state, msg)
        print(f"Customer: {msg}\nBot: {reply}\n")
