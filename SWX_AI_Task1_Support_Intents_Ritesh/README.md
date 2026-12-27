# Support Knowledge Assistant (Simulated) — Task 1: Define Support Intents & Test Cases

**Intern:** Ritesh Kumar Singh (`SWX-2026-010836`)  
**Program:** Swynex Technologies — Artificial Intelligence Internship (Curriculum V2)  
**Institution:** Technocrats Institute of Technology, Bhopal (B.Tech CSE — Data Science)  
**Date:** December 27, 2026  

---

## 1. Overview & Workflow (Original → Output)
This project defines support intents, expected answers, routing policies, and strict abstention rules for a simulated **Support Knowledge Assistant** using only the supplied synthetic dataset (`practice-data.csv` / `mock-input.json`, 24 records, 5 fields).

**Workflow:**
1. Preserved original supplied inputs untouched (`practice-data.csv`, `mock-input.json`).
2. Built `support_intent_classifier.py` with documented developer notes and deterministic validation logic.
3. Generated the required **Intent Matrix** (`intent_matrix.csv`).
4. Ran 6 validation test cases covering normal, routing, abstention, empty/missing input, privacy constraint violation, and full 24-record regression (`validation_results.csv` + `test_run_log.txt`).

---

## 2. Files Included
| File | Role |
| :--- | :--- |
| `practice-data.csv` | Original supplied synthetic dataset (24 records, read-only) |
| `mock-input.json` | Original supplied JSON mirror (24 records, read-only) |
| `support_intent_classifier.py` | Python script building the intent matrix & running validation tests |
| `intent_matrix.csv` | **Primary Deliverable** — grouped intents, answers, routing & abstention rules |
| `validation_results.csv` | Expected vs. observed validation results with evidence (6 test cases) |
| `test_run_log.txt` | Timestamped console execution log serving as reproducible evidence |
| `README.md` | Project documentation, assumptions, decisions, and limitations |

---

## 3. Assumptions & Decisions
- **Synthetic Data Only:** All 24 supplied records and 2 extra edge-case test inputs (`SYNTH-EMPTY-01`, `SYNTH-PRIV-01`) are synthetic. No real customer records, passwords, or API keys are used.
- **Strict Abstention First:** Privacy-violating queries (e.g., asking for another user's record) are checked *before* general intent rules to prevent accidental data leaks.
- **No Silent Replacement:** Empty or whitespace-only inputs are caught explicitly as `missing_input` and trigger a safe abstention prompt rather than silent defaulting.
- **Human-in-the-Loop Billing:** Invoice/billing questions are routed to human billing support rather than answered with fabricated amounts.

---

## 4. Limitations
- The supplied dataset repeats 3 clean canonical templates across 24 rows without typos, slang, or multi-intent queries.
- A rule-based baseline was chosen for transparency and reproducibility in Task 1; a production assistant would require semantic embeddings, intent confidence thresholds, and real-world adversarial testing.

---

## 5. How to Reproduce
```bash
python3 support_intent_classifier.py
```
No external paid APIs or third-party dependencies are required (Python 3 standard library only).

---

## 6. Submission Checklist Verification
- [x] Intent matrix present (`intent_matrix.csv`)
- [x] Working files open cleanly; inputs and outputs are clearly separated
- [x] README documents tools, steps, assumptions, and limitations
- [x] At least 3 validation cases with expected result, observed result, and evidence (6 included)
- [x] No credentials, API keys, or real personal/customer data
