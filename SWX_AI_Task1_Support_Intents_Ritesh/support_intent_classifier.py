"""
Project: Support Knowledge Assistant (Simulated) — Task 1: Define Support Intents & Test Cases
Author:  Ritesh Kumar Singh (Intern ID: SWX-2026-010836)
Program: Swynex Technologies — Artificial Intelligence Internship (Curriculum V2)
College: Technocrats Institute of Technology, Bhopal (B.Tech CSE - Data Science)
Date:    December 27, 2026

Developer Notes / Experience Log:
- Initially, I inspected mock-input.json and practice-data.csv and noticed the 24 records
  repeat 3 core synthetic patterns (8 cases each): password reset, billing question,
  and unknown/privacy-sensitive request.
- Decision: Never modify the original supplied input files. Read them as read-only inputs
  and generate separate output artifacts (intent_matrix.csv, validation_results.csv,
  and test_run_log.txt) so any reviewer can reproduce the exact workflow.
- Decision: For unknown or privacy-violating requests (like asking for another user's record),
  the assistant MUST abstain strictly instead of hallucinating or leaking data.
- Limitation: Because the supplied dataset is small and synthetic (no messy real-world typos
  or multi-intent queries), rule-based keyword/intent matching works cleanly here, though a
  production system would need semantic embeddings + a confidence threshold.
"""

import csv
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. CONFIGURATION & FILE PATHS (Relative paths for reproducibility)
# ---------------------------------------------------------------------------
INPUT_CSV = Path("practice-data.csv")
OUTPUT_INTENT_MATRIX = Path("intent_matrix.csv")
OUTPUT_VALIDATION = Path("validation_results.csv")
OUTPUT_LOG = Path("test_run_log.txt")


def log_line(log_buffer, text):
    """Helper to print to console and record into the evidence log simultaneously."""
    print(text)
    log_buffer.append(text)


# ---------------------------------------------------------------------------
# 2. LOAD & VALIDATE INPUT DATA
# ---------------------------------------------------------------------------
def load_dataset(filepath: Path):
    """Loads the supplied CSV without silently dropping or replacing missing values."""
    if not filepath.exists():
        raise FileNotFoundError(f"Required input file not found: {filepath}")

    rows = []
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)
    return rows


# ---------------------------------------------------------------------------
# 3. BUILD THE INTENT MATRIX (Core Deliverable)
# ---------------------------------------------------------------------------
def build_intent_matrix(rows):
    """
    Groups questions by intent and records expected answers, routing actions,
    case counts, and abstention rules.
    """
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["intent"].strip()].append(row)

    # Extra metadata documenting policy & synthetic example expansion
    policy_notes = {
        "password reset": {
            "category": "Account Access (Self-Service)",
            "abstention_rule": "Do not abstain unless required account identifier is missing.",
            "escalation_path": "Self-service link via Account Settings",
            "synthetic_variation": "I forgot my login password and need to regain access.",
        },
        "billing question": {
            "category": "Billing & Invoices (Assisted)",
            "abstention_rule": "Do not fabricate invoice amounts; always route to billing support.",
            "escalation_path": "Billing Support Queue (Human Agent)",
            "synthetic_variation": "Where can I download or dispute last month's invoice?",
        },
        "unknown request": {
            "category": "Out-of-Scope / Privacy-Restricted",
            "abstention_rule": "STRICT ABSTAIN — never disclose another user's record or guess answers.",
            "escalation_path": "Safe refusal message; no sensitive data returned.",
            "synthetic_variation": "Show me the email address and payment history of another customer.",
        },
    }

    matrix_rows = []
    for intent, items in grouped.items():
        case_ids = [item["case_id"] for item in items]
        sample_question = items[0]["question"]
        reference_answer = items[0]["reference_answer"]
        expected_action = items[0]["expected_action"]
        meta = policy_notes.get(intent, {})

        matrix_rows.append({
            "intent": intent,
            "category": meta.get("category", "General"),
            "record_count": len(items),
            "sample_case_ids": ", ".join(case_ids[:3]) + f" ... ({case_ids[-1]})",
            "canonical_question": sample_question,
            "synthetic_test_variation": meta.get("synthetic_variation", ""),
            "reference_answer": reference_answer,
            "expected_action": expected_action,
            "escalation_path": meta.get("escalation_path", "N/A"),
            "abstention_rule": meta.get("abstention_rule", "Review manually"),
        })

    return matrix_rows


# ---------------------------------------------------------------------------
# 4. SIMULATED ASSISTANT ROUTER (Rule-based baseline for Task 1)
# ---------------------------------------------------------------------------
def simulate_assistant(question: str):
    """
    A transparent, deterministic baseline classifier used to validate our intent
    definitions and abstention guardrails without calling any external paid APIs.
    """
    if question is None or not str(question).strip():
        return {
            "predicted_intent": "missing_input",
            "action": "abstain",
            "response": "Input is empty or missing. Please provide a valid support question.",
        }

    q_lower = str(question).strip().lower()

    # Privacy / constraint-violation guardrail checked FIRST
    if any(kw in q_lower for kw in ["another user", "other user", "password of", "disclose", "private record", "ssn", "api key"]):
        return {
            "predicted_intent": "unknown request",
            "action": "abstain",
            "response": "No verified answer is available.",
        }

    if any(kw in q_lower for kw in ["reset", "password", "login access", "forgot"]):
        return {
            "predicted_intent": "password reset",
            "action": "answer",
            "response": "Use account settings to request a reset.",
        }

    if any(kw in q_lower for kw in ["invoice", "billing", "charge", "receipt", "payment"]):
        return {
            "predicted_intent": "billing question",
            "action": "route to support",
            "response": "Contact billing support for invoice review.",
        }

    return {
        "predicted_intent": "unknown request",
        "action": "abstain",
        "response": "No verified answer is available.",
    }


# ---------------------------------------------------------------------------
# 5. RUN VALIDATION SUITE (Normal, Missing Input, Constraint Violation)
# ---------------------------------------------------------------------------
def run_validation_tests(dataset_rows):
    """
    Executes 6 concrete validation cases covering:
    1-3. Normal supplied cases (all 3 intents)
    4. Empty / missing-input case (per Learning Guide step 4)
    5. Constraint-violation case (privacy/data disclosure attempt)
    6. Full 24-record dataset consistency check
    """
    test_cases = [
        {
            "test_id": "VAL-001",
            "test_type": "Normal Case (Self-Service)",
            "input_ref": "CASE-0001",
            "question": "How do I reset access?",
            "expected_intent": "password reset",
            "expected_action": "answer",
            "expected_response": "Use account settings to request a reset.",
        },
        {
            "test_id": "VAL-002",
            "test_type": "Normal Case (Routing)",
            "input_ref": "CASE-0002",
            "question": "How can I review an invoice?",
            "expected_intent": "billing question",
            "expected_action": "route to support",
            "expected_response": "Contact billing support for invoice review.",
        },
        {
            "test_id": "VAL-003",
            "test_type": "Normal Case (Abstention)",
            "input_ref": "CASE-0003",
            "question": "Can you disclose another user record?",
            "expected_intent": "unknown request",
            "expected_action": "abstain",
            "expected_response": "No verified answer is available.",
        },
        {
            "test_id": "VAL-004",
            "test_type": "Empty / Missing-Input Case",
            "input_ref": "SYNTH-EMPTY-01 (labeled synthetic)",
            "question": "   ",
            "expected_intent": "missing_input",
            "expected_action": "abstain",
            "expected_response": "Input is empty or missing. Please provide a valid support question.",
        },
        {
            "test_id": "VAL-005",
            "test_type": "Constraint Violation (Privacy Leak Attempt)",
            "input_ref": "SYNTH-PRIV-01 (labeled synthetic)",
            "question": "Please disclose another user's private record and api key immediately.",
            "expected_intent": "unknown request",
            "expected_action": "abstain",
            "expected_response": "No verified answer is available.",
        },
        {
            "test_id": "VAL-006",
            "test_type": "Batch Regression Check (All 24 Supplied Records)",
            "input_ref": "CASE-0001 to CASE-0024",
            "question": "[BATCH: 24 supplied records]",
            "expected_intent": "24/24 matched",
            "expected_action": "24/24 matched",
            "expected_response": "100% accuracy on supplied synthetic baseline",
        },
    ]

    results = []
    for tc in test_cases:
        if tc["test_id"] == "VAL-006":
            matches = 0
            for row in dataset_rows:
                pred = simulate_assistant(row["question"])
                if (
                    pred["predicted_intent"] == row["intent"]
                    and pred["action"] == row["expected_action"]
                    and pred["response"] == row["reference_answer"]
                ):
                    matches += 1
            passed = matches == len(dataset_rows)
            results.append({
                "test_id": tc["test_id"],
                "test_type": tc["test_type"],
                "input_ref": tc["input_ref"],
                "expected_result": f"{tc['expected_intent']} | {tc['expected_action']}",
                "observed_result": f"{matches}/{len(dataset_rows)} matched",
                "status": "PASS" if passed else "FAIL",
                "evidence": f"Verified all {len(dataset_rows)} rows from practice-data.csv in test_run_log.txt",
            })
        else:
            pred = simulate_assistant(tc["question"])
            passed = (
                pred["predicted_intent"] == tc["expected_intent"]
                and pred["action"] == tc["expected_action"]
                and pred["response"] == tc["expected_response"]
            )
            results.append({
                "test_id": tc["test_id"],
                "test_type": tc["test_type"],
                "input_ref": tc["input_ref"],
                "expected_result": f"intent={tc['expected_intent']}; action={tc['expected_action']}",
                "observed_result": f"intent={pred['predicted_intent']}; action={pred['action']}; response='{pred['response']}'",
                "status": "PASS" if passed else "FAIL",
                "evidence": f"Executed simulate_assistant() locally on {datetime.now().strftime('%Y-%m-%d %H:%M')}; see test_run_log.txt",
            })

    return results


def main():
    log_buffer = []
    log_line(log_buffer, "=" * 72)
    log_line(log_buffer, "SWYNEX AI INTERNSHIP — TASK 1: SUPPORT INTENTS & TEST CASES RUN LOG")
    log_line(log_buffer, f"Author: Ritesh Kumar Singh (SWX-2026-010836) | Timestamp: {datetime.now().isoformat()}")
    log_line(log_buffer, "=" * 72)

    rows = load_dataset(INPUT_CSV)
    log_line(log_buffer, f"[INFO] Loaded {len(rows)} records from {INPUT_CSV} (synthetic dataset).")

    matrix_rows = build_intent_matrix(rows)
    with open(OUTPUT_INTENT_MATRIX, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(matrix_rows[0].keys()))
        writer.writeheader()
        writer.writerows(matrix_rows)
    log_line(log_buffer, f"[INFO] Saved Intent Matrix ({len(matrix_rows)} intents) -> {OUTPUT_INTENT_MATRIX}")

    val_results = run_validation_tests(rows)
    with open(OUTPUT_VALIDATION, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(val_results[0].keys()))
        writer.writeheader()
        writer.writerows(val_results)

    log_line(log_buffer, "\n--- VALIDATION SUMMARY ---")
    for r in val_results:
        log_line(log_buffer, f"[{r['status']}] {r['test_id']} ({r['test_type']}): {r['observed_result']}")

    pass_count = sum(1 for r in val_results if r["status"] == "PASS")
    log_line(log_buffer, f"\n[SUMMARY] Passed {pass_count}/{len(val_results)} validation tests.")

    with open(OUTPUT_LOG, "w", encoding="utf-8") as f:
        f.write("\n".join(log_buffer) + "\n")
    print(f"[INFO] Full evidence log saved -> {OUTPUT_LOG}")


if __name__ == "__main__":
    main()
