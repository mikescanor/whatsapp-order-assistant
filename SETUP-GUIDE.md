# WhatsApp + Instagram Order Assistant — Free Setup Resource

Set up an assistant that sends prices, takes orders, handles discount requests, collects addresses, and confirms payment — without you living in chat.

## What you need before you start
- [ ] A registered business (for Meta business verification)
- [ ] Meta Business Portfolio + WhatsApp Business Account (WABA)
- [ ] A phone number for WhatsApp API (not active in the WhatsApp app, or migrated)
- [ ] Instagram professional account linked to the same business (for IG DMs)
- [ ] Your catalog: product names, prices, sizes/variants
- [ ] Delivery fee + discount rule (example: pay now = free delivery)
- [ ] Payment method: Monnify (auto-confirm) or bank transfer details
- [ ] A small server/host for the webhook (or a developer to host it)

## The flow your customers see
1. Customer: “Hi, I want to order”
2. Assistant sends catalog with prices
3. Customer picks item + size
4. Assistant confirms price + delivery + total
5. “Any discount?” → “Pay now and delivery is free”
6. Customer sends name + delivery address
7. Assistant sends payment details/invoice
8. Payment lands → “Payment confirmed ✅” automatically. No receipt screenshots.

## Catalog template (copy and fill)
| Product | Price | Variants |
|---|---|---|
| Air Force 1 | $70 | Sizes 40–45 |
| Jordan 1 | $80 | Sizes 40–45 |
| Samba | $60 | Sizes 40–45 |
| Running Shoes | $50 | Sizes 40–45 |

Delivery fee: $5 · Discount rule: pay now = free delivery

## Setup steps
### 1. Meta (production)
1. Create/verify your Meta Business Portfolio (business verification needs registered-business documents).
2. Create a Meta app → add WhatsApp product → create/link WABA + phone number.
3. Note your Phone Number ID and generate a permanent access token (system user).
4. Create message templates for first contact outside the 24-hour window (utility/marketing, approved by Meta).
5. Link Instagram professional account for DM automation.

### 2. Webhook (the brain)
1. Host the order-flow server (catalog → order → discount → address → payment).
2. Set WhatsApp webhook URL + verify token in Meta app; subscribe to `messages`.
3. Set Instagram webhook for DM events.
4. Test: message your business number from another phone, place a full test order.

### 3. Payments (Monnify)
1. Create Monnify account, get API key/secret + contract code.
2. Server creates an invoice per order (unique reference + total).
3. Set Monnify payment webhook → on successful payment, assistant messages customer “Payment confirmed ✅” and logs the order.
4. Test with a small real payment before going live.

### 4. Go live checklist
- [ ] Catalog prices correct, delivery fee correct
- [ ] Discount rule tested
- [ ] Address capture tested
- [ ] Payment confirmation arrives without receipt screenshot
- [ ] Owner gets order log/daily summary
- [ ] Templates approved for re-engaging customers after 24 hours

## Demo vs production (important)
- Twilio Sandbox / Meta test numbers = demo only. Shared numbers, join codes, restrictions.
- Real business = Meta WhatsApp Cloud API on YOUR verified business + YOUR number.
- Outbound messages outside 24 hours need approved templates. Inside 24 hours, free-form replies are fine.

## Common blockers
- “Business Account locked” (131031): business not verified yet. Complete Meta business verification.
- Template rejected/failed: wrong category or unapproved template. Use approved utility/marketing templates.
- No replies: webhook URL/verify token wrong, or not subscribed to `messages`.
- Payment not confirming: Monnify webhook URL/signature mismatch, or amount below order total.

## Copy-paste replies
Welcome: “Welcome! 👟 [catalog] Which one, and what size?”
Discount: “I can't drop the price, but pay now and delivery is free.”
Confirmed: “Order confirmed ✅ Total: [total]. Pay by transfer to: [details]. Once payment lands I'll confirm here automatically. No need to send a receipt.”
Paid: “Payment confirmed ✅ [amount] received. Your [item] will be dispatched today. Thank you!”
