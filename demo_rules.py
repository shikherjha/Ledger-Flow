from ledger_system.rules.schemas import Rule, Condition, Action, RuleConditions
from ledger_system.rules.engine import RuleEvaluator

def test_rule_execution():
    # 1. Define a Rule (Bonus Trigger)
    # "If referrer is paid AND event is signup -> Credit 500"
    rule = Rule(
        rule_id="bonus_rule_01",
        conditions=RuleConditions(
            all=[
                Condition(fact="referrer.plan", operator="==", value="PAID"),
                Condition(fact="event.type", operator="==", value="SIGNUP")
            ]
        ),
        actions=[
            Action(type="CREDIT_REWARD", params={"amount": 500, "currency": "USD"})
        ]
    )

    evaluator = RuleEvaluator()

    # 2. Test Case A: Conditions Met
    context_success = {
        "referrer": {"id": "123", "plan": "PAID"},
        "event": {"type": "SIGNUP"}
    }
    
    actions = evaluator.evaluate(rule, context_success)
    print(f"Context A (Should Match): {'✅ Matched' if actions else '❌ Failed'}")
    if actions:
        print(f"   -> Executing: {actions[0].type} with {actions[0].params}")

    # 3. Test Case B: Conditions NOT Met
    context_fail = {
        "referrer": {"id": "123", "plan": "FREE"}, # Plan is FREE, should fail
        "event": {"type": "SIGNUP"}
    }

    actions_fail = evaluator.evaluate(rule, context_fail)
    print(f"Context B (Should Fail):  {'✅ Correctly Ignored' if not actions_fail else '❌ Wrongly Matched'}")

if __name__ == "__main__":
    test_rule_execution()
