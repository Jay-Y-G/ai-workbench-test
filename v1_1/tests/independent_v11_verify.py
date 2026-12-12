"""Independent V1.1 checks: exhaustive base-axiom subsets and structural proof validation."""
import itertools, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from knowledge_engine import Rule, KnowledgeBase
from knowledge_engine_v11 import minimal_fact_supports, enumerate_proofs, analyze_fact_removal

def closure_by_repeated_model_scan(facts, rules):
    # Deliberately separate slow declarative closure implementation.
    universe=set(facts)
    for r in rules: universe.update(r.premises); universe.add(r.conclusion)
    # For every subset, test if it is a model; their intersection is least model.
    models=[]
    nodes=sorted(universe)
    for mask in range(1<<len(nodes)):
        s={nodes[i] for i in range(len(nodes)) if mask>>i&1}
        if set(facts)<=s and all(not set(r.premises)<=s or r.conclusion in s for r in rules):
            models.append(s)
    return set.intersection(*models) if models else set()

def brute_minimal_supports(kb, node):
    facts=sorted(kb.facts); candidates=[]
    for mask in range(1<<len(facts)):
        chosen={facts[i] for i in range(len(facts)) if mask>>i&1}
        if node in closure_by_repeated_model_scan(chosen,kb.rules):
            if not any(old < chosen for old in candidates):
                candidates=[old for old in candidates if not chosen < old]
                candidates.append(chosen)
    return {frozenset(x) for x in candidates}

def check_tree(tree, kb, branch=frozenset()):
    node=tree["node"]
    assert node not in branch, f"cyclic proof branch at {node}"
    if tree["kind"]=="base_fact":
        assert node in kb.facts
        assert set(tree)=={"node","kind"}
        return
    rule=next(r for r in kb.rules if r.id==tree["rule_id"])
    assert rule.conclusion==node
    assert len(tree["premises"])==len(rule.premises)
    for child,premise in zip(tree["premises"],rule.premises):
        assert child["node"]==premise
        check_tree(child,kb,branch|{node})

def main():
    k=KnowledgeBase(frozenset({"A","B"}),(
      Rule("ac",("A",),"C"),Rule("bd",("B",),"D"),
      Rule("cde",("C","D"),"E"),Rule("ef",("E",),"F"),
      Rule("fe",("F",),"E"),Rule("fg",("F",),"G"),Rule("ag",("A",),"G"),
      Rule("hi",("H",),"I"),Rule("ih",("I",),"H")))
    got=minimal_fact_supports(k)
    for node in sorted({x for r in k.rules for x in r.premises}|{r.conclusion for r in k.rules}|set(k.facts)):
        assert set(got.get(node,()))==brute_minimal_supports(k,node), (node,got.get(node),brute_minimal_supports(k,node))
    for node in sorted(k.facts|frozenset(got)):
        p=enumerate_proofs(k,node)
        for tree in p.proofs: check_tree(tree,k)
        assert bool(p.proofs)==(bool(brute_minimal_supports(k,node)))
    # Independently check deletion impact against two exhaustive least-model calculations.
    impact = analyze_fact_removal(k, "A")
    before = closure_by_repeated_model_scan(k.facts, k.rules)
    after = closure_by_repeated_model_scan(k.facts - {"A"}, k.rules)
    assert set(impact.lost_nodes) == before - after
    assert set(impact.retained_nodes) == before & after
    old_fired = {r.id for r in k.rules if set(r.premises) <= before}
    new_fired = {r.id for r in k.rules if set(r.premises) <= after}
    assert set(impact.newly_unfired_rules) == old_fired - new_fired
    print("PASS: independent powerset support oracle; all node supports match.")
    print("PASS: every enumerated proof is a finite rule-correct acyclic proof tree.")
    print("PASS: fact-removal impact matches independent before/after least-model oracles.")
if __name__=="__main__": main()
