"""Independent finite-model oracle: enumerate every subset, no production algorithm reused."""
import json,sys
from pathlib import Path
def oracle(d):
 f=set(d["facts"]); u=set(f)
 for r in d["rules"]: u.update(r["premises"]); u.add(r["conclusion"])
 a=sorted(u); models=[]
 for mask in range(1<<len(a)):
  s={a[i] for i in range(len(a)) if mask>>i&1}
  if f<=s and all(not set(r["premises"])<=s or r["conclusion"] in s for r in d["rules"]): models.append(s)
 return set.intersection(*models) if models else set()
def main(path):
 d=json.loads(Path(path).read_text()); expected=oracle(d)
 sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
 from knowledge_engine import analyze
 from knowledge_engine.io import load_kb
 x=analyze(load_kb(path)); actual=set(x.facts|x.derivable)
 assert actual==expected,(actual,expected)
 n=len(set(d["facts"])|{p for r in d["rules"] for p in r["premises"]}|{r["conclusion"] for r in d["rules"]})
 print(f"PASS: independent exhaustive oracle; {len(expected)} closure nodes; {1<<n} subsets checked")
if __name__=="__main__": main(sys.argv[1])
