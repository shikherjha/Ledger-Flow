import json
from ledger_system.rules.schemas import Rule

# This script demonstrates how we would bridge Natural Language to our Rule AST.

SYSTEM_PROMPT = """
You are a Rule Engine configuration assistant.
Convert the user's natural language requirement into a JSON Rule object.

Output Format:
{
  "rule_id": "string",
  "conditions": {
    "all": [
      { "fact": "string (path.to.property)", "operator": "== | > | < | in", "value": "any" }
    ]
  },
  "actions": [
    { "type": "CREDIT_REWARD | EMAIL_USER", "params": { ... } }
  ]
}

Available Facts:
- referrer.plan (PAID, FREE)
- referred.subscribed (true, false)
- event.type (SUBSCRIPTION, SIGNUP)

Available Actions:
- CREDIT_REWARD (params: amount, currency)
"""

USER_INPUT = "If referrer is a paid user and the new user subscribes, give 500 INR credit."

# Simulated LLM Response (Deterministic for demo)
LLM_RESPONSE_JSON = """
{
  "rule_id": "reward_paid_referrer_subscription",
  "conditions": {
    "all": [
      { "fact": "referrer.plan", "operator": "==", "value": "PAID" },
      { "fact": "referred.subscribed", "operator": "==", "value": true }
    ]
  },
  "actions": [
    {
      "type": "CREDIT_REWARD",
      "params": {
        "amount": 500,
        "currency": "INR"
      }
    }
  ]
}
"""

def demo_conversion():
    print(f"--- 1. User Input ---\n{USER_INPUT}\n")
    print(f"--- 2. System Prompt ---\n{SYSTEM_PROMPT[:100]}... (truncated)\n")
    
    # 3. Validation Step
    print("--- 3. Validation & Parsing ---")
    try:
        data = json.loads(LLM_RESPONSE_JSON)
        rule = Rule(**data)
        print("✅ Valid Rule Object Created!")
        print(rule.json(indent=2))
        return rule
    except Exception as e:
        print(f"❌ Validation Failed: {e}")

if __name__ == "__main__":
    demo_conversion()
