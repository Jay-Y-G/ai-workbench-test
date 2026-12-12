"""V1.1.1 advanced analysis extensions; V1.0 package remains unchanged."""
from .advanced import (ProofAnalysis, FactImpact,
                       enumerate_proofs, minimal_fact_supports, analyze_fact_removal)

__version__ = "1.1.1"
__all__ = ["ProofAnalysis", "FactImpact",
           "enumerate_proofs", "minimal_fact_supports", "analyze_fact_removal"]
