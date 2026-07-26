"""
🏔️ Evalanche - The avalanche of rigorous LLM evaluation

A research-backed, statistically rigorous evaluation platform for LLMs that treats
structured outputs as structured data first, not just text.

Core Concepts:
- Typed output spaces
- Deterministic validators before judges
- Paired statistical inference by default
- Calibrated judge orchestration
- Root-cause attribution

Example:
    >>> from evalanche import EvaluationKernel
    >>> import dspy
    >>> 
    >>> class EntityExtraction(dspy.Signature):
    ...     text = dspy.InputField()
    ...     person_name: str = dspy.OutputField()
    ...     age: int = dspy.OutputField()
    >>> 
    >>> kernel = EvaluationKernel()
    >>> results = kernel.evaluate(
    ...     signature=EntityExtraction,
    ...     model_a="gpt-4o",
    ...     model_b="claude-sonnet-3.5",
    ...     dataset="examples.jsonl"
    ... )
    >>> print(results.winner())
"""

__version__ = "0.1.0"
__author__ = "Your Name"
__license__ = "MIT"

# Core exports (will be implemented)
# from .kernel import EvaluationKernel
# from .predictors import BasePredictor, PredictorRegistry
# from .validators import ValidatorResult, JSONValidator, ClassificationValidator
# from .statistics import StatisticalEngine, PairedTestResult
# from .attribution import AttributionAnalyzer
# from .results import EvaluationResults

__all__ = [
    "__version__",
    # "EvaluationKernel",
    # "BasePredictor",
    # "PredictorRegistry",
    # "ValidatorResult",
    # "JSONValidator",
    # "ClassificationValidator",
    # "StatisticalEngine",
    # "PairedTestResult",
    # "AttributionAnalyzer",
    # "EvaluationResults",
]

# Research-backed design principles
DESIGN_PRINCIPLES = {
    "typed_outputs": "Every task declares its output type before generation",
    "validators_first": "Deterministic validation before expensive judge scoring",
    "paired_inference": "Statistical rigor through paired testing",
    "calibrated_judges": "LLM judges only for ambiguous cases",
    "root_attribution": "Field-level, token-level failure analysis",
}

# The six failure modes we solve
FAILURE_MODES_SOLVED = [
    "Ecosystem fragmentation",
    "Free-form evaluation of structured outputs",
    "Unsafe trust in LLM judges",
    "Weak statistical methodology",
    "Shallow error attribution",
    "Stale public benchmarks",
]
