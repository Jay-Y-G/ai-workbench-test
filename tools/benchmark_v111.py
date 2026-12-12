"""Reproduce V1.1.1 deep-proof, capped-proof, and support-antichain workloads.

Run after installation, or from the repository root with:
  PYTHONPATH=src:v1_1 python tools/benchmark_v111.py
"""
import time
import tracemalloc
from knowledge_engine import KnowledgeBase, Rule
from knowledge_engine_v11 import enumerate_proofs, minimal_fact_supports


def measure(label, fn):
    tracemalloc.start()
    started = time.perf_counter()
    result = fn()
    elapsed = time.perf_counter() - started
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"{label}: seconds={elapsed:.4f}, peak_mib={peak / 1048576:.4f}")
    return result


def main():
    n = 1500
    chain = KnowledgeBase(frozenset({"N0"}), tuple(
        Rule(f"r{i:05d}", (f"N{i}",), f"N{i+1}") for i in range(n)))
    proof = measure("deep_chain_1500", lambda: enumerate_proofs(chain, f"N{n}", max_proofs=1))
    print("deep_chain_proofs:", len(proof.proofs), "expansions:", proof.expansions)

    depth = 14
    rules = []
    for i in range(1, depth + 1):
        rules.extend((Rule(f"r{i:02d}a", (f"X{i-1}",), f"X{i}"),
                      Rule(f"r{i:02d}b", (f"X{i-1}",), f"X{i}")))
    family = KnowledgeBase(frozenset({"X0"}), tuple(rules))
    capped = measure("proof_family_16384_max_proofs_1",
                     lambda: enumerate_proofs(family, f"X{depth}", max_proofs=1))
    print("capped_proofs:", len(capped.proofs), "truncated:", capped.truncated,
          "expansions:", capped.expansions)

    facts = {"S0"}
    rules = []
    previous = "S0"
    for i in range(12):
        left, right, choice, target = f"L{i}", f"R{i}", f"C{i}", f"S{i+1}"
        facts.update((left, right))
        rules.extend((Rule(f"l{i}", (left,), choice),
                      Rule(f"r{i}", (right,), choice),
                      Rule(f"join{i}", (previous, choice), target)))
        previous = target
    antichain = KnowledgeBase(frozenset(facts), tuple(rules))
    supports = measure("support_antichain_4096", lambda: minimal_fact_supports(antichain))
    print("support_count:", len(supports[previous]))


if __name__ == "__main__":
    main()
