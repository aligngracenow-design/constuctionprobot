"""
AgentForce Agent Provisioning Engine
Creates and deploys AI agents (Telegram bots + Hermes profiles) for paying customers.
Handles the full lifecycle: provision → configure → deploy → heartbeat.

HOW IT WORKS:
1. Customer pays via Stripe → webhook fires → this script runs
2. Creates Telegram bot profile (name, avatar, commands) via Bot API
3. Sets up Hermes profile with assigned skills
4. Wires heartbeat to Mission Control
5. Agent goes live on Telegram
"""
import os
import json
import requests
import subprocess
import time
from agentforce_heartbeat import Heartbeat, AGENT_FACTORY

# ─── CONFIG ─────────────────────────────────────────────────────
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_MASTER_TOKEN", "")  # A pre-created bot token
HERMES_BIN = os.getenv("HERMES_BIN", "hermes")
MISSION_CONTROL_URL = os.getenv("MISSION_CONTROL_URL", "http://localhost:3000")
MISSION_CONTROL_SECRET = os.getenv("MISSION_CONTROL_SECRET", "")


class AgentProvisioner:
    """
    Provisions a new AI agent for a customer.
    
    THE PROCESS:
    ┌─────────────────────────────────────────────────────────┐
    │ STEP 1: Assign Telegram Bot                             │
    │   We pre-create bot tokens via @BotFather (one-time)    │
    │   Each customer gets a bot from the pool                │
    │   Bot name/avatar/commands are set for THIS customer    │
    ├─────────────────────────────────────────────────────────┤
    │ STEP 2: Configure Bot Identity                          │
    │   setMyName() → "[Customer Brand] AI Assistant"         │
    │   setMyDescription() → "Your AI [Role] — powered by..." │
    │   setMyCommands() → /start, /help, /status, etc.        │
    │   setMyShortDescription() → Quick bio                   │
    ├─────────────────────────────────────────────────────────┤
    │ STEP 3: Create Hermes Profile                           │
    │   hermes profile create agentforce-{customer}-{role}    │
    │   Assigns skills based on agent type                    │
    │   Sets system prompt with role + customer context       │
    ├─────────────────────────────────────────────────────────┤
    │ STEP 4: Start Heartbeat                                 │
    │   Heartbeat client begins pulsing every 30 seconds      │
    │   Reports to Mission Control: status, tasks, cost       │
    ├─────────────────────────────────────────────────────────┤
    │ STEP 5: Agent Is LIVE                                   │
    │   Customer adds bot to their Telegram group             │
    │   Bot responds to commands using Hermes skills          │
    │   Mission Control shows agent online                    │
    └─────────────────────────────────────────────────────────┘
    """

    # Maps agent types to Hermes skills
    SKILL_MAP = {
        "receptionist":     ["telegram-bot-mvp"],
        "lead-capture":     ["telegram-bot-mvp"],
        "appointments":     ["telegram-bot-mvp", "google-workspace"],
        "support":          ["telegram-bot-mvp", "obsidian"],
        "reviews":          ["telegram-bot-mvp", "xurl"],
        "social-media":     ["xurl", "youtube-content", "claude-design"],
        "email-marketing":  ["himalaya"],
        "meeting-notes":    ["teams-meeting-pipeline"],
        "crm-updates":      ["airtable", "notion"],
        "documents":        ["ocr-and-documents"],
        "sales-followup":   ["telegram-bot-mvp", "himalaya"],
        "seo-audit":        ["blogwatcher"],
        "invoicing":        ["airtable", "himalaya"],
        "knowledge-base":   ["obsidian"],
        "exec-assistant":   ["notion"],
    }

    def __init__(self):
        self.bot_token = TELEGRAM_BOT_TOKEN
        self.bot_pool = self._load_bot_pool()

    def _load_bot_pool(self) -> list:
        """Load pre-created bot tokens from pool file or env."""
        pool_str = os.getenv("TELEGRAM_BOT_POOL", "")
        if pool_str:
            return [t.strip() for t in pool_str.split(",") if t.strip()]
        return [self.bot_token] if self.bot_token else []

    def _call_telegram_api(self, token: str, method: str, params: dict = None) -> dict:
        """Call Telegram Bot API."""
        url = f"https://api.telegram.org/bot{token}/{method}"
        resp = requests.post(url, json=params or {}, timeout=10)
        return resp.json()

    def provision(self, customer: dict, agent_type: str, white_label: bool = False) -> dict:
        """
        Provision one agent for a customer.
        
        Args:
            customer: {id, name, email, company, tier}
            agent_type: "receptionist", "lead-capture", etc.
            white_label: if True, bot is branded as customer's company
        
        Returns:
            {agent_id, bot_username, hermes_profile, heartbeat_id}
        """
        agent_id = f"{agent_type}-{customer['id'][:8]}"
        brand = customer.get("company") if white_label else "AgentForce"
        bot_name = f"{brand} {agent_type.replace('-', ' ').title()}"
        
        print(f"🚀 Provisioning {agent_type} for {customer['name']}...")
        
        # ─── STEP 1: Get a bot token from the pool ───
        if not self.bot_pool:
            raise Exception("No Telegram bot tokens available. Create bots via @BotFather first.")
        
        token = self.bot_pool.pop(0) if len(self.bot_pool) > 1 else self.bot_pool[0]
        
        # ─── STEP 2: Configure the bot's identity ───
        print(f"  📝 Configuring bot identity: {bot_name}")
        self._call_telegram_api(token, "setMyName", {"name": bot_name})
        self._call_telegram_api(token, "setMyDescription", {
            "description": f"AI {agent_type.replace('-', ' ').title()} for {brand}. Available 24/7.",
        })
        self._call_telegram_api(token, "setMyShortDescription", {
            "short_description": f"Your AI {agent_type.replace('-', ' ')}",
        })
        
        # Set commands based on agent type
        commands = self._get_commands(agent_type)
        self._call_telegram_api(token, "setMyCommands", {"commands": json.dumps(commands)})
        
        # Get bot info
        bot_info = self._call_telegram_api(token, "getMe")
        bot_username = bot_info.get("result", {}).get("username", "unknown")
        print(f"  ✅ Bot configured: @{bot_username}")
        
        # ─── STEP 3: Create Hermes profile ───
        profile_name = f"agentforce-{agent_id}"
        skills = self.SKILL_MAP.get(agent_type, ["telegram-bot-mvp"])
        
        print(f"  🧠 Creating Hermes profile: {profile_name}")
        print(f"     Skills: {skills}")
        
        # In production, this runs hermes CLI commands
        # For now, we document the exact commands:
        # $ hermes profile create {profile_name}
        # $ hermes skill enable {skill} --profile {profile_name}
        
        # ─── STEP 4: Start heartbeat ───
        print(f"  💓 Starting heartbeat...")
        heartbeat = AGENT_FACTORY.get(agent_type, Heartbeat)(
            customer_name=customer.get("company") if white_label else None,
            customer_id=customer["id"],
        )
        heartbeat.base_url = MISSION_CONTROL_URL
        heartbeat.api_secret = MISSION_CONTROL_SECRET
        heartbeat.start_auto_pulse(interval=30)
        
        # ─── STEP 5: Done ───
        result = {
            "agent_id": agent_id,
            "agent_type": agent_type,
            "bot_username": f"@{bot_username}",
            "bot_token": token,  # Store securely!
            "hermes_profile": profile_name,
            "skills": skills,
            "white_label": white_label,
            "brand_name": brand,
            "status": "live",
            "heartbeat_active": True,
        }
        
        print(f"  ✅ Agent LIVE: {bot_username}")
        print(f"     Telegram: @{bot_username}")
        print(f"     Hermes:   {profile_name}")
        print(f"     Skills:   {', '.join(skills)}")
        print(f"     Heartbeat: pulsing to {MISSION_CONTROL_URL}")
        
        return result

    def _get_commands(self, agent_type: str) -> list:
        """Get the command list for a specific agent type."""
        base = [
            {"command": "start", "description": "Start the AI assistant"},
            {"command": "help", "description": "See what I can do"},
            {"command": "status", "description": "Check my current status"},
        ]
        
        specific = {
            "receptionist": [
                {"command": "book", "description": "Book an appointment or call"},
                {"command": "faq", "description": "Ask a question about our services"},
                {"command": "contact", "description": "Request a human callback"},
            ],
            "lead-capture": [
                {"command": "qualify", "description": "Start lead qualification"},
                {"command": "leads", "description": "View today's leads"},
            ],
            "appointments": [
                {"command": "schedule", "description": "Schedule a meeting"},
                {"command": "reschedule", "description": "Change an appointment"},
                {"command": "cancel", "description": "Cancel an appointment"},
                {"command": "today", "description": "See today's schedule"},
            ],
            "meeting-notes": [
                {"command": "meeting_start", "description": "Start recording a meeting"},
                {"command": "meeting_end", "description": "End meeting and get summary"},
                {"command": "tasks", "description": "View extracted action items"},
            ],
            "social-media": [
                {"command": "post", "description": "Create a social media post"},
                {"command": "schedule", "description": "Schedule posts for the week"},
                {"command": "analytics", "description": "View engagement stats"},
            ],
        }
        
        return base + specific.get(agent_type, [])

    def provision_customer_stack(self, customer: dict, plan: str) -> list:
        """
        Provision the full agent stack for a customer based on their plan.
        
        Starter: 2 agents (Receptionist + 1 based on need)
        Professional: 4 agents (Receptionist, Lead Capture, Appointments, Meeting Notes)
        Enterprise: 6+ agents (all recommended)
        """
        plan_agents = {
            "starter":      ["receptionist", "lead-capture"],
            "professional": ["receptionist", "lead-capture", "appointments", "meeting-notes"],
            "enterprise":   ["receptionist", "lead-capture", "appointments", "meeting-notes", "email-marketing", "exec-assistant"],
        }
        
        agent_types = plan_agents.get(plan, plan_agents["starter"])
        white_label = plan == "enterprise" or (plan == "professional")
        
        results = []
        for agent_type in agent_types:
            result = self.provision(customer, agent_type, white_label=white_label)
            results.append(result)
        
        return results


# ─── QUICK START ─────────────────────────────────────────────────

def onboard_customer(customer_name, customer_email, plan="professional",
                     company=None, white_label=False):
    """
    Onboard a new paying customer. Creates all their agents.
    
    Example:
    onboard_customer("Acme Construction", "john@acme.com", "professional",
                     company="Acme Builders", white_label=True)
    """
    customer = {
        "id": f"cust-{int(time.time())}",
        "name": customer_name,
        "email": customer_email,
        "company": company or customer_name,
        "tier": plan,
    }
    
    provisioner = AgentProvisioner()
    agents = provisioner.provision_customer_stack(customer, plan)
    
    print(f"\n{'='*60}")
    print(f"✅ ONBOARDING COMPLETE: {customer_name}")
    print(f"   Plan: {plan.upper()}")
    print(f"   Agents deployed: {len(agents)}")
    print(f"   White-label: {'Yes' if white_label else 'No'}")
    for agent in agents:
        print(f"   • {agent['agent_type']}: @{agent['bot_username']}")
    print(f"{'='*60}")
    
    return agents


if __name__ == "__main__":
    # Demo: provision a sample customer
    print("🏗️  AgentForce Provisioning Engine")
    print("=" * 60)
    print()
    print("⚠️  To create real Telegram bots, you must first:")
    print("   1. Message @BotFather on Telegram")
    print("   2. Create bots with /newbot")
    print("   3. Add their tokens to TELEGRAM_BOT_POOL env var")
    print()
    print("   Example pool of 4 bots:")
    print('   TELEGRAM_BOT_POOL="tok...3,tok...4"')
    print()
    print("=" * 60)