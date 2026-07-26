# 🏔️ Getting Started with Evalanche

Welcome to **Evalanche** - The avalanche of rigorous LLM evaluation!

## Quick Start

### 1. Installation (Coming Soon)

```bash
# Once published to PyPI
pip install evalanche

# For development
cd ai/evalanche
pip install -e ".[dev]"
```

### 2. Your First Evaluation

The simplest way to get started:

```python
from evalanche import EvaluationKernel
import dspy

# Define your task with DSPy signature
class SentimentClassification(dspy.Signature):
    """Classify text sentiment."""
    text = dspy.InputField()
    sentiment: str = dspy.OutputField(desc="positive, negative, or neutral")

# Initialize kernel
kernel = EvaluationKernel()

# Run evaluation - system figures out the rest
results = kernel.evaluate(
    signature=SentimentClassification,
    model_a="gpt-4o",
    model_b="claude-sonnet-3.5",
    dataset="sentiment_test.jsonl"
)

# Get statistically rigorous winner
print(results.winner())
# ✅ Model B wins (p<0.001)

# See detailed breakdown
print(results.summary_table())

# Root-cause attribution
results.show_attribution()
```

## Notebook Tutorials

Explore the concepts through our notebook series:

### Phase 1: Foundation (Start Here)
- **00_research_foundation.ipynb** - Core concepts from research
- **01_dspy_typed_outputs.ipynb** - Using DSPy for typed evaluation
- **02_deterministic_validators.ipynb** - Building validators

### Phase 2: Advanced Features
- **03_json_schema_evaluation.ipynb** - Deep dive: JSON evaluation
- **04_llm_judge_basics.ipynb** - Building judges with DSPy
- **05_judge_calibration.ipynb** - Bias detection and calibration
- **06_paired_statistics.ipynb** - Statistical testing

### Phase 3: End-to-End Pipelines
- **09_end_to_end_classification.ipynb** - Full classification pipeline
- **10_end_to_end_json.ipynb** - Full JSON validation pipeline

## Core Concepts

### 1. Typed Output Spaces

Evalanche treats different output types differently:

```python
from evalanche import TaskType

# Classification task
TaskType.CLASSIFICATION  # → Uses label validator

# JSON extraction
TaskType.JSON_STRUCTURED  # → Uses schema validator

# Open-ended generation
TaskType.OPEN_ENDED  # → Goes straight to semantic scoring
```

### 2. Evaluation Ordering

Evalanche runs evaluation in optimal order:

```
1. Deterministic Validators (free, fast, unbiased)
   ↓ (only if valid)
2. Semantic Scorers (ROUGE, BERTScore, F1)
   ↓ (only if ambiguous)
3. LLM Judges (with bias detection)
   ↓ (only for disagreements)
4. Human Adjudication
```

### 3. Gated Composite Scoring

Invalid outputs get score=0, period:

```python
FinalScore = G_format × (w₁M_task + w₂M_factual + ...)

where G_format ∈ {0, 1}
```

### 4. Paired Statistical Testing

Proper A/B testing with confidence intervals:

- **McNemar test** for binary outcomes (validity, pass/fail)
- **Paired bootstrap** for continuous scores (ROUGE, F1)
- **Bradley-Terry** for multi-model ranking

### 5. Root-Cause Attribution

Know WHY models fail:

- JSON: Field-level heatmaps, missing key analysis
- Classification: Confusion matrices, calibration plots
- All: Token-level, structural attribution

## What Makes Evalanche Different?

| Feature | Other Tools | Evalanche |
|---------|-------------|-----------|
| Output types | Generic text | **Typed spaces** (JSON, labels, etc.) |
| Validation | Optional | **Deterministic validators first** |
| Statistics | Eyeball means | **Paired tests with CIs** |
| Judges | Primary scorer | **Last resort only** |
| Attribution | Aggregate scores | **Field-level root cause** |
| Bias control | Rare | **Built-in swap tests, calibration** |

## Research Foundation

Evalanche is built on comprehensive research analyzing 30+ evaluation frameworks:

- **Benchmark harnesses**: lm-eval-harness, HELM, Inspect AI
- **App-eval stacks**: Promptfoo, DeepEval, LangSmith, Langfuse
- **Pairwise systems**: Chatbot Arena, AlpacaEval, MT-Bench
- **Statistical methods**: McNemar, bootstrap, Bradley-Terry, FDR

Full research: `research/eval-system-deep-research-report.md`

## Architecture

```
Evalanche
├── User provides: Signature + Models + Dataset
├── System detects: Task type from signature
├── System asks: Missing configuration (labels, schema, etc.)
├── System builds: Evaluation pipeline
│   ├── Validators (deterministic)
│   ├── Scorers (semantic)
│   └── Judges (LLM, only if needed)
├── System runs: Paired evaluation on both models
├── System computes: Statistical tests (McNemar, bootstrap)
├── System analyzes: Root-cause attribution
└── System reports: Winner + confidence + attribution
```

## Example Use Cases

### 1. JSON Extraction

```python
class PersonExtraction(dspy.Signature):
    text = dspy.InputField()
    name: str = dspy.OutputField()
    age: int = dspy.OutputField()
    email: str = dspy.OutputField()

# Evalanche will:
# - Ask for JSON schema (or infer from signature)
# - Validate schema compliance
# - Compute field-level F1
# - Show which fields fail most often
```

### 2. Classification

```python
class TopicClassification(dspy.Signature):
    text = dspy.InputField()
    topic: str = dspy.OutputField()  # tech, sports, politics, etc.

# Evalanche will:
# - Ask for label ontology
# - Validate against ontology
# - Compute accuracy, macro-F1
# - Show confusion matrix
# - Check calibration
```

### 3. Reasoning with Canonical Answer

```python
class MathReasoning(dspy.Signature):
    question = dspy.InputField()
    reasoning: str = dspy.OutputField()
    final_answer: int = dspy.OutputField()

# Evalanche will:
# - Score final_answer deterministically (exact match)
# - Judge reasoning quality only if needed
# - Separate correctness from explanation quality
```

## Development Roadmap

### ✅ Phase 0: Foundation (Current)
- Research document
- Module structure
- Core concepts in notebooks

### 🚧 Phase 1: Core Kernel (In Progress)
- Typed output system
- Deterministic validators (JSON, classification)
- Basic statistical tests (McNemar, bootstrap)

### 📅 Phase 2: Advanced Features (Next)
- Judge lab with bias detection
- Summarization and reasoning pipelines
- Root-cause attribution module

### 📅 Phase 3: Production Ready
- Full test suite
- Documentation site
- PyPI package
- CI/CD integration

## Community & Support

- **Issues**: [GitHub Issues](https://github.com/[username]/evalanche/issues)
- **Discussions**: [GitHub Discussions](https://github.com/[username]/evalanche/discussions)
- **Documentation**: [Coming Soon]

## License

[To be determined]

---

**Built with rigor. Evaluated with confidence. 🏔️**

Start with `notebooks/00_research_foundation.ipynb` to understand the core concepts!
