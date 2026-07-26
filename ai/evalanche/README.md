# 🏔️ Evalanche

**The avalanche of rigorous LLM evaluation**

> A research-backed, statistically rigorous evaluation platform for LLMs that treats structured outputs as structured data first, not just text.

## Overview

Evalanche is a next-generation LLM evaluation kernel built on academic research principles, designed to solve the three critical gaps in current evaluation tools:

1. **Ecosystem fragmentation** - Combines benchmark rigor + observability + statistical discipline
2. **Structured output blindness** - Token-domain-aware evaluation for JSON, classifications, and typed outputs
3. **Statistical weakness** - Paired statistical tests with confidence intervals by default

## Key Features

### 🎯 Typed Output Spaces
Every task declares its output type before generation and scoring: closed label set, schema-constrained object, extractive span, bounded sequence, or open-ended generation.

### ✅ Deterministic Validators First
Run mechanical checks (schema validation, label matching) before expensive judge scoring. Invalid outputs get score=0, regardless of content quality.

### 📊 Paired Statistical Inference
McNemar tests for binary outcomes, paired bootstrap for continuous metrics, Bradley-Terry for multi-model ranking. Winner decisions come with confidence intervals.

### 🔍 Root-Cause Attribution
Field-level, token-level failure analysis. Know *why* your model failed, not just that it failed.

### ⚖️ Calibrated Judge Orchestration
LLM judges only for ambiguous cases, with bias detection (position bias, verbosity bias, self-preference) built in.

## The Five Distinguishing Traits

Based on deep research into current evaluation frameworks (lm-eval-harness, HELM, Promptfoo, DeepEval, Chatbot Arena, etc.), Evalanche fills a genuine gap:

1. **Typed output spaces** - Declare structure before evaluation
2. **Deterministic validators before judges** - Free, unbiased, fast validation first
3. **Paired statistical inference by default** - Proper A/B testing, not eyeballing means
4. **Calibrated judges on ambiguous cases only** - Reduce cost and bias
5. **Root-cause attribution layer** - Localize failures to specific fields, tokens, labels

## Quick Start

```python
from evalanche import EvaluationKernel
import dspy

# Define your task with DSPy signature
class EntityExtraction(dspy.Signature):
    """Extract person name and age from text."""
    text = dspy.InputField()
    person_name: str = dspy.OutputField()
    age: int = dspy.OutputField()

# Initialize kernel
kernel = EvaluationKernel()

# Run evaluation - system figures out the rest
results = kernel.evaluate(
    signature=EntityExtraction,
    model_a="gpt-4o",
    model_b="claude-sonnet-3.5",
    dataset="examples.jsonl"
)

# Get statistically rigorous winner
print(results.winner())  # "✅ Model B wins (p<0.001)"
results.show_attribution()  # Field-level error analysis
```

## Architecture

```
Evalanche Evaluation Kernel
├── Typed Dataset Schema
├── Deterministic Validators (JSON Schema, Label Ontology)
├── Semantic Scorers (ROUGE, BERTScore, F1)
├── LLM Judge Lab (with bias detection)
├── Paired Statistics Engine (McNemar, Bootstrap, Bradley-Terry)
└── Root-Cause Attribution Module
```

## Research Foundation

This platform is built on comprehensive research analyzing 30+ evaluation frameworks and their gaps:

- **Benchmark harnesses**: lm-eval-harness, HELM, Inspect AI, OpenCompass
- **App-eval stacks**: Promptfoo, DeepEval, RAGAS, Phoenix, LangSmith, Langfuse
- **Pairwise systems**: Chatbot Arena, AlpacaEval, MT-Bench, Arena-Hard-Auto
- **Structured benchmarks**: JSONSchemaBench
- **Statistical literature**: Paired tests, bootstrap, Bradley-Terry, FDR control

Full research document: `research/eval-system-deep-research-report.md`

## Core Concepts

### Gated Composite Scoring

```
FinalScore = G_format × (w₁M_task + w₂M_factual + w₃M_constraint + w₄M_calibration + w₅M_preference)
```

Where `G_format ∈ {0,1}` prevents invalid outputs from being "rescued" by high semantic scores.

### Evaluation Flow

```
User Input → Task Type Detection → Information Gathering → 
Validator Construction → Paired Execution → 
Statistical Testing → Attribution Analysis → Results
```

### The Six Failure Modes We Solve

1. ❌ Ecosystem fragmentation → ✅ Unified kernel
2. ❌ Free-form eval of structured outputs → ✅ Token-domain-aware
3. ❌ Unsafe trust in LLM judges → ✅ Validators first, judges last
4. ❌ Weak statistical methodology → ✅ Paired tests by default
5. ❌ Shallow error attribution → ✅ Field-level root cause
6. ❌ Stale public benchmarks → ✅ User-owned datasets

## Notebooks

Explore the research and implementation through our notebook series:

- `00_research_foundation.ipynb` - Core concepts from research
- `01_dspy_typed_outputs.ipynb` - DSPy signatures for task types
- `02_deterministic_validators.ipynb` - Classification, JSON validators
- `03_json_schema_evaluation.ipynb` - Deep dive: JSON pointer analysis
- `04_llm_judge_basics.ipynb` - Building judges with DSPy
- `05_judge_calibration.ipynb` - Bias detection, swap tests
- `06_paired_statistics.ipynb` - McNemar, bootstrap, Bradley-Terry
- `07_composite_scoring.ipynb` - Gated score formulas
- `08_attribution_analysis.ipynb` - Root cause, failure taxonomy
- `09_end_to_end_classification.ipynb` - Full pipeline: classification
- `10_end_to_end_json.ipynb` - Full pipeline: JSON validation
- `11_framework_design.ipynb` - Architecture for production

## Project Status

🚧 **Early Development / Proof of Concept Phase**

We're currently building the core evaluation kernel and validating concepts through notebooks. This is research-quality software being developed in the open.

## Philosophy

> "The strongest conclusion from the current landscape is that there is no single open-source stack that cleanly solves benchmarking your own day-to-day LLM use cases while delivering statistically rigorous A-vs-B conclusions and actionable root-cause error attribution."

We believe:
- **Structure matters** - If you know the output domain, exploit it
- **Validators before judges** - Deterministic checks are free and unbiased
- **Paired testing is essential** - Both models must see the same examples
- **Attribution > Aggregation** - Know why models fail, not just that they fail
- **Research-backed rigor** - Statistics from academia, not ad-hoc scoring

## License

[To be determined]

## Citation

If you use Evalanche in your research, please cite:

```bibtex
@software{evalanche2026,
  title={Evalanche: Token-Domain-Aware LLM Evaluation Platform},
  author={[Your Name]},
  year={2026},
  url={https://github.com/[your-username]/evalanche}
}
```

---

**Built with rigor. Evaluated with confidence. 🏔️**
