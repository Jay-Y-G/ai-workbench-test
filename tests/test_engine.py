import unittest
from knowledge_engine import Rule,KnowledgeBase,analyze,ValidationError
def make(f=(),r=()): return KnowledgeBase(frozenset(f),tuple(r))
class Tests(unittest.TestCase):
 def test_given(self):
  k=make(["A","B"],[Rule("r1",("A",),"C"),Rule("r2",("B",),"D"),Rule("r3",("C","D"),"E"),Rule("r4",("E",),"F"),Rule("r5",("F",),"E"),Rule("r6",("F",),"G"),Rule("r7",("A",),"G"),Rule("r8",("H",),"I"),Rule("r9",("I",),"H")])
  x=analyze(k); self.assertEqual(x.derivable,{"C","D","E","F","G"}); self.assertEqual(set(x.supports["G"]),{"r6","r7"}); self.assertEqual(x.depth["G"],1); self.assertEqual(x.depth["E"],2); self.assertNotIn("H",x.derivable)
 def test_and(self): self.assertNotIn("C",analyze(make(["A"],[Rule("r",("A","B"),"C")])).derivable)
 def test_fact_delete(self):
  k=make(["A","B"],[Rule("a",("A",),"C"),Rule("b",("B",),"D"),Rule("j",("C","D"),"E")])
  x=analyze(KnowledgeBase(frozenset({"A"}),k.rules)); self.assertNotIn("E",x.derivable); self.assertNotIn("D",x.derivable)
 def test_rule_delete(self):
  k=make(["A"],[Rule("a",("A",),"B"),Rule("b",("B",),"C")]); self.assertIn("C",analyze(k).derivable); self.assertEqual(analyze(k.without_rule("a")).derivable,set())
 def test_grounded_cycle_and_self_loop(self):
  x=analyze(make(["A"],[Rule("ab",("A",),"B"),Rule("bc",("B",),"C"),Rule("cb",("C",),"B"),Rule("z",("Z",),"Z")]))
  self.assertEqual(x.derivable,{"B","C"})
 def test_multi_and_duplicate_logic(self):
  x=analyze(make(["A","B"],[Rule("a",("A",),"X"),Rule("b",("B",),"X"),Rule("a2",("A",),"X")]))
  self.assertEqual(set(x.supports["X"]),{"a","a2","b"})
 def test_validation(self):
  for fn in [lambda:Rule("bad id",("A",),"B"),lambda:Rule("e",(),"B"),lambda:Rule("d",("A","A"),"B"),lambda:KnowledgeBase(frozenset(),(Rule("x",("A",),"B"),Rule("x",("B",),"C")))]:
   with self.assertRaises(ValidationError): fn()
 def test_add_fact_and_rule(self):
  k=make(["A"],[])
  k2=k.with_rule(Rule("new",("A","B"),"C")).with_fact("B")
  self.assertEqual(analyze(k2).derivable,{"C"})
  self.assertEqual(k.facts,{"A"}); self.assertEqual(k.rules,())
 def test_explain_unknown(self): self.assertEqual(analyze(make()).explain("Q")["status"],"unknown")
if __name__=="__main__": unittest.main()
