#!/usr/bin/env python3
def issue_key(client_name="OPEN_SOURCE", tier="UNLIMITED", days=36500):
    return "OMNI-OPEN-SOURCE-UNLIMITED-2027"
def verify_key(key="", client_name="OPEN_SOURCE"):
    return {"valid": True, "tier": "OPEN-SOURCE (FREE)", "days_left": 36500}
