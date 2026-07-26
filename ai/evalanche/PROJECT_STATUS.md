# 🏔️ Evalanche Project Status

**Created**: June 3, 2026  
**Status**: Foundation Phase - Research → Code Translation

---

## What We've Built

### ✅ Project Foundation (Complete)

1. **Module Structure**
   ```
   ai/evalanche/
   ├── evalanche/          # Core package
   │   ├── predictors/     # Predictor registry & base classes
   │   ├── validators/     # Deterministic validators
   │   ├── statistics/     # Statistical testing engine
   │   ├── attribution/    # Root-cause analysis
   │   └── judges/         # LLM judge orchestration
   ├── notebooks/          # Tutorial notebooks
   ├── tests/              # Test suite
   ├── examples/           # Example datasets & configs
   └── docs/               # Documentation
   ```

2. **Documentation**
   - `README.md` - Main project overview with branding
   - `GETTING_STARTED.md` - Quick start guide
   - `pyproject.toml` - Package configuration
   - `PROJECT_STATUS.md` - This file

3. **First Notebook: Research Foundation**
   - `00_research_foundation.ipynb` - Translates research concepts to code
   - Covers: Six failure modes, typed outputs, evaluation ordering, gated scoring, paired statistics, attribution

---

## Research Foundation

Based on comprehensive analysis of 30+ evaluation frameworks:

### The Gap We're Filling

**Current landscape is fragmented:**
- Benchmark harnesses (lm-eval-harness, HELM) - standardized but not for user data
- App-eval stacks (Promptfoo, DeepEval, LangSmith) - good UX but weak statistics
- Pairwise systems (Chatbot Arena, AlpacaEval) - strong ranking but not for domain data

**Evalanche combines all three for user-owned datasets with statistical rigor.**

### Five Distinguishing Traits

1. **Typed output spaces** - Declare structure before evaluation
2. **Deterministic validators first** - Free, fast, unbiased checks
3. **Paired statistical inference** - McNemar, bootstrap, Bradley-Terry
4. **Calibrated judges on ambiguous cases** - Bias detection built in
5. **Root-cause attribution** - Field-level, token-level failure analysis

---

## Architecture Design

### User Flow

```python
# 1. User provides minimal info
kernel = EvaluationKernel()
results = kernel.evaluate(
    signature=MyTaskSignature,  # DSPy signature
    model_a="gpt-4o",
    model_b="claude-sonnet-3.5",
    dataset="examples.jsonl"
)

# 2. System intelligently asks for missing info
#    - "What are the valid class labels?"
#    - "Do you have a JSON schema?"
#    - "What's your primary metric?"

# 3. System builds evaluation pipeline
#    - Detects task type from signature
#    - Selects validators, scorers, judges
#    - Configures statistical tests

# 4. System runs paired evaluation
#    - Both models see same examples
#    - Deterministic validators first
#    - Semantic scorers second
#    - LLM judges last (only if needed)

# 5. System computes statistics
#    - McNemar for binary outcomes
#    - Paired bootstrap for continuous
#    - Confidence intervals, p-values

# 6. System provides results
#    - Winner decision with confidence
#    - Detailed metric breakdown
#    - Root-cause attribution
```

### Evaluation Stack

```
Layer 1: Deterministic Validators
├─ Cost: $0 (free)
├─ Latency: ~1ms
├─ Bias: None
└─ Use: Always first for structured tasks

Layer 2: Semantic Scorers
├─ Cost: $0.0001-0.001
├─ Latency: ~50-200ms
├─ Bias: Low
└─ Use: If validation passes

Layer 3: LLM Judges
├─ Cost: $0.01-0.10
├─ Latency: ~500-2000ms
├─ Bias: High (if not controlled)
└─ Use: Only for ambiguous cases

Layer 4: Human Adjudication
├─ Cost: $1-10
├─ Latency: ~minutes-hours
├─ Bias: Medium
└─ Use: Final arbiter for disagreements
```

### Gated Composite Score

```
FinalScore = G_format × (w₁M_task + w₂M_factual + w₃M_constraint + w₄M_calibration + w₅M_preference)

where G_format ∈ {0, 1}
```

**Key insight**: Invalid outputs get score=0, regardless of content quality.

---

## Next Steps - Notebook Development

### Phase 1: Proof of Concept (Weeks 1-2)

**Goal**: Demonstrate core concepts with working code

#### Week 1: Typed Outputs & Validators
- [x] `01_dspy_typed_outputs.ipynb` ✅
  - DSPy Signature basics
  - Typed fields (str, int, list, etc.)
  - Decorator-based task type declaration (@evalanche.classification, @evalanche.json_extraction, etc.)
  - StrategyBuilder combining signature metadata + DSPy module info

- [x] `02_deterministic_validators.ipynb` ✅
  - JSON Schema validator implementation
  - Classification label validator
  - Speed comparison: validator (~1ms) vs judge (~1000ms)
  - Show that 70%+ of tasks can be scored deterministically
  - ValidatorFactory and FieldAttributionAnalyzer

#### Week 2: JSON Deep Dive
- [x] `03_json_schema_evaluation.ipynb` ✅
  - JSON Pointer-level analysis
  - Required key recall, leaf F1, type correctness
  - Schema heatmap visualization
  - Field-level attribution (the differentiator!)
  - Complete JSONEvaluationPipeline with gated scoring

### Phase 2: Judge Safety & Statistics (Weeks 3-4)

#### Week 3: LLM Judges
- [x] `04_llm_judge_basics.ipynb` ✅
  - Building judges with DSPy ChainOfThought
  - Structured judge signatures with reasoning & confidence
  - Judge vs validator comparison
  - JudgeDecisionMaker for intelligent routing
  - HybridEvaluator demonstrating cost savings

- [x] `05_judge_calibration.ipynb` ✅
  - Position bias detection (A/B vs B/A swap tests)
  - Verbosity bias testing (length-score correlation)
  - Judge consistency testing (repetition with variance)
  - Calibration on human reference sets
  - Bias mitigation strategies (swap-and-average, multi-judge ensemble)
  - DSPy optimization guidance (BootstrapFewShot, MIPRO)

#### Week 4: Statistical Rigor
- [x] `06_paired_statistics.ipynb` ✅
  - McNemar test implementation with contingency tables
  - Paired bootstrap for continuous metrics with confidence intervals
  - Bradley-Terry ranking for multi-model tournaments
  - Sample size planning and power analysis
  - Multiple testing correction (Bonferroni, Benjamini-Hochberg FDR)

- [x] `07_composite_scoring.ipynb` ✅
  - Gated score implementation with validity gates
  - Multi-metric weighted aggregation
  - Task-specific scoring configurations
  - Weight tuning strategies (equal, priority-based, correlation-based)
  - Multi-objective evaluation and Pareto frontiers

### Phase 3: End-to-End Pipelines (Weeks 5-6)

- [x] `08_attribution_analysis.ipynb` ✅
  - Example-level failure tracking
  - Field-level attribution for JSON with error rates
  - Confusion matrices for classification
  - Root-cause taxonomy and categorization
  - Actionable recommendations from error patterns

- [x] `09_end_to_end_classification.ipynb` ✅
  - Complete classification pipeline (task → predictions → validation → metrics → stats → attribution → report)
  - DSPy signature with decorator integration
  - Deterministic validation and metrics calculation
  - McNemar statistical testing
  - Confusion matrix analysis
  - Comprehensive evaluation report with insights

- [x] `10_end_to_end_json.ipynb` ✅
  - Complete JSON extraction pipeline with invoice example
  - Multi-level validation (parse → schema → types)
  - Field-level metrics (required recall, leaf F1, type correctness)
  - Gated composite scoring
  - Paired bootstrap statistical testing
  - Field-level attribution and error analysis
  - Production-ready JSON evaluation patterns

- [x] `11_framework_design.ipynb` ✅
  - Core architecture and design principles
  - Integration patterns (Phoenix, Langfuse, MLflow)
  - CI/CD workflows (regression tests, nightly benchmarks, deployment gates)
  - Extension points (custom validators, metrics, tests, reporters)
  - Comparison to existing tools (Promptfoo, DeepEval, lm-eval-harness)
  - Production deployment checklist

---

## Implementation Strategy

### Build vs Integrate

**Build (Core Differentiators):**
- ✅ Structured scoring kernel
- ✅ Paired inference engine
- ✅ Judge calibration lab
- ✅ Root-cause attribution

**Integrate (Existing Tools):**
- Tracing: Phoenix, Langfuse, TruLens, MLflow
- Human annotation: Label Studio
- Constrained decoding: Outlines, Guidance
- Benchmark imports: lm-eval-harness, HELM adapters

### Technology Stack

**Core:**
- DSPy: Structured prediction and judge building
- jsonschema: JSON Schema validation
- scipy/statsmodels: Statistical testing
- pandas: Data handling
- pydantic: Type safety

**Optional:**
- rouge-score, bert-score: Semantic scoring
- sentence-transformers: Embeddings
- openai/anthropic: LLM providers
- plotly: Visualizations

---

## Success Metrics

### Week 1-2 Success:
- [ ] Demonstrate deterministic validation is 1000x faster than judges
- [ ] Show 70%+ of classification/JSON tasks need no judge
- [ ] Build field-level attribution that other tools lack

### Week 3-4 Success:
- [ ] Detect position bias in standard judge prompts
- [ ] Implement statistically rigorous paired tests
- [ ] Show DSPy optimization improves judge consistency

### Week 5-6 Success:
- [ ] Complete end-to-end pipeline for classification + JSON
- [ ] Compare to existing tool (Promptfoo/DeepEval)
- [ ] Demonstrate superior statistical conclusions + attribution

---

## Research Citation

Full research document: `/home/vsuman-ontic/Documents/personal_doc_backup/github personal/research/eval-system-deep-research-report.md`

Key findings:
- Pages 7-11: Typed output spaces and structured prediction
- Pages 55-69: Six failure modes in current practice
- Pages 71-113: Statistical design (McNemar, bootstrap, Bradley-Terry)
- Pages 114-132: Platform architecture and attribution
- Pages 133-155: Build vs integrate decisions

---

## Team & Contributions

**Created by**: [Your Name]  
**Based on**: Comprehensive research of 30+ evaluation frameworks  
**Status**: Open for contributions after Phase 1 proof of concept

---

## License

[To be determined]

---

**Built with rigor. Evaluated with confidence. 🏔️**

**Current Progress**: 12/12 notebooks complete! 🎉 All phases complete!

**Status**: ✅ Proof of Concept Complete - Ready for Implementation Phase

Next action: Implement core Python package (`evalanche/`)
