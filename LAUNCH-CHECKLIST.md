# 🚀 AGENTFORCE.WORKS — LAUNCH CHECKLIST
# Read this. Do each step in order. Don't skip anything.
# Estimated time: 45 minutes until you can accept money.

---

## STEP 1: CREATE STRIPE PAYMENT LINKS (10 min)

You need 3 payment links. Do this first:

1. Go to https://dashboard.stripe.com/payment-links
2. Click "Create payment link"
3. Create these 3 links:

| Product Name | Price | Billing |
|---|---|---|
| AgentForce Starter | $499.00 | Monthly, recurring |
| AgentForce Professional | $999.00 | Monthly, recurring |
| AgentForce Enterprise | $2,499.00 | Monthly, recurring |

4. For EACH link, click "Add product description":
   - Starter: "2 AI agents deployed to your Telegram. 14-day free trial. Cancel anytime."
   - Professional: "4 AI agents + Mission Control dashboard. 14-day free trial."
   - Enterprise: "6+ AI agents + dedicated onboarding. 14-day free trial."

5. After creating each link, COPY THE URL. You'll need them in Step 2.
   - The URLs look like: https://buy.stripe.com/abc123xyz

---

## STEP 2: UPDATE THE AUDIT TOOL WITH REAL LINKS (5 min)

Open `/opt/data/green-touch-pro/ai-audit.html` and replace these 3 placeholders:

```
Find:  STARTER_LINK     → Paste your Starter Stripe link
Find:  PRO_LINK          → Paste your Professional Stripe link  
Find:  ENTERPRISE_LINK   → Paste your Enterprise Stripe link
```

Each appears once in the file. Find and replace.

---

## STEP 3: DEPLOY TO HOSTINGER (15 min)

### Hostinger Docker Manager Method:

1. Login to hPanel → Docker Manager
2. Click "Compose" (or "+ New Project")
3. Select "Compose manually" (gives full control)
4. Paste this:

```yaml
version: '3'
services:
  agentforce:
    image: nginx:alpine
    container_name: agentforce-audit
    restart: always
    ports:
      - "8080:80"
    volumes:
      - ./ai-audit.html:/usr/share/nginx/html/index.html:ro
```

5. Click "Deploy"
6. Upload `ai-audit.html` to the project directory (File Manager or SFTP)

### ALTERNATIVE — Even Simpler (Hostinger Website Builder):

1. hPanel → Websites → agentforce.works
2. File Manager → public_html
3. Upload `ai-audit.html`
4. Rename it to `index.html`
5. Done. Visit https://agentforce.works

---

## STEP 4: TEST EVERYTHING (10 min)

1. Open https://agentforce.works (or your deployed URL)
2. Click "Start Free Audit"
3. Answer all 18 questions — click through quickly with any answers
4. On the results page, verify:
   - [ ] AI Readiness Score shows
   - [ ] Agent team recommendations show
   - [ ] Automation roadmap shows
   - [ ] 3 pricing cards appear at the bottom (Starter / Pro / Enterprise)
   - [ ] Clicking each "Get Started" button opens Stripe checkout

5. Test on your PHONE — this is where contractors will see it
6. Send the link to yourself on Telegram and open it

---

## STEP 5: POST IT EVERYWHERE (15 min)

Copy these exact messages:

### Telegram (construction groups, your contacts):
```
🚀 Free AI Audit for Construction Businesses

I built a tool that analyzes your business and tells you exactly which AI agents would save you the most time and money.

Takes 5 minutes. Results are instant. Completely free.

👉 https://agentforce.works
```

### LinkedIn:
```
I just launched a free AI Readiness Audit for construction businesses.

5 minutes → personalized AI agent recommendation → instant pricing.

If you run a construction company and want to know where AI can save you 10+ hours a week, this is for you.

agentforce.works
```

### Direct message to existing contacts:
```
Hey [name] — I built an AI audit tool for construction businesses. Takes 5 min, tells you exactly what you could automate. Want to try it? agentforce.works
```

---

## STEP 6: WHEN SOMEONE PAYS (Onboarding)

For the first 10 customers, you'll do this manually:

1. Stripe emails you → "New subscription: AgentForce Professional"
2. Email the customer: "Welcome to AgentForce! Reply with your Telegram username."
3. Create their Telegram group, add the bots
4. Configure their agents based on their audit results
5. Send them a 10-minute Loom video showing how to use everything

**This manual process is fine for the first 10 customers.** We automate it after.

---

## STEP 7: SECURITY CHECKLIST

- [ ] ai-audit.html has NO passwords, API keys, or secrets in it
- [ ] Stripe links go to YOUR Stripe account (verify by clicking)
- [ ] The page loads over HTTPS (Hostinger provides free SSL — enable it)
- [ ] Test the Stripe checkout flow end-to-end (use test mode first!)
- [ ] Make sure your Stripe account email notifications are ON

---

## YOUR FIRST 72-HOUR TARGET

| Metric | Target |
|---|---|
| Audit link posted in | 5+ places |
| Stripe payment links tested | ✅ |
| Audit completions | 50+ |
| Trial signups | 10 |
| Paid conversions | 3-5 |
| First MRR | $1,500-5,000 |

---

## IF SOMETHING BREAKS

**Audit doesn't load?** → Check Hostinger Docker logs. Make sure port 8080 is exposed.

**Stripe link doesn't work?** → Make sure you replaced the placeholder URLs. Check Stripe dashboard that payment links are "Active".

**Nobody clicks?** → Post it again. And again. Post it every day for a week. Sales is repetition.

**Got questions mid-launch?** → Reply here. I'm your co-pilot until the cash is in Stripe.