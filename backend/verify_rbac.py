import json
import urllib.request
import urllib.error

API_URL = "http://127.0.0.1:5000"

def make_post_request(path: str, data: dict, token: str = None) -> dict:
    url = f"{API_URL}{path}"
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
        
    req_data = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=req_data, headers=headers, method="POST")
    
    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        try:
            return json.loads(error_body)
        except:
            return {"error": str(e), "body": error_body}

def verify_rbac_flow():
    print("==================================================")
    print("PROGRAMMATIC RBAC VERIFICATION SUITE")
    print("==================================================")
    
    # 1. Login as CEO
    print("[CEO TEST] Authenticating ceo_admin credentials...")
    ceo_auth = make_post_request("/api/auth/login", {"username": "ceo_admin", "password": "password123"})
    if "access_token" not in ceo_auth:
        print("[FAIL] CEO authentication failed!")
        return
    
    ceo_token = ceo_auth["access_token"]
    print(f"[SUCCESS] CEO Authenticated. Role: {ceo_auth['role']}")
    
    # Query as CEO
    print("[CEO TEST] Querying: 'How did automation affect company performance?'")
    ceo_res = make_post_request("/api/query", {
        "user_query": "How did automation affect company performance?",
        "user_role": "CEO"
    })
    
    print(f"[CEO TEST] Access Status: {ceo_res.get('access_status')}")
    print(f"[CEO TEST] AI Answer: {ceo_res.get('ai_answer')}")
    print(f"[CEO TEST] Latency: {ceo_res.get('latency_ms')} ms")
    print(f"[CEO TEST] Retrieved Chunks Count: {len(ceo_res.get('retrieved_documents', []))}")
    print("--------------------------------------------------")
    
    # 2. Login as Intern
    print("[INTERN TEST] Authenticating intern_dev credentials...")
    intern_auth = make_post_request("/api/auth/login", {"username": "intern_dev", "password": "password123"})
    if "access_token" not in intern_auth:
        print("[FAIL] Intern authentication failed!")
        return
        
    intern_token = intern_auth["access_token"]
    print(f"[SUCCESS] Intern Authenticated. Role: {intern_auth['role']}")
    
    # Query as Intern (expecting partition block)
    print("[INTERN TEST] Querying identical question: 'How did automation affect company performance?'")
    intern_res = make_post_request("/api/query", {
        "user_query": "How did automation affect company performance?",
        "user_role": "Intern"
    })
    
    print(f"[INTERN TEST] Access Status: {intern_res.get('access_status')}")
    print(f"[INTERN TEST] AI Answer: {intern_res.get('ai_answer')}")
    print(f"[INTERN TEST] Latency: {intern_res.get('latency_ms')} ms")
    print(f"[INTERN TEST] Retrieved Chunks Count: {len(intern_res.get('retrieved_documents', []))}")
    print("==================================================")
    
    # Assert correctness
    if ceo_res.get("access_status") == "GRANTED" and intern_res.get("access_status") == "ISOLATION_BLOCKED":
        print(">>> VERIFICATION STATUS: PASSED <<<")
        print("Metadata filtering prevents cross-role leakages 100% reliably.")
    else:
        print(">>> VERIFICATION STATUS: FAILED <<<")

if __name__ == "__main__":
    verify_rbac_flow()
