# 🚀 AGENTFORCE.WORKS — DEPLOYMENT (THE ONLY STEPS YOU NEED)

---

## STEP 1: GET YOUR STRIPE SECRET KEY (2 min)

1. Go to https://dashboard.stripe.com/apikeys
2. Click "Reveal secret key" (starts with `sk_live_` or `sk_test_`)
3. Copy it. You'll paste it in Step 3.

---

## STEP 2: CREATE 6 STRIPE PRICES (10 min)

You need 6 prices total — a monthly AND a setup fee for each tier.

### In Stripe Dashboard → Products:

**Starter — Monthly:**
- Click "Add Product" → Name: "AgentForce Starter"
- Pricing: $499.00 USD — Recurring — Monthly
- Save. COPY the Price ID (starts with `price_`) — save as `STARTER_MONTHLY`

**Starter — Setup Fee:**
- Click "Add Product" → Name: "Setup & Onboarding Fee — Starter"
- Pricing: $1,500.00 USD — One-time
- Save. COPY the Price ID → save as `STARTER_SETUP`

**Professional — Monthly:**
- Name: "AgentForce Professional" → $999.00 USD — Recurring — Monthly
- COPY Price ID → `PRO_MONTHLY`

**Professional — Setup Fee:**
- Name: "Setup & Onboarding Fee — Professional" → $3,000.00 USD — One-time
- COPY Price ID → `PRO_SETUP`

**Enterprise — Monthly:**
- Name: "AgentForce Enterprise" → $2,499.00 USD — Recurring — Monthly
- COPY Price ID → `ENTERPRISE_MONTHLY`

**Enterprise — Setup Fee:**
- Name: "Setup & Onboarding Fee — Enterprise" → $1.00 USD — One-time
- COPY Price ID → `ENTERPRISE_SETUP`

---

## STEP 3: PASTE YOUR CREDENTIALS HERE

Reply to this message with:

```
STRIPE_SECRET_KEY=sk_live_xxxxxxxxxxxx
STARTER_MONTHLY=price_xxxxxxxxxxxx
STARTER_SETUP=price_xxxxxxxxxxxx
PRO_MONTHLY=price_xxxxxxxxxxxx
PRO_SETUP=price_xxxxxxxxxxxx
ENTERPRISE_MONTHLY=price_xxxxxxxxxxxx
ENTERPRISE_SETUP=price_xxxxxxxxxxxx
```

I will create your `.env` file with these values. DO NOT share these publicly.

---

## STEP 4: I DEPLOY TO HOSTINGER

Once I have your Stripe credentials, I build the Docker image and give you:
1. A single `docker-compose.yml` to paste into Hostinger Docker Manager
2. All files zipped and ready to upload

---

## WHAT HAPPENS WHEN A CUSTOMER CLICKS "GET STARTED"

1. They click "Get Started" on any tier
2. Our server creates a Stripe Checkout Session
3. Stripe shows them ONE payment page with:
   - Monthly subscription ($499, $999, or $2,499)
   - One-time setup fee ($1,500, $3,000, or custom)
   - Total first payment shown clearly
4. They enter card details → pay ONCE
5. Stripe automatically bills the subscription monthly
6. You get an email: "New AgentForce subscriber!"
7. You deploy their agents within 48 hours

**Zero manual invoicing. Zero follow-up. All automatic.**