# Steps to follow — session 36

Run every command from `servicedesk-copilot/` with the environment activated. See [setup](../../docs/SETUP.md).

1. Verify session 35 is complete. Read your previous evidence and preserve its passing checks.
2. Read the session content and inspect the reference source before editing. State what result would falsify the proposed improvement.
3. Define answer and ticket-summary rubrics.
4. Hand-label 30 examples without judge output.
5. Run judge with schema.
6. Compute agreement and confusion table.
7. Review disagreements.
8. Prefer exact checks where possible.
9. Run the reference experiment:

**macOS (Terminal)**
```bash
python sessions/36-llm-as-a-judge/reference.py
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py sessions/36-llm-as-a-judge/reference.py
```

10. Perform the deliberate failure exercise in the session README. Record the observed failure and the corrective change in `evidence.md`.
11. Validate `Agreement report against 85 percent starting target, with model, rubric version and uncertainty`. The reference experiment alone is insufficient for any live-system requirement.
12. Run regression checks:

**macOS (Terminal)**
```bash
python -m pytest --basetemp=.work/pytest
ruff check .
ruff format --check .
```

**Windows (PowerShell)**
```powershell
$py = if (Test-Path '.\.venv\Scripts\python.exe') { '.\.venv\Scripts\python.exe' } else { 'python' }
& $py -m pytest --basetemp=.work/pytest
& $py -m ruff check .
& $py -m ruff format --check .
```

13. Complete the evidence template, review the diff and commit only this increment and its reviewed evidence. Do not commit `.env`, runtime databases or tokens.
14. Continue to session 37 without replacing the repository. Consult [integration steps](../../docs/INTEGRATION_STEPS.md) at module boundaries.
