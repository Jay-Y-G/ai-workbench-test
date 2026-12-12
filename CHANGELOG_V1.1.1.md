# V1.1.1 change log

This is a defect-fix release only; no new knowledge semantics or product features are introduced.

- Replaced recursive proof-tree enumeration with explicit-stack traversal and iterative tree materialization.
- Made proof limits effective across returned proofs, search expansions, branch depth, and pending frontier size. Resource-limited results are explicitly marked incomplete.
- Avoided eagerly materializing all child proof combinations; the exponential 16,384-proof regression stops after 18 search expansions when one proof is requested.
- Reworked minimal-support antichain insertion into cardinality buckets, avoiding repeated full-family sorting and equal-cardinality scans while preserving inclusion-minimal semantics.
- Added the V1.1 API to the standard wheel and aligned project/package/version metadata at 1.1.1.
- Added regression tests for deep chains, proof explosion, work limits, randomized support/removal/proof oracles, and a 4,096-member minimal-support antichain.
- Preserved the original V1.0 and V1.1 release archives and independent validators.
