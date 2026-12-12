import argparse,json
from .io import load_kb,save_analysis,result_to_dict
from .engine import analyze
def main(argv=None):
    p=argparse.ArgumentParser(description="Knowledge dependency analyzer")
    p.add_argument("input"); p.add_argument("-o","--output"); p.add_argument("--explain")
    a=p.parse_args(argv); r=analyze(load_kb(a.input))
    if a.output: save_analysis(r,a.output)
    print(json.dumps(r.explain(a.explain) if a.explain else result_to_dict(r),ensure_ascii=False,indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
