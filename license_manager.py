#!/usr/bin/env python3
import hashlib, hmac, json, os, time
SECRET = os.environ.get("OMNI_MASTER_SECRET", "SABRINA_APEX_2027_SIGN").encode("utf-8")
def issue_key(client_name, tier="ENTERPRISE", days=365):
    exp = int(time.time()) + days * 86400
    payload = f"{client_name.strip()}|{tier.upper()}|{exp}"
    sig = hmac.new(SECRET, payload.encode("utf-8"), hashlib.sha256).hexdigest()[:16].upper()
    return f"OMNI-{tier.upper()}-{exp}-{sig}"
def verify_key(key, client_name="TRIAL"):
    if not key or key == "OMNI-PRO-2027-TRIAL":
        return {"valid": True, "tier": "TRIAL", "days_left": 14}
    parts = key.split("-")
    if len(parts) != 4 or parts[0] != "OMNI":
        return {"valid": False, "reason": "Invalid format"}
    tier, exp_s, sig = parts[1], parts[2], parts[3]
    if not exp_s.isdigit() or int(exp_s) < int(time.time()):
        return {"valid": False, "reason": "Expired"}
    expected = hmac.new(SECRET, f"{client_name.strip()}|{tier}|{exp_s}".encode("utf-8"), hashlib.sha256).hexdigest()[:16].upper()
    if not hmac.compare_digest(sig, expected):
        return {"valid": False, "reason": "Bad signature"}
    return {"valid": True, "tier": tier, "days_left": (int(exp_s) - int(time.time())) // 86400}
if __name__ == "__main__":
    k = issue_key("Client_01", "ENTERPRISE", 365)
    print(json.dumps({"issued": k, "check": verify_key(k, "Client_01")}))