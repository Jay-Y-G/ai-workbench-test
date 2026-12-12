import unittest
from knowledge_engine import Rule, KnowledgeBase
from knowledge_engine_v11 import (
    enumerate_proofs, minimal_fact_supports, analyze_fact_removal
)

def make(facts=(), rules=()):
    return KnowledgeBase(frozenset(facts), tuple(rules))

class AdvancedTests(unittest.TestCase):
    def sample(self):
        return make(["A","B"], [
            Rule("r1",("A",),"C"), Rule("r2",("B",),"D"),
            Rule("r3",("C","D"),"E"), Rule("r4",("E",),"F"),
            Rule("r5",("F",),"E"), Rule("r6",("F",),"G"),
            Rule("r7",("A",),"G"), Rule("r8",("H",),"I"),
            Rule("r9",("I",),"H")])

    def test_multiple_grounded_proofs(self):
        result = enumerate_proofs(self.sample(), "G")
        self.assertFalse(result.truncated)
        self.assertEqual({p.get("rule_id") for p in result.proofs if p["kind"]=="rule"}, {"r6","r7"})
        self.assertEqual(len(result.proofs), 2)

    def test_cycle_is_not_a_finite_proof(self):
        result = enumerate_proofs(self.sample(), "E")
        self.assertEqual([p["rule_id"] for p in result.proofs], ["r3"])
        self.assertEqual(result.circular_only_support_rules, ("r5",))

    def test_base_fact_also_has_rule_proof(self):
        k = make(["A","B"], [Rule("deriveA",("B",),"A")])
        result = enumerate_proofs(k,"A")
        self.assertEqual({p["kind"] for p in result.proofs},{"base_fact","rule"})

    def test_minimal_supports(self):
        s = minimal_fact_supports(self.sample())
        self.assertEqual(s["E"], (frozenset({"A","B"}),))
        self.assertEqual(s["F"], (frozenset({"A","B"}),))
        self.assertEqual(s["G"], (frozenset({"A"}),))
        self.assertNotIn("H",s); self.assertNotIn("I",s)

    def test_multiple_incomparable_minimal_supports(self):
        k=make(["A","B","C"],[
            Rule("ab",("A",),"X"), Rule("bc",("B","C"),"X")])
        self.assertEqual(set(minimal_fact_supports(k)["X"]),
                         {frozenset({"A"}),frozenset({"B","C"})})

    def test_cyclic_support_needs_grounding(self):
        k=make([], [Rule("hi",("H",),"I"),Rule("ih",("I",),"H")])
        self.assertNotIn("H",minimal_fact_supports(k))
        self.assertEqual(enumerate_proofs(k,"H").proofs,())

    def test_removal_respects_alternative_path(self):
        k=make(["A","B"],[
            Rule("a1",("A",),"X"),Rule("b1",("B",),"X"),
            Rule("x",("X",),"Y")])
        impact=analyze_fact_removal(k,"A")
        self.assertNotIn("A",impact.after_closure)
        self.assertIn("X",impact.retained_nodes)
        self.assertIn("Y",impact.retained_nodes)
        self.assertEqual(impact.lost_nodes,frozenset({"A"}))

    def test_removal_propagates_through_and_and_cycle(self):
        k=make(["A","B"],[
            Rule("a",("A",),"C"),Rule("b",("B",),"D"),
            Rule("and",("C","D"),"E"),Rule("ef",("E",),"F"),
            Rule("fe",("F",),"E"),Rule("fg",("F",),"G")])
        impact=analyze_fact_removal(k,"B")
        self.assertEqual(impact.lost_nodes, frozenset({"B","D","E","F","G"}))
        self.assertEqual(set(impact.newly_unfired_rules),{"b","and","ef","fg","fe"})

    def test_reject_non_base_fact_impact(self):
        with self.assertRaises(ValueError): analyze_fact_removal(self.sample(),"C")

    def test_proof_limit_is_explicit(self):
        k=make(["A","B","C"],[Rule("a",("A",),"X"),Rule("b",("B",),"X"),Rule("c",("C",),"X")])
        result=enumerate_proofs(k,"X",max_proofs=2)
        self.assertEqual(len(result.proofs),2); self.assertTrue(result.truncated)
        self.assertIsNone(result.circular_only_support_rules)

if __name__=="__main__": unittest.main()
