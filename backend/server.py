"""
AgentForce.works — One-Click Checkout Server
Subscription + setup fee in ONE Stripe Checkout. Zero manual invoicing.
"""
import os, stripe
from flask import Flask, redirect, send_from_directory

app = Flask(__name__)
stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "")
DOMAIN = os.getenv("DOMAIN", "https://agentforce.works")

# Stripe Price IDs — set via environment variables
PRICES = {
    "starter": {
        "subscription": os.getenv("STRIPE_PRICE_STARTER_MONTHLY", ""),
        "setup": os.getenv("STRIPE_PRICE_STARTER_SETUP", ""),
    },
    "professional": {
        "subscription": os.getenv("STRIPE_PRICE_PRO_MONTHLY", ""),
        "setup": os.getenv("STRIPE_PRICE_PRO_SETUP", ""),
    },
    "enterprise": {
        "subscription": os.getenv("STRIPE_PRICE_ENTERPRISE_MONTHLY", ""),
        "setup": os.getenv("STRIPE_PRICE_ENTERPRISE_SETUP", ""),
    },
}

@app.route("/")
def index():
    return send_from_directory(".", "ai-audit.html")

@app.route("/checkout/<plan>")
def checkout(plan):
    if plan not in PRICES:
        return "Invalid plan", 400

    p = PRICES[plan]

    # Build line items: subscription + optional setup fee
    line_items = [{
        "price": p["subscription"],
        "quantity": 1,
    }]

    # Add setup fee as a one-time invoice item on first bill
    extra = {}
    if p["setup"]:
        extra["subscription_data"] = {
            "add_invoice_items": [{
                "price": p["setup"],
                "quantity": 1,
            }],
        }

    try:
        session = stripe.checkout.Session.create(
            mode="subscription",
            line_items=line_items,
            success_url=f"{DOMAIN}/success",
            cancel_url=DOMAIN,
            allow_promotion_codes=True,
            billing_address_collection="required",
            **extra,
        )
        return redirect(session.url, code=303)
    except Exception as e:
        return f"Checkout error: {e}", 500

@app.route("/success")
def success():
    return """<!DOCTYPE html><html><head><meta http-equiv="refresh" content="3;url=/">
<style>body{background:#0a0a0f;color:#e8e8ed;font-family:Inter,system-ui;display:flex;align-items:center;justify-content:center;height:100vh;text-align:center;margin:0}
h1{color:#22c55e;font-size:32px}p{color:#a0a0b0}</style></head>
<body><div><h1>✅ Payment Successful!</h1><p>Welcome to AgentForce.works!<br>We'll contact you within 24 hours to deploy your AI team.</p><p>Redirecting...</p></div></body></html>"""

@app.route("/donate/<int:amount>")
def donate(amount):
    """One-time donation via Stripe Checkout."""
    if amount < 1 or amount > 100000:
        return "Invalid donation amount", 400

    try:
        session = stripe.checkout.Session.create(
            mode="payment",
            line_items=[{
                "price_data": {
                    "currency": "usd",
                    "product_data": {
                        "name": "AgentForce Gives Back — Donation",
                        "description": "Supporting Wounded Warrior Project, Make-A-Wish, and Cancer Research Institute",
                    },
                    "unit_amount": amount * 100,  # dollars → cents
                },
                "quantity": 1,
            }],
            success_url=f"{DOMAIN}/donate/success",
            cancel_url=f"{DOMAIN}/#gives-back",
            metadata={
                "type": "donation",
                "charities": "wounded-warrior,mak e-a-wish,cancer-research",
            },
            billing_address_collection="required",
        )
        return redirect(session.url, code=303)
    except Exception as e:
        return f"Donation error: {e}", 500

@app.route("/donate/success")
def donate_success():
    return """<!DOCTYPE html><html><head><meta http-equiv="refresh" content="3;url=/#gives-back">
<style>body{background:#0a0a0f;color:#e8e8ed;font-family:Inter,system-ui;display:flex;align-items:center;justify-content:center;height:100vh;text-align:center;margin:0}
h1{color:#22c55e;font-size:32px}p{color:#a0a0b0}</style></head>
<body><div><h1>💚 Thank You!</h1><p>Your donation fuels Wounded Warriors, Make-A-Wish, and cancer research.<br>We Build Different — and you're part of it.</p><p>Redirecting...</p></div></body></html>"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8080)))