# V1.1 advanced API (maintained in V1.1.1)

Install the project from its root with `python -m pip install .`, then import `knowledge_engine_v11`. The package exposes `enumerate_proofs`, `minimal_fact_supports`, and `analyze_fact_removal`.

Proof enumeration is iterative (no Python recursion over proof depth) and accepts explicit `max_proofs`, `max_expansions`, `max_depth`, `max_pending`, `max_tree_nodes`, `max_frontier_nodes`, and `max_output_nodes` budgets. If a work budget is reached, the result is marked incomplete with `truncated=True` and `resource_limited=True`.

The support algorithm maintains inclusion-minimal families in cardinality-indexed antichain buckets and sorts only the final result. It preserves the original inclusion-minimal semantics; it does not replace them with minimum-cardinality supports.
