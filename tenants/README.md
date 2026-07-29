# MURVIS TENANTS — Isolated Business Murvis Instances

Each subdirectory here is a **separate customer tenant** created by the AgentForce MURVIS Factory.

## Structure
```
tenants/
  <customer-slug>/
    brain/           ← this customer's ISOLATED knowledge base
      *.md           ← Business DNA, ops, projects, docs (customer-only)
```

## Isolation Rules (enforced in factory_server.py)
1. A Business Murvis reads ONLY its own `tenants/<slug>/brain/`.
2. It NEVER reads the Master Murvis brain (`../murvis-brain/`).
3. It NEVER reads another customer's tenant.
4. `handle_agent_chat` injects `get_tenant_brain_context(customer, query)` — scoped to one tenant.

## Hierarchy
```
RYAN
 └── MASTER MURVIS (../murvis-brain — PRIVATE)
      └── AGENTFORCE.WORKS
           └── MURVIS FACTORY
                └── Business Murvis (tenants/<slug> — ISOLATED)
                     └── AI Agents (the workers)
```

Master Murvis is the Architect. Business Murvis instances are the Business Twins. Their agents are the Workers. Zero cross-contamination.
