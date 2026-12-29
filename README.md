# WhatsApp Order Assistant for Nigerian SMEs

Problem: Nigerian small businesses run sales on WhatsApp manually — price questions, orders, addresses, payment screenshots, dispatch updates. The owner is the bottleneck.

Solution: a bot that replies with the price list, takes the order, confirms total, collects name/address, sends payment details, logs every order to a sheet, and gives the owner a daily summary.

## Demo brain
`bot.py` — working order flow (menu → order → address → payment → logged to orders.csv). Swap the menu and bank details per business.

## Free integration route (official)
1. Meta for Developers → create a business app → add WhatsApp. Meta gives a free test number (messages up to 5 verified recipients, no payment method needed).
2. Webhook: point Meta's webhook at a free host (Cloudflare Workers free tier, or ngrok for local demo). Incoming customer message → bot.py logic → reply via Cloud API.
3. Production: register the business's real number. First 1,000 service replies/month per number are free; customer messages are always free. Template messages (marketing/reminders) are billed per message, so design the flow to reply inside the 24-hour window instead of sending templates.
4. Orders log to Google Sheets (free) via the webhook; owner gets a nightly summary.

Avoid unofficial WhatsApp Web automation libraries for client work — ban risk on the business number.

## X demo post draft
nigerian businesses don't need another app. they need their whatsapp to stop eating their whole day

so i built an order assistant: customer messages, it sends prices, takes the order, confirms total, collects address, sends payment details, logs it

owner just gets a daily summary. demo 👇

## Monnify version (auto payment confirmation)
`monnify.py` — each order gets a Monnify invoice with a dedicated virtual account number. Customer transfers to that account, Monnify webhooks your server, bot confirms payment on WhatsApp automatically. No receipt screenshots.
Setup: free Monnify account → Developers → API Keys & Contract → set MONNIFY_API_KEY, MONNIFY_SECRET_KEY, MONNIFY_CONTRACT_CODE. Test in sandbox (sandbox.monnify.com), then switch MONNIFY_BASE to https://api.monnify.com.

## Full server
`app.py` — WhatsApp webhook + shoe-shop order flow (catalog, size, discount = free delivery, address) + Monnify invoice per order + payment webhook that auto-confirms on WhatsApp.
Run: `pip install -r requirements.txt`, copy `.env.example` to `.env` and fill keys, `python3 app.py`, expose with ngrok for testing or deploy on a Python host (e.g. Render). Point Meta webhooks to `/webhook/whatsapp` and `/webhook/instagram`, Monnify webhook to `/webhook/monnify`.

## Instagram + WhatsApp (same brain, two channels)
Yes — one Meta app powers both. WhatsApp Cloud API for WhatsApp, Instagram Messaging API for IG DMs (needs IG professional account linked to a Facebook Page, messaging permissions approved in the same Meta app). The order flow in app.py is channel-agnostic: the Instagram webhook route (/webhook/instagram) passes DM text into the same flow() and replies via the Instagram Send API. Same catalog, same Monnify invoice, same payment confirmation. Customer can start on Instagram ("saw your ad") and finish paying without leaving the chat; optionally hand off to WhatsApp with a wa.me link for delivery updates.
Rules to respect: reply inside the 24-hour messaging window, no promotional blasts, disclose automation if asked.
