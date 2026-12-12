import random
import unittest
from knowledge_engine import KnowledgeBase, Rule, analyze
from knowledge_engine_v11 import enumerate_proofs, minimal_fact_supports, analyze_fact_removal


def closure(facts, rules):
    known = set(facts)
    while True:
        add = {r.conclusion for r in rules if all(p in known for p in r.premises)} - known
        if not add:
            return known
        known.update(add)


def brute_supports(kb):
    result = {}
    facts = sorted(kb.facts)
    for mask in range(1 << len(facts)):
        subset = frozenset(facts[i] for i in range(len(facts)) if mask & (1 << i))
        for node in closure(subset, kb.rules):
            result.setdefault(node, []).append(subset)
    return {n: tuple(sorted((s for s in fam if not any(t < s for t in fam)),
                            key=lambda s: (len(s), tuple(sorted(s)))))
            for n, fam in result.items()}


def validate_tree(root):
    stack = [(root, frozenset())]
    while stack:
        item, branch = stack.pop()
        node = item['node']
        assert node not in branch
        if item['kind'] == 'rule':
            next_branch = branch | {node}
            for child in item['premises']:
                stack.append((child, next_branch))


class HardeningTests(unittest.TestCase):
    def test_deep_chain_no_recursion_error(self):
        n = 1500
        kb = KnowledgeBase(frozenset({'N0'}), tuple(
            Rule(f'r{i:04d}', (f'N{i}',), f'N{i+1}') for i in range(n)))
        result = enumerate_proofs(kb, f'N{n}', max_proofs=1)
        self.assertEqual(len(result.proofs), 1)
        self.assertFalse(result.truncated)
        validate_tree(result.proofs[0])

    def test_exponential_family_stops_after_requested_plus_one(self):
        depth = 14
        rules = []
        for i in range(1, depth + 1):
            rules.extend((Rule(f'r{i:02d}a', (f'X{i-1}',), f'X{i}'),
                          Rule(f'r{i:02d}b', (f'X{i-1}',), f'X{i}')))
        kb = KnowledgeBase(frozenset({'X0'}), tuple(rules))
        result = enumerate_proofs(kb, f'X{depth}', max_proofs=1)
        self.assertEqual(len(result.proofs), 1)
        self.assertTrue(result.truncated)
        self.assertFalse(result.resource_limited)
        self.assertLessEqual(result.expansions, 100)

    def test_expansion_depth_and_frontier_budgets_are_explicit(self):
        kb = KnowledgeBase(frozenset({'A'}), tuple(
            Rule(f'r{i:03d}', ('A',), 'X') for i in range(50)))
        limited = enumerate_proofs(kb, 'X', max_proofs=100,
                                   max_expansions=1)
        self.assertTrue(limited.truncated)
        self.assertTrue(limited.resource_limited)
        self.assertIsNone(limited.circular_only_support_rules)
        frontier = enumerate_proofs(kb, 'X', max_proofs=100,
                                    max_pending=3)
        self.assertTrue(frontier.truncated)
        self.assertTrue(frontier.resource_limited)

    def test_frontier_and_output_node_budgets_are_global(self):
        kb = KnowledgeBase(frozenset({'A'}), (Rule('r', ('A',), 'B'),))
        frontier = enumerate_proofs(kb, 'B', max_frontier_nodes=1)
        self.assertEqual(frontier.proofs, ())
        self.assertTrue(frontier.resource_limited)
        self.assertTrue(frontier.truncated)
        output = enumerate_proofs(kb, 'B', max_output_nodes=1)
        self.assertEqual(output.proofs, ())
        self.assertTrue(output.resource_limited)
        self.assertTrue(output.truncated)

    def test_tree_node_budget_caps_wide_rule_expansion(self):
        premises = tuple(f'F{i}' for i in range(20))
        kb = KnowledgeBase(frozenset(premises),
                           (Rule('wide', premises, 'TARGET'),))
        result = enumerate_proofs(kb, 'TARGET', max_tree_nodes=10)
        self.assertEqual(result.proofs, ())
        self.assertTrue(result.truncated)
        self.assertTrue(result.resource_limited)
        self.assertIsNone(result.circular_only_support_rules)

    def test_depth_budget_is_not_silently_reported_complete(self):
        kb = KnowledgeBase(frozenset({'N0'}), tuple(
            Rule(f'r{i:02d}', (f'N{i}',), f'N{i+1}') for i in range(12)))
        result = enumerate_proofs(kb, 'N12', max_depth=5)
        self.assertTrue(result.truncated)
        self.assertTrue(result.resource_limited)
        self.assertIsNone(result.circular_only_support_rules)

    def test_random_supports_against_powerset_oracle(self):
        rng = random.Random(20261212)
        for case in range(120):
            facts = {f'F{i}' for i in range(rng.randint(1, 5))}
            nodes = sorted(facts | {f'N{i}' for i in range(rng.randint(1, 5))})
            rules = []
            for j in range(rng.randint(1, 9)):
                premises = tuple(rng.sample(nodes, rng.randint(1, min(2, len(nodes)))))
                rules.append(Rule(f'r{case}_{j}', premises, rng.choice(nodes)))
            kb = KnowledgeBase(frozenset(facts), tuple(rules))
            self.assertEqual(minimal_fact_supports(kb), brute_supports(kb))

    def test_removal_randomized_against_independent_closure(self):
        rng = random.Random(20261213)
        for case in range(100):
            facts = {f'F{i}' for i in range(rng.randint(1, 5))}
            nodes = sorted(facts | {f'N{i}' for i in range(rng.randint(1, 5))})
            rules = [Rule(f'r{case}_{j}', tuple(rng.sample(nodes, 1)), rng.choice(nodes))
                     for j in range(rng.randint(1, 8))]
            kb = KnowledgeBase(frozenset(facts), tuple(rules))
            for fact in facts:
                impact = analyze_fact_removal(kb, fact)
                expected_before = closure(facts, rules)
                expected_after = closure(facts - {fact}, rules)
                self.assertEqual(impact.before_closure, expected_before)
                self.assertEqual(impact.after_closure, expected_after)
                self.assertEqual(impact.lost_nodes, expected_before - expected_after)


    def test_random_proof_counts_against_independent_recursive_oracle(self):
        rng = random.Random(20261214)
        for case in range(100):
            facts = {f'F{i}' for i in range(rng.randint(1, 3))}
            nodes = sorted(facts | {f'N{i}' for i in range(rng.randint(1, 4))})
            rules = []
            for j in range(rng.randint(1, 7)):
                premises = tuple(rng.sample(nodes, rng.randint(1, min(2, len(nodes)))))
                rules.append(Rule(f'p{case}_{j}', premises, rng.choice(nodes)))
            kb = KnowledgeBase(frozenset(facts), tuple(rules))
            model = analyze(kb).facts | analyze(kb).derivable
            by_conclusion = {}
            for rule in rules:
                if all(p in model for p in rule.premises):
                    by_conclusion.setdefault(rule.conclusion, []).append(rule)

            def count(node, branch):
                if node in branch:
                    return 0
                total = 1 if node in facts else 0
                next_branch = branch | {node}
                for rule in by_conclusion.get(node, ()):
                    ways = 1
                    for premise in rule.premises:
                        ways *= count(premise, next_branch)
                    total += ways
                return total

            for target in model:
                result = enumerate_proofs(kb, target)
                self.assertFalse(result.truncated)
                self.assertEqual(len(result.proofs), count(target, frozenset()))
                for proof in result.proofs:
                    validate_tree(proof)

    def test_support_antichain_4096_incomparable_sets(self):
        rules = []
        facts = {'S0'}
        previous = 'S0'
        for i in range(12):
            left, right, choice, target = f'L{i}', f'R{i}', f'C{i}', f'S{i+1}'
            facts.update((left, right))
            rules.extend((Rule(f'l{i}', (left,), choice),
                          Rule(f'r{i}', (right,), choice),
                          Rule(f'join{i}', (previous, choice), target)))
            previous = target
        kb = KnowledgeBase(frozenset(facts), tuple(rules))
        supports = minimal_fact_supports(kb)
        self.assertEqual(len(supports[previous]), 4096)
        self.assertTrue(all(len(s) == 13 for s in supports[previous]))


if __name__ == '__main__':
    unittest.main()
