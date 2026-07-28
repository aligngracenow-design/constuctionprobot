#!/usr/bin/env python3
"""
Smoke test for the new API gateway and repositories.
"""

import sys
sys.path.insert(0, '/opt/data/agentforce')

from repositories import get_proposals_repo, get_ops_repo, get_subs_repo, get_bot_roles_repo
from repositories import QueryOptions, QueryFilter

def test_repositories():
    print("Testing repositories...")
    
    # Test proposals
    proposals = get_proposals_repo()
    print(f"✅ Proposals repo: {proposals.count()} items")
    
    # Test ops
    ops = get_ops_repo()
    total_items = sum(ops.count(c) for c in ops.COLLECTIONS)
    print(f"✅ Ops repo: {total_items} total items")
    for coll in ops.COLLECTIONS:
        cnt = ops.count(coll)
        if cnt > 0:
            print(f"  {coll}: {cnt}")
    
    # Test subs
    subs = get_subs_repo()
    print(f"✅ Subs repo: {subs.count()} items")
    
    # Test bot roles
    roles = get_bot_roles_repo()
    print(f"✅ Bot roles repo: {roles.count()} items")
    
    print("\n🎉 All repositories working!")

def test_auth():
    print("\nTesting auth...")
    from auth import create_access_token, verify_token, create_portal_token, verify_portal_token
    
    # Test JWT
    token = create_access_token('user123', 'exec', 'tenant1')
    payload = verify_token(token)
    assert payload.sub == 'user123'
    assert payload.role == 'exec'
    assert payload.role_level == 3
    print("✅ JWT create/verify works")
    
    # Test portal token
    portal = create_portal_token('ws1', 'user1', 'foreman', True)
    verified = verify_portal_token(portal)
    assert verified.workspace_id == 'ws1'
    assert verified.role == 'foreman'
    assert verified.is_staff == True
    print("✅ Portal token create/verify works")
    
    # Test role hierarchy
    from auth import ROLE_LEVELS
    assert ROLE_LEVELS['owner'] > ROLE_LEVELS['exec'] > ROLE_LEVELS['foreman'] > ROLE_LEVELS['sub']
    print("✅ Role hierarchy correct")

if __name__ == '__main__':
    test_repositories()
    test_auth()
    print("\n✅ All smoke tests passed!")