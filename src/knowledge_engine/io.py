import json
from pathlib import Path
from .model import KnowledgeBase
def load_kb(path):
    with Path(path).open(encoding="utf-8") as f: return KnowledgeBase.from_dict(json.load(f))
def save_kb(kb,path):
    with Path(path).open("x",encoding="utf-8") as f: json.dump(kb.to_dict(),f,ensure_ascii=False,indent=2); f.write("\n")
def result_to_dict(r):
    return {"semantics":"least_fixed_point","base_facts":sorted(r.facts),"derivable":sorted(r.derivable),
      "closure":sorted(r.facts|r.derivable),"unresolved_nodes":sorted(r.all_nodes-r.facts-r.derivable),
      "depth":dict(sorted(r.depth.items())),"witness_rule":dict(sorted(r.witness_rule.items())),
      "supporting_rules":{k:list(v) for k,v in sorted(r.supports.items())},"rounds":[sorted(x) for x in r.rounds]}
def save_analysis(r,path):
    with Path(path).open("x",encoding="utf-8") as f: json.dump(result_to_dict(r),f,ensure_ascii=False,indent=2); f.write("\n")
