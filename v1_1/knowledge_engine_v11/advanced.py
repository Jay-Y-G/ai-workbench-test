"""V1.1 advanced analysis extensions, hardened for V1.1.1.

The public mathematical semantics are unchanged: support families are
inclusion-minimal antichains, and proofs are finite branch-acyclic trees.
"""
from dataclasses import dataclass
from itertools import combinations, islice, product
from typing import Dict, FrozenSet, Optional, Tuple
from knowledge_engine.engine import analyze
from knowledge_engine.model import KnowledgeBase


@dataclass(frozen=True)
class ProofAnalysis:
    node: str
    proofs: Tuple[dict, ...]
    truncated: bool
    circular_only_support_rules: Optional[Tuple[str, ...]]
    resource_limited: bool = False
    expansions: int = 0


@dataclass(frozen=True)
class FactImpact:
    removed_fact: str
    before_closure: FrozenSet[str]
    after_closure: FrozenSet[str]
    lost_nodes: FrozenSet[str]
    retained_nodes: FrozenSet[str]
    newly_unfired_rules: Tuple[str, ...]


def _insert_minimal(antichain, candidate):
    """Insert into cardinality buckets without sorting/scanning equal-size sets.

    antichain is a dict[int, set[frozenset]]. A candidate is dominated iff one
    of its subsets already exists in a smaller/equal cardinality bucket.
    Supersets are removed only from larger buckets. Final ordering is deferred.
    """
    candidate = frozenset(candidate)
    size = len(candidate)
    if candidate in antichain.get(size, set()):
        return False
    for old_size in range(size):
        bucket = antichain.get(old_size)
        if bucket and any(frozenset(combo) in bucket
                          for combo in combinations(candidate, old_size)):
            return False
    for old_size, bucket in list(antichain.items()):
        if old_size > size:
            for old in tuple(bucket):
                if candidate.issubset(old):
                    bucket.remove(old)
            if not bucket:
                del antichain[old_size]
    antichain.setdefault(size, set()).add(candidate)
    return True


def _family_values(buckets):
    # Internal iteration order is immaterial; public results are sorted once.
    return tuple(item for size in sorted(buckets) for item in buckets[size])


def _ordered_family(buckets):
    values = _family_values(buckets)
    return tuple(sorted(values, key=lambda s: (len(s), tuple(sorted(s)))))


def minimal_fact_supports(kb: KnowledgeBase) -> Dict[str, Tuple[FrozenSet[str], ...]]:
    """Return all inclusion-minimal base-fact sets sufficient for each node."""
    supports = {}
    for fact in kb.facts:
        supports[fact] = {1: {frozenset({fact})}}
    rules = tuple(sorted(kb.rules, key=lambda r: r.id))
    changed = True
    while changed:
        changed = False
        for rule in rules:
            families = [supports.get(p, {}) for p in rule.premises]
            if any(not family for family in families):
                continue
            for combination in product(*(_family_values(f) for f in families)):
                candidate = frozenset().union(*combination)
                bucket = supports.setdefault(rule.conclusion, {})
                if _insert_minimal(bucket, candidate):
                    changed = True
    return {node: _ordered_family(family)
            for node, family in sorted(supports.items())}


def _first_goal(tree):
    """Return (path, goal) for the leftmost unresolved goal, iteratively."""
    stack = [(tree, None)]
    while stack:
        item, path = stack.pop()
        if item[0] == "G":
            indices = []
            while path is not None:
                path, index = path
                indices.append(index)
            indices.reverse()
            return tuple(indices), item
        children = item[4]
        for index in range(len(children) - 1, -1, -1):
            stack.append((children[index], (path, index)))
    return None, None


def _replace_path(tree, path, replacement):
    if not path:
        return replacement
    ancestors = []
    current = tree
    for index in path:
        ancestors.append((current, index))
        current = current[4][index]
    rebuilt = replacement
    for parent, index in reversed(ancestors):
        children = list(parent[4])
        children[index] = rebuilt
        rebuilt = parent[:4] + (tuple(children),)
    return rebuilt


def _to_public_tree(tree):
    """Convert the internal tuple tree to the legacy dict shape without recursion."""
    made = {}
    stack = [(tree, False)]
    while stack:
        item, visited = stack.pop()
        if item[0] == "G":
            raise AssertionError("unresolved proof goal")
        if not visited:
            stack.append((item, True))
            for child in reversed(item[4]):
                stack.append((child, False))
        else:
            node, kind, rule_id, children = item[1], item[2], item[3], item[4]
            if kind == "base_fact":
                made[id(item)] = {"node": node, "kind": kind}
            else:
                made[id(item)] = {"node": node, "kind": kind, "rule_id": rule_id,
                                  "premises": [made[id(c)] for c in children]}
    return made[id(tree)]


def enumerate_proofs(kb: KnowledgeBase, node: str,
                     max_proofs: Optional[int] = None,
                     *, max_expansions: int = 100_000,
                     max_depth: int = 10_000,
                     max_pending: int = 100_000,
                     max_tree_nodes: int = 100_000,
                     max_frontier_nodes: int = 1_000_000,
                     max_output_nodes: int = 1_000_000) -> ProofAnalysis:
    """Enumerate finite branch-acyclic proof trees using an explicit DFS stack.

    max_proofs bounds materialized results. max_expansions bounds search states;
    max_depth bounds a branch; max_pending and max_frontier_nodes bound the
    pending DFS frontier; max_tree_nodes bounds each partial tree; and
    max_output_nodes bounds the aggregate returned proof-tree nodes. Reaching a work bound returns an explicitly
    incomplete result (truncated/resource_limited), never a false completeness
    claim. The finite-proof order remains base fact then sorted rule ID.
    """
    if max_proofs is not None and (not isinstance(max_proofs, int) or isinstance(max_proofs, bool) or max_proofs < 1):
        raise ValueError("max_proofs must be a positive integer or None")
    if not isinstance(max_expansions, int) or isinstance(max_expansions, bool) or max_expansions < 1:
        raise ValueError("max_expansions must be a positive integer")
    if not isinstance(max_depth, int) or isinstance(max_depth, bool) or max_depth < 1:
        raise ValueError("max_depth must be a positive integer")
    if not isinstance(max_pending, int) or isinstance(max_pending, bool) or max_pending < 1:
        raise ValueError("max_pending must be a positive integer")
    if not isinstance(max_tree_nodes, int) or isinstance(max_tree_nodes, bool) or max_tree_nodes < 1:
        raise ValueError("max_tree_nodes must be a positive integer")
    if not isinstance(max_frontier_nodes, int) or isinstance(max_frontier_nodes, bool) or max_frontier_nodes < 1:
        raise ValueError("max_frontier_nodes must be a positive integer")
    if not isinstance(max_output_nodes, int) or isinstance(max_output_nodes, bool) or max_output_nodes < 1:
        raise ValueError("max_output_nodes must be a positive integer")

    base = analyze(kb)
    closure = base.facts | base.derivable
    if node not in base.all_nodes or node not in closure:
        return ProofAnalysis(node, (), False, (), False, 0)

    rules_by_conclusion = {}
    for rule in sorted(kb.rules, key=lambda r: r.id):
        if all(p in closure for p in rule.premises):
            rules_by_conclusion.setdefault(rule.conclusion, []).append(rule)

    # Internal tree: ("P", node, kind, rule_id, children); goal: ("G", node, branch)
    pending = [(("G", node, frozenset()), 1)]
    pending_tree_nodes = 1
    output_tree_nodes = 0
    proofs = []
    expansions = 0
    resource_limited = False
    found_extra = False
    while pending:
        if expansions >= max_expansions:
            resource_limited = True
            break
        tree, tree_nodes = pending.pop()
        pending_tree_nodes -= tree_nodes
        expansions += 1
        path, goal = _first_goal(tree)
        if goal is None:
            if max_proofs is not None and len(proofs) >= max_proofs:
                found_extra = True
                break
            if output_tree_nodes + tree_nodes > max_output_nodes:
                resource_limited = True
                break
            proofs.append(_to_public_tree(tree))
            output_tree_nodes += tree_nodes
            continue
        current, branch = goal[1], goal[2]
        if current in branch or len(branch) >= max_depth:
            if len(branch) >= max_depth and current not in branch:
                resource_limited = True
            continue
        next_branch = branch | {current}
        def alternatives_iter():
            nonlocal resource_limited
            reserved_nodes = 0
            if current in kb.facts:
                if pending_tree_nodes + reserved_nodes + tree_nodes > max_frontier_nodes:
                    resource_limited = True
                    return
                reserved_nodes += tree_nodes
                yield ("P", current, "base_fact", None, ())
            for rule in rules_by_conclusion.get(current, ()):
                added_nodes = len(rule.premises)
                if tree_nodes + added_nodes > max_tree_nodes:
                    resource_limited = True
                    return
                if pending_tree_nodes + reserved_nodes + tree_nodes + added_nodes > max_frontier_nodes:
                    resource_limited = True
                    return
                children = tuple(("G", premise, next_branch) for premise in rule.premises)
                reserved_nodes += tree_nodes + added_nodes
                yield ("P", current, "rule", rule.id, children)

        # Materialize at most the remaining frontier budget plus one sentinel.
        # This detects overflow without building a list proportional to fan-out.
        available = max_pending - len(pending)
        alternatives = list(islice(alternatives_iter(), available + 1))
        if len(alternatives) > available:
            alternatives.pop()
            resource_limited = True
        # Reverse push gives the same deterministic depth-first order.
        for alternative in reversed(alternatives):
            extra_nodes = len(alternative[4])
            new_tree_nodes = tree_nodes + extra_nodes
            pending.append((_replace_path(tree, path, alternative), new_tree_nodes))
            pending_tree_nodes += new_tree_nodes

    truncated = found_extra or resource_limited or bool(pending)
    used_root_rules = {p["rule_id"] for p in proofs if p["kind"] == "rule"}
    circular_only = (None if truncated else
                     tuple(sorted(set(base.supports.get(node, ())) - used_root_rules)))
    return ProofAnalysis(node, tuple(proofs), truncated, circular_only,
                         resource_limited, expansions)


def analyze_fact_removal(kb: KnowledgeBase, fact: str) -> FactImpact:
    """Recompute from scratch after deleting one asserted base fact."""
    if fact not in kb.facts:
        raise ValueError(f"{fact!r} is not a base fact")
    before = analyze(kb)
    modified = KnowledgeBase(kb.facts - {fact}, kb.rules)
    after = analyze(modified)
    before_closure = before.facts | before.derivable
    after_closure = after.facts | after.derivable
    old_fired = {r.id for r in kb.rules if all(p in before_closure for p in r.premises)}
    new_fired = {r.id for r in kb.rules if all(p in after_closure for p in r.premises)}
    return FactImpact(fact, frozenset(before_closure), frozenset(after_closure),
                      frozenset(before_closure - after_closure),
                      frozenset(before_closure & after_closure),
                      tuple(sorted(old_fired - new_fired)))
