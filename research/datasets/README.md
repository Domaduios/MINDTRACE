# MINDTRACE Dataset & Knowledge Base

This directory contains MINDTRACE's reproducible synthetic benchmark dataset and domain semantic knowledge base.

## Files
- `knowledge_base.json`: Domain semantic rules and priors with public-standard references (OSHA, MITRE ATT&CK, Cognitive Load Theory).
- `synthetic_benchmark_dataset.json`: Synthetic ground-truth scenarios for attention distractor filtering and Critic replanning.
- `preprocess_and_validate.py`: Schema validation script.

## Reproducible Validation
```powershell
backend\.venv\Scripts\python.exe research\datasets\preprocess_and_validate.py
```

## Licensing & Ethical Boundaries
All scenario records are 100% synthetic. No copyrighted or private external datasets are redistributed.
