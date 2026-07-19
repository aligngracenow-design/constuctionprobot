"""
AgentForce Mission Control — Heartbeat Client
Run this from any Hermes agent to report status to Mission Control.
Usage:
    from agentforce_heartbeat import Heartbeat
    hb = Heartbeat(agent_id="receptionist-1", name="AI Receptionist", emoji="📞")
    hb.pulse(status="working", current_task="Booking appointments for Acme Corp")
"""
import os, json, time, requests, threading
from datetime import datetime


class Heartbeat:
    def __init__(self, agent_id: str, name: str, emoji: str = "🤖",
                 role: str = "Agent", customer_id: str = None,
                 tier: str = "starter", white_label: bool = False,
                 brand_name: str = None):
        self.agent_id = agent_id
        self.name = name
        self.emoji = emoji
        self.role = role
        self.customer_id = customer_id
        self.tier = tier
        self.white_label = white_label
        self.brand_name = brand_name
        self.tasks_completed = 0
        self.total_cost = 0.0
        self.base_url = os.getenv("MISSION_CONTROL_URL", "http://localhost:3000")
        self.api_secret = os.getenv("MISSION_CONTROL_SECRET", "")
        self._running = False
        self._thread = None

    def pulse(self, status: str = "online", current_task: str = None):
        """Send one heartbeat to Mission Control."""
        try:
            payload = {
                "id": self.agent_id,
                "name": self.name,
                "emoji": self.emoji,
                "role": self.role,
                "status": status,
                "currentTask": current_task or "",
                "tasksCompleted": self.tasks_completed,
                "totalCost": round(self.total_cost, 4),
                "customerId": self.customer_id,
                "tier": self.tier,
                "whiteLabel": self.white_label,
                "brandName": self.brand_name,
                "lastActive": datetime.utcnow().isoformat(),
            }
            resp = requests.post(
                f"{self.base_url}/api/agents/state",
                headers={"Authorization": f"Bearer {self.api_secret}"},
                json=payload,
                timeout=10,
            )
            return resp.status_code == 200
        except Exception:
            return False  # Silently fail — don't crash the agent

    def task_completed(self, cost: float = 0.0):
        """Call after completing a task. Increments counter + cost."""
        self.tasks_completed += 1
        self.total_cost += cost

    def start_auto_pulse(self, interval: int = 30):
        """Start sending heartbeats automatically every N seconds."""
        self._running = True

        def _loop():
            while self._running:
                self.pulse()
                time.sleep(interval)

        self._thread = threading.Thread(target=_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop auto-pulse and send final offline heartbeat."""
        self._running = False
        self.pulse(status="offline")


# ─── Quick Setup for Common Agent Types ───

def create_receptionist(customer_name: str = None, customer_id: str = None):
    return Heartbeat(
        agent_id=f"receptionist-{customer_id or 'default'}",
        name=f"{customer_name + ' ' if customer_name else ''}AI Receptionist",
        emoji="📞", role="Receptionist",
        customer_id=customer_id,
        white_label=bool(customer_name),
        brand_name=customer_name,
    )


def create_lead_capture(customer_name: str = None, customer_id: str = None):
    return Heartbeat(
        agent_id=f"lead-capture-{customer_id or 'default'}",
        name=f"{customer_name + ' ' if customer_name else ''}Lead Capture",
        emoji="🎯", role="Lead Capture",
        customer_id=customer_id,
        white_label=bool(customer_name),
        brand_name=customer_name,
    )


def create_appointment_agent(customer_name: str = None, customer_id: str = None):
    return Heartbeat(
        agent_id=f"appointments-{customer_id or 'default'}",
        name=f"{customer_name + ' ' if customer_name else ''}Appointment Agent",
        emoji="📅", role="Appointments",
        customer_id=customer_id,
        white_label=bool(customer_name),
        brand_name=customer_name,
    )


# Map of all 15 agent types to factory functions
AGENT_FACTORY = {
    "receptionist": create_receptionist,
    "lead-capture": create_lead_capture,
    "appointments": create_appointment_agent,
    "support": lambda cn, ci: Heartbeat(f"support-{ci or 'default'}", f"{cn + ' ' if cn else ''}Support Agent", "💬", "Support", ci, white_label=bool(cn), brand_name=cn),
    "reviews": lambda cn, ci: Heartbeat(f"reviews-{ci or 'default'}", f"{cn + ' ' if cn else ''}Review Agent", "⭐", "Reviews", ci, white_label=bool(cn), brand_name=cn),
    "social-media": lambda cn, ci: Heartbeat(f"social-{ci or 'default'}", f"{cn + ' ' if cn else ''}Social Media", "📱", "Social", ci, white_label=bool(cn), brand_name=cn),
    "email-marketing": lambda cn, ci: Heartbeat(f"email-{ci or 'default'}", f"{cn + ' ' if cn else ''}Email Marketing", "📧", "Email", ci, white_label=bool(cn), brand_name=cn),
    "meeting-notes": lambda cn, ci: Heartbeat(f"meetings-{ci or 'default'}", f"{cn + ' ' if cn else ''}Meeting Notes", "🎙️", "Meetings", ci, white_label=bool(cn), brand_name=cn),
    "crm-updates": lambda cn, ci: Heartbeat(f"crm-{ci or 'default'}", f"{cn + ' ' if cn else ''}CRM Agent", "📊", "CRM", ci, white_label=bool(cn), brand_name=cn),
    "documents": lambda cn, ci: Heartbeat(f"docs-{ci or 'default'}", f"{cn + ' ' if cn else ''}Document Agent", "📄", "Documents", ci, white_label=bool(cn), brand_name=cn),
    "sales-followup": lambda cn, ci: Heartbeat(f"sales-{ci or 'default'}", f"{cn + ' ' if cn else ''}Sales Follow-Up", "💰", "Sales", ci, white_label=bool(cn), brand_name=cn),
    "seo-audit": lambda cn, ci: Heartbeat(f"seo-{ci or 'default'}", f"{cn + ' ' if cn else ''}SEO Agent", "🔍", "SEO", ci, white_label=bool(cn), brand_name=cn),
    "invoicing": lambda cn, ci: Heartbeat(f"invoices-{ci or 'default'}", f"{cn + ' ' if cn else ''}Invoice Agent", "🧾", "Invoicing", ci, white_label=bool(cn), brand_name=cn),
    "knowledge-base": lambda cn, ci: Heartbeat(f"knowledge-{ci or 'default'}", f"{cn + ' ' if cn else ''}Knowledge Agent", "🧠", "Knowledge", ci, white_label=bool(cn), brand_name=cn),
    "exec-assistant": lambda cn, ci: Heartbeat(f"exec-{ci or 'default'}", f"{cn + ' ' if cn else ''}Exec Assistant", "👔", "Executive", ci, white_label=bool(cn), brand_name=cn),
}