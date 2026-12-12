"""Immutable and validated raw knowledge-base model."""
from dataclasses import dataclass, field
from typing import Tuple
import re
_NAME = re.compile(r"^[A-Za-z][A-Za-z0-9_.:-]*$")
class ValidationError(ValueError): pass
def _check(s, label):
    if not isinstance(s, str) or not _NAME.fullmatch(s):
        raise ValidationError(f"invalid {label}: {s!r}")
    return s
@dataclass(frozen=True, order=True)
class Rule:
    id: str
    premises: Tuple[str, ...]
    conclusion: str
    def __post_init__(self):
        _check(self.id, "rule id"); _check(self.conclusion, "conclusion")
        if isinstance(self.premises, (str, bytes)): raise ValidationError("premises must be a sequence")
        ps = tuple(_check(x, "premise") for x in self.premises)
        if not ps: raise ValidationError("empty-premise rules are forbidden; use a base fact")
        if len(set(ps)) != len(ps): raise ValidationError("duplicate premise")
        object.__setattr__(self, "premises", ps)
@dataclass(frozen=True)
class KnowledgeBase:
    facts: frozenset = field(default_factory=frozenset)
    rules: Tuple[Rule, ...] = field(default_factory=tuple)
    def __post_init__(self):
        fs = frozenset(_check(x, "fact") for x in self.facts)
        rs = tuple(self.rules)
        if any(not isinstance(x, Rule) for x in rs): raise ValidationError("rules must be Rule objects")
        ids = [x.id for x in rs]
        if len(ids) != len(set(ids)): raise ValidationError("rule ids must be unique")
        object.__setattr__(self, "facts", fs); object.__setattr__(self, "rules", rs)
    @classmethod
    def from_dict(cls, d):
        if not isinstance(d, dict) or set(d) != {"facts","rules"}: raise ValidationError("JSON needs exactly facts and rules")
        if not isinstance(d["facts"], list) or not isinstance(d["rules"], list): raise ValidationError("facts/rules must be arrays")
        rs=[]
        for x in d["rules"]:
            if not isinstance(x,dict) or set(x)!={"id","premises","conclusion"} or not isinstance(x["premises"],list):
                raise ValidationError("invalid rule object")
            rs.append(Rule(x["id"],tuple(x["premises"]),x["conclusion"]))
        return cls(frozenset(d["facts"]),tuple(rs))
    def to_dict(self):
        return {"facts":sorted(self.facts),"rules":[{"id":r.id,"premises":list(r.premises),"conclusion":r.conclusion} for r in sorted(self.rules,key=lambda x:x.id)]}
    def with_fact(self, x): return KnowledgeBase(self.facts|{_check(x,"fact")},self.rules)
    def without_fact(self, x): return KnowledgeBase(self.facts-{x},self.rules)
    def with_rule(self, r):
        if any(x.id==r.id for x in self.rules): raise ValidationError("rule id already exists")
        return KnowledgeBase(self.facts,self.rules+(r,))
    def without_rule(self, rid): return KnowledgeBase(self.facts,tuple(x for x in self.rules if x.id!=rid))
