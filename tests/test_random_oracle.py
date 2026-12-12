import random,unittest
from knowledge_engine import Rule,KnowledgeBase,analyze
def oracle(facts,rules):
 u=set(facts)
 for r in rules:u.update(r.premises);u.add(r.conclusion)
 a=sorted(u); models=[]
 for m in range(1<<len(a)):
  s={a[i] for i in range(len(a)) if m>>i&1}
  if facts<=s and all(not set(r.premises)<=s or r.conclusion in s for r in rules):models.append(s)
 return set.intersection(*models) if models else set()
class RandomOracle(unittest.TestCase):
 def test_80_generated_bases(self):
  rng=random.Random(20261211); names=list("ABCDEF")
  for case in range(80):
   facts=set(rng.sample(names,rng.randrange(3))); rules=[]
   for i in range(rng.randrange(8)):
    rules.append(Rule(f"r{i}",tuple(rng.sample(names,rng.randrange(1,3))),rng.choice(names)))
   k=KnowledgeBase(frozenset(facts),tuple(rules)); x=analyze(k)
   self.assertEqual(set(x.facts|x.derivable),oracle(facts,rules),f"case {case}")
if __name__=="__main__":unittest.main()
