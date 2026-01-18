from typing import Dict, Any, List
from ledger_system.rules.schemas import Rule, Condition, Action

class RuleEvaluator:
    def __init__(self):
        pass

    def evaluate(self, rule: Rule, context: Dict[str, Any]) -> List[Action]:
        """
        Evaluates a rule against a given context.
        Returns a list of actions to execute if conditions are met.
        """
        is_match = self._check_conditions(rule.conditions, context)
        if is_match:
            return rule.actions
        return []

    def _check_conditions(self, conditions, context: Dict[str, Any]) -> bool:
        # Check 'all' conditions (AND)
        if conditions.all:
            for condition in conditions.all:
                if not self._evaluate_condition(condition, context):
                    return False
        
        # Check 'any' conditions (OR) - if 'any' is present, at least one must match
        if conditions.any:
            any_match = False
            for condition in conditions.any:
                if self._evaluate_condition(condition, context):
                    any_match = True
                    break
            if not any_match:
                return False
                
        return True

    def _evaluate_condition(self, condition: Condition, context: Dict[str, Any]) -> bool:
        fact_value = self._get_value_from_context(condition.fact, context)
        
        if condition.operator == "==":
            return fact_value == condition.value
        elif condition.operator == "!=":
            return fact_value != condition.value
        elif condition.operator == ">":
            return fact_value > condition.value
        elif condition.operator == "<":
            return fact_value < condition.value
        elif condition.operator == ">=":
            return fact_value >= condition.value
        elif condition.operator == "<=":
            return fact_value <= condition.value
        elif condition.operator == "in":
            return fact_value in condition.value
        
        return False

    def _get_value_from_context(self, path: str, context: Dict[str, Any]) -> Any:
        # Resolve dot notation e.g. "referrer.plan"
        keys = path.split('.')
        current = context
        for key in keys:
            if isinstance(current, dict) and key in current:
                current = current[key]
            else:
                return None
        return current
