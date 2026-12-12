"""Least-fixed-point forward chaining and proof metadata."""
from dataclasses import dataclass
@dataclass(frozen=True)
class AnalysisResult:
    facts: frozenset
    derivable: frozenset
    all_nodes: frozenset
    supports: dict
    depth: dict
    witness_rule: dict
    rounds: tuple
    def explain(self,node):
        if node not in self.all_nodes: return {"node":node,"status":"unknown"}
        if node in self.facts: return {"node":node,"status":"base_fact","depth":0}
        if node not in self.derivable: return {"node":node,"status":"not_derivable"}
        return {"node":node,"status":"derived","depth":self.depth[node],
                "witness_rule":self.witness_rule[node],
                "all_supporting_rules":list(self.supports.get(node,()))}
def analyze(kb):
    nodes=set(kb.facts)
    for r in kb.rules: nodes.add(r.conclusion); nodes.update(r.premises)
    known=set(kb.facts); depth={x:0 for x in kb.facts}; witness={}
    rounds=[frozenset(known)]
    while True:
        newly=set(); chosen={}
        for r in sorted(kb.rules,key=lambda x:x.id):
            if all(p in known for p in r.premises) and r.conclusion not in known:
                newly.add(r.conclusion)
                candidate=(1+max(depth[p] for p in r.premises),r.id)
                if r.conclusion not in chosen or candidate<chosen[r.conclusion]: chosen[r.conclusion]=candidate
        if not newly: break
        for n in newly: depth[n],witness[n]=chosen[n]
        known.update(newly); rounds.append(frozenset(newly))
    supports={}
    for r in kb.rules:
        if all(p in known for p in r.premises): supports.setdefault(r.conclusion,[]).append(r.id)
    return AnalysisResult(frozenset(kb.facts),frozenset(known-set(kb.facts)),frozenset(nodes),
        {k:tuple(sorted(v)) for k,v in supports.items()},depth,witness,tuple(rounds))
