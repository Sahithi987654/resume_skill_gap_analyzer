# Resume Gap Auditor

An evidence-backed resume skill gap analyzer built on a hybrid **deterministic Python + semantic AI** architecture. It compares any PDF, DOCX, or TXT resume against a job description or target role and outputs a transparent 0–100 weighted match score, verbatim evidence quotes, and priority-ranked skill gaps.

> **Live MCP Agent Skill:** Available free on [Agensi.io](https://agensi.io) *(replace with your direct listing URL)* for Claude, Cursor, and other MCP-compatible agents.

---

## Why Hybrid?

Pure LLM resume reviewers invent arbitrary percentages and blur the line between required and optional skills. Resume Gap Auditor separates what code does best from what AI does best:

1. **Privacy-First Extraction:** Parses PDF, DOCX, and TXT resumes locally and redacts emails, phone numbers, and URLs before analysis.
2. **Deterministic ESCO Taxonomy Matching:** Uses a fast word-trie matcher backed by the European Commission ESCO taxonomy with alias resolution, implied-skill edges (e.g., `PostgreSQL → SQL`), section-aware JD parsing, and `"OR"`-clause handling (so matching `PyTorch` in *"PyTorch or TensorFlow"* is not penalized).
3. **Evidence-Backed Semantic Review:** Evaluates conceptual responsibilities and unlisted tools against verbatim resume quotes—via local ONNX embeddings (`fastembed`) in standalone mode, or via the host LLM in Agensi MCP agent mode.
4. **Weighted Gap Scoring:** Scores **Mandatory (2.0×)**, **Standard (1.0×)**, and **Preferred (0.75×)** requirements separately, with guardrails preventing full credit when explicit hard skills are missing.

---

## Project Structure

```text
.
├── cli.py                          # Standalone CLI entrypoint (analyze, prepare, score)
├── pipeline/
│   ├── full_resume_extractor.py    # PDF/DOCX/TXT extraction + PII redaction
│   ├── text_cleaner.py             # Symbol-preserving normalization (C++, C#, .NET, CI/CD)
│   ├── jd_extractor.py             # Section-aware JD requirement parser
│   ├── taxonomy.py                 # Fast trie-based ESCO skill & fuzzy role matcher
│   ├── semantic_matcher.py         # Lazy ONNX semantic matcher (fastembed)
│   └── skill_engine.py             # Hybrid orchestration & weighted scoring
├── data/
│   ├── skills.json                 # Generated ESCO + custom override skill dictionary
│   ├── roles.json                  # Generated ESCO occupation-to-skill mappings
│   └── custom_overrides.json       # Modern tech aliases & disambiguation rules
├── scripts/
│   ├── build_esco_taxonomy.py      # Converts official ESCO CSVs into data/*.json
│   └── build_agensi_package.py     # Builds compact, zlib-compressed Agensi MCP skill ZIP
├── tests/
│   └── test_skill_engine.py        # Unit tests
├── requirements.txt                # Core dependencies (~15 MB)
└── requirements-local.txt          # Optional local ONNX semantic dependencies
```

---

## Installation

**Python 3.9+** required.

```bash
# Core install (exact taxonomy + agent/two-step mode)
pip install -r requirements.txt

# Optional: enable standalone local semantic matching (ONNX, no PyTorch)
pip install -r requirements-local.txt
```

---

## CLI Usage

### 1. One-shot analysis with local ONNX semantic matching
```bash
python cli.py analyze --resume path/to/resume.pdf --jd-file path/to/jd.txt --mode local
```

### 2. Fast zero-ML taxonomy analysis against a target role
```bash
python cli.py analyze --resume path/to/resume.pdf --role "Machine Learning Engineer" --mode exact
```

### 3. Two-step pipeline (for external LLMs or MCP agents)
```bash
# Stage 1: Extract resume & run deterministic matching
python cli.py prepare --resume path/to/resume.pdf --jd-file path/to/jd.txt --out prepared.json

# Stage 2: Score deterministic matches + external semantic_matches.json
python cli.py score --prepared prepared.json --semantic semantic.json --out report.json
```

All commands emit strict JSON to `stdout` and errors to `stderr`. Pass `--no-redact` to disable automatic PII scrubbing.

---

## Rebuilding the ESCO Taxonomy & Agensi Package

If you update `data/custom_overrides.json` or download a newer [ESCO CSV dataset](https://esco.ec.europa.eu/en/use-esco/download) (`skills_en.csv`, `occupations_en.csv`, `occupationSkillRelations_en.csv` inside `esco_raw/`):

```bash
# 1. Regenerate data/skills.json and data/roles.json
python scripts/build_esco_taxonomy.py --esco-dir ./esco_raw --out-dir ./data

# 2. Build the compact Agensi MCP upload ZIP (zlib-compressed embedded taxonomy)
python scripts/build_agensi_package.py \
  --agensi-dir ../agensi_resume \
  --data-dir ./data \
  --out ./dist/resume_skill_gap_analyzer_agensi.zip
```

---

## Running Tests

```bash
python -m pytest -v
```

---

## Limitations

* Works on text-based PDF, DOCX, and TXT files (scanned image-only PDFs are detected and rejected rather than returning empty scores).
* Measures explicit and conceptual skill evidence coverage rather than years of seniority or hiring probability.
