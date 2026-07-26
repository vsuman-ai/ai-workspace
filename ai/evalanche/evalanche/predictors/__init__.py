"""
Predictor registry and base classes.

Predictors orchestrate the evaluation flow:
1. Deterministic validation (always run first)
2. Semantic scoring (run second)
3. Judge scoring (run last, only if needed)
"""

__all__ = []
