import json
from mlf import ConflictResult, ConflictType, RuleBasedVerifier

PROMPT = '''A memory holds a value for one attribute of an entity X.
  Attribute: {attribute}
  Old value: {old}
  Later value: {new}
Does the later value replace the old one with a concrete new value of exactly the same attribute (e.g. a new count, time, amount, name or place)? Answer false if the later value is vague, a goal or plan, an activity, or describes a related but different thing (e.g. one new item when the attribute is a total).
Judge only the form of the values, not whether either is true.
Return JSON: {{"replaces": true}} or {{"replaces": false}}.'''


def attribute(claim) -> str:
    # The entity is masked: the check judges the form of the values, and a 7B model rejects
    # updates that contradict what it knows about a named entity.
    if "{s}" in claim.predicate:  # sentence template, e.g. "{s} was founded by {o}."
        return claim.predicate.replace("{s}", "X").replace("{o}", "...")
    return f"{claim.predicate} (of X)"


class LLMUpdateVerifier:
    """Rule-based verifier whose temporal updates must also pass an LLM check, so a vague or
    off-attribute extraction cannot supersede a concrete belief."""

    def __init__(self, llm):
        self.llm = llm
        self.rules = RuleBasedVerifier()
        self.calls = 0

    topic_bound = True  # asks the LLM only about rule-based updates, which share a topic

    def verify(self, new_claim, old_claim):
        result = self.rules.verify(new_claim, old_claim)
        if result.conflict_type != ConflictType.DYNAMIC_UPDATE:
            return result
        raw = self.llm.chat(PROMPT.format(attribute=attribute(old_claim), old=old_claim.value, new=new_claim.value),
                            json_mode=True)
        self.calls += 1
        try:
            replaces = json.loads(raw).get('replaces', True) is not False
        except (json.JSONDecodeError, AttributeError):
            replaces = True  # unreadable answer: keep the rule-based verdict
        if replaces:
            return result
        # Not a clear replacement: let both coexist (score 0 neither erodes nor replaces the belief).
        # Folding it in as duplicate support archived the newer value and lost true updates the check missed.
        return ConflictResult(ConflictType.CONDITIONAL_COEXISTENCE, 0.0, True, 'LLM: not a concrete replacement')
