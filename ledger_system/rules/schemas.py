from typing import List, Union, Any, Dict
from pydantic import BaseModel, Field

class Condition(BaseModel):
    fact: str # e.g. "referrer.plan"
    operator: str # e.g. "==", ">", "in"
    value: Any

class RuleConditions(BaseModel):
    all: List[Condition] = []
    any: List[Condition] = []

class Action(BaseModel):
    type: str # e.g. "CREDIT_REWARD"
    params: Dict[str, Any] # e.g. {"amount": 500}

class Rule(BaseModel):
    rule_id: str
    conditions: RuleConditions
    actions: List[Action]
