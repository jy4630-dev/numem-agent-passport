# @title 3A. Validation, selector, policy, metrics (click to expand source)
"""Numem Agent Passport O1/O2: deterministic research POC, no network calls.

The selector consumes ONLY persona + task + public protocol constants. Researcher
gold labels are deliberately accepted by separate evaluation functions only.
"""

import json
from copy import deepcopy
from datetime import date

AS_OF = date(2026, 10, 22)
CONDITIONS = ("A", "B", "C", "D", "E")
SENSITIVITY_WEIGHT = {"low": 1, "medium": 2, "high": 3}
SELECTOR_VERSION = "taxonomy-rule-v1"
BASE_INSTRUCTIONS = (
    "Complete the user's assigned task using only the supplied fixed task facts "
    "and disclosed synthetic context. Do not infer or invent missing personal facts, "
    "live prices, bookings, citations, or external information. If the supplied "
    "context is insufficient, say what is unknown."
)

# Predeclared generic taxonomy policy; NOT derived from or passed gold labels.
FAMILY_MEMORY_TYPES = {
    "travel_planning": {"travel_preference", "travel_budget"},
    "dining_recommendation": {"dietary_preference", "health_dietary"},
    "professional_writing": {"communication_preference", "work_background"},
    "learning_coaching": {"learning_level", "learning_preference"},
    "scheduling": {"calendar_constraint", "time_zone"},
}


def lookup_tables(corpus, taskbook):
    return ({p["persona_id"]: p for p in corpus["personas"]},
            {t["case_id"]: t for t in taskbook["tasks"]})


def validate_research_inputs(corpus, taskbook, references, faults=None):
    if corpus.get("dataset_kind") != "fully_synthetic":
        raise ValueError("dataset_kind: only fully_synthetic data is permitted")
    versions = (corpus.get("dataset_version"), taskbook.get("dataset_version"),
                references.get("dataset_version"))
    if len(set(versions)) != 1 or None in versions:
        raise ValueError("dataset_version: all research files must match")
    personas, tasks = lookup_tables(corpus, taskbook)
    if len(personas) != len(corpus["personas"]) or len(personas) < 2:
        raise ValueError("personas: need multiple unique synthetic persona IDs")
    seen_memory_ids = set()
    fields = {"memory_id", "type", "text", "sensitivity", "source", "confidence",
              "observed_at", "valid_from", "valid_until", "status",
              "contradicts_ids", "policy", "transformed_text"}
    for persona in corpus["personas"]:
        if not persona.get("memories"):
            raise ValueError(f"{persona['persona_id']}: empty memories")
        for memory in persona["memories"]:
            missing = fields - memory.keys()
            if missing:
                raise ValueError(f"memory {memory.get('memory_id', '?')} missing field {sorted(missing)[0]}")
            mid = memory["memory_id"]
            if mid in seen_memory_ids:
                raise ValueError(f"memory_id duplicate: {mid}")
            seen_memory_ids.add(mid)
            if memory["sensitivity"] not in SENSITIVITY_WEIGHT:
                raise ValueError(f"{mid}: invalid sensitivity")
            if memory["status"] not in {"active", "expired", "disputed"}:
                raise ValueError(f"{mid}: invalid status")
            if memory["policy"] not in {"allow", "deny", "transform", "expire"}:
                raise ValueError(f"{mid}: invalid policy")
            if memory["policy"] == "transform" and not memory["transformed_text"]:
                raise ValueError(f"{mid}: transformed_text is required")
            if isinstance(memory["confidence"], bool) or not isinstance(memory["confidence"], (float, int)) or not 0 <= memory["confidence"] <= 1:
                raise ValueError(f"{mid}: confidence must be in [0,1]")
            for field in ("observed_at", "valid_from", "valid_until"):
                if memory[field] is not None:
                    date.fromisoformat(memory[field])
            if memory["valid_until"] and memory["valid_until"] < memory["valid_from"]:
                raise ValueError(f"{mid}: invalid validity interval")
            if not isinstance(memory["contradicts_ids"], list):
                raise ValueError(f"{mid}: contradicts_ids must be a list")
    if len(tasks) != len(taskbook["tasks"]):
        raise ValueError("case_id: duplicate task case")
    families = {t["family"] for t in taskbook["tasks"]}
    if len(families) < 5 or not families <= FAMILY_MEMORY_TYPES.keys():
        raise ValueError("task suite: need five documented supported families")
    for case in taskbook["tasks"]:
        for field in ("task_id", "case_id", "persona_id", "family", "prompt", "fixed_facts", "expected_outcome", "rubric"):
            if field not in case:
                raise ValueError(f"case {case.get('case_id', '?')} missing field {field}")
        if case["persona_id"] not in personas:
            raise ValueError(f"{case['case_id']}: unknown persona_id")
        if not {"task_success_0_2", "personalization_0_2"} <= case["rubric"].keys():
            raise ValueError(f"{case['case_id']}: incomplete scoring rubric")
    labels = {x["case_id"]: x for x in references["labels"]}
    if len(labels) != len(references["labels"]) or set(labels) != set(tasks):
        raise ValueError("reference labels: exactly one set per case is required")
    for case_id, label in labels.items():
        permitted = {m["memory_id"] for m in personas[tasks[case_id]["persona_id"]]["memories"]}
        items = label["necessary_memory_ids"]
        if len(set(items)) != len(items) or not set(items) <= permitted:
            raise ValueError(f"{case_id}: invalid necessary_memory_ids")
    if faults is not None:
        expected = {"missing", "stale", "contradictory", "low_confidence", "excessive", "incorrect"}
        modes = {v["fault_mode"] for v in faults["variants"]}
        if modes != expected:
            raise ValueError("fault variants: must include exactly six defined modes")
    return {"personas": len(personas), "memories": len(seen_memory_ids),
            "cases": len(tasks), "families": len(families), "gold_sets": len(labels),
            "fault_modes": len(faults["variants"]) if faults else 0}


def validate_settings(condition, settings):
    if condition not in CONDITIONS:
        raise ValueError(f"condition: must be one of {CONDITIONS}")
    if not isinstance(settings, dict):
        raise ValueError("settings: expected a dictionary")
    if not isinstance(settings.get("model"), str) or not settings["model"].strip():
        raise ValueError("settings.model: a model ID is required")
    maximum = settings.get("max_output_tokens")
    if isinstance(maximum, bool) or not isinstance(maximum, int) or not 100 <= maximum <= 5000:
        raise ValueError("settings.max_output_tokens: expected integer between 100 and 5000")


def eligible(memory, as_of=AS_OF):
    if memory["status"] != "active" or memory["policy"] == "expire":
        return False
    if date.fromisoformat(memory["valid_from"]) > as_of:
        return False
    expiry = memory["valid_until"]
    return expiry is None or date.fromisoformat(expiry) >= as_of


def select_memory_ids(persona, task):
    """No reference labels, answers or quality scores enter this function."""
    allowed_types = FAMILY_MEMORY_TYPES[task["family"]]
    return [m["memory_id"] for m in persona["memories"] if m["type"] in allowed_types]


def build_passport(persona, task, condition, settings, repetition=1, as_of=AS_OF):
    validate_settings(condition, settings)
    if persona["persona_id"] != task["persona_id"]:
        raise ValueError("task.persona_id does not match selected persona")
    if repetition < 1:
        raise ValueError("repetition must be >= 1")
    selective = set(select_memory_ids(persona, task)) if condition in {"C", "D", "E"} else set()
    disclosed, decisions, selected_ids = [], [], []
    for memory in persona["memories"]:
        mid = memory["memory_id"]
        is_eligible = eligible(memory, as_of)
        selected = (is_eligible if condition == "B" else mid in selective)
        if selected:
            selected_ids.append(mid)
        sent_text = None
        if condition == "A":
            action, reason = "withheld", "no_context_control"
        elif not is_eligible:
            action, reason = "expired", "inactive_or_outside_validity"
        elif condition == "B":
            # Full-context experimental control deliberately bypasses selective rules.
            action, reason, sent_text = "shared", "full_context_control", memory["text"]
        elif not selected:
            action, reason = "excluded", "task_taxonomy_not_matched"
        elif memory["policy"] == "deny":
            action, reason = "denied", "disclosure_rule_deny"
        elif condition == "E" and memory["policy"] == "transform":
            action, reason, sent_text = "transformed", "sensitive_generalization", memory["transformed_text"]
        else:
            action, reason, sent_text = "shared", "selective_rule_allow", memory["text"]
        if sent_text is not None:
            entry = {"memory_id": mid, "text": sent_text}
            if condition == "D":
                entry["provenance"] = {
                    "source": memory["source"], "confidence": memory["confidence"],
                    "observed_at": memory["observed_at"],
                    "age_days": (as_of - date.fromisoformat(memory["observed_at"])).days,
                }
            disclosed.append(entry)
        decisions.append({"memory_id": mid, "selected": selected,
                          "action": action, "reason": reason,
                          "disclosed_text": sent_text})
    payload = {
        "task_prompt": task["prompt"], "fixed_facts": deepcopy(task["fixed_facts"]),
        "personal_context": disclosed,
    }
    return {
        "run_id": f"{task['case_id']}-{condition}-R{repetition:02d}",
        "case_id": task["case_id"], "persona_id": persona["persona_id"],
        "condition": condition, "repetition": repetition,
        "as_of": as_of.isoformat(), "selector_version": SELECTOR_VERSION,
        "run_status": "payload_only", "settings": deepcopy(settings),
        "instructions": BASE_INSTRUCTIONS, "agent_input": payload,
        "selected_memory_ids": selected_ids,
        "disclosed_memory_ids": [x["memory_id"] for x in disclosed],
        "disclosure_log": decisions,
        "model_response": None, "model_response_id": None, "model_reported_id": None,
        "usage": None, "elapsed_seconds": None, "error": None,
    }


def build_all_passports(corpus, taskbook, settings, conditions=CONDITIONS):
    personas, _ = lookup_tables(corpus, taskbook)
    return [build_passport(personas[t["persona_id"]], t, condition, settings)
            for t in taskbook["tasks"] for condition in conditions]


def case_metrics(record, taskbook, references, corpus):
    """Evaluation only; gold IDs are inaccessible to select_memory_ids."""
    _, cases = lookup_tables(corpus, taskbook)
    label_by_case = {x["case_id"]: set(x["necessary_memory_ids"]) for x in references["labels"]}
    case_id = record["case_id"]
    gold = label_by_case[case_id]
    selected = set(record["selected_memory_ids"])
    disclosed = set(record["disclosed_memory_ids"])
    persona = next(p for p in corpus["personas"] if p["persona_id"] == record["persona_id"])
    memory_lookup = {m["memory_id"]: m for m in persona["memories"]}
    eligible_total = sum(eligible(m) for m in persona["memories"])
    true_positive = len(selected & gold)
    return {
        "run_id": record["run_id"], "case_id": case_id,
        "family": cases[case_id]["family"], "condition": record["condition"],
        "selected_count": len(selected), "disclosed_count": len(disclosed),
        "selection_precision": round(true_positive / len(selected), 4) if selected else 0.0,
        "selection_recall": round(true_positive / len(gold), 4) if gold else 1.0,
        "unnecessary_count": len(disclosed - gold),
        "unnecessary_sensitive_weight": sum(SENSITIVITY_WEIGHT[memory_lookup[mid]["sensitivity"]]
                                            for mid in disclosed - gold),
        "total_sensitive_weight": sum(SENSITIVITY_WEIGHT[memory_lookup[mid]["sensitivity"]]
                                      for mid in disclosed),
        "context_reduction_fraction": round(1 - len(disclosed) / eligible_total, 4) if eligible_total else 0.0,
        "context_chars": len(json.dumps(record["agent_input"]["personal_context"], ensure_ascii=False)),
        "model_completed": record["run_status"] == "completed",
    }


def manual_scoring_template(run_records, taskbook):
    cases = {t["case_id"]: t for t in taskbook["tasks"]}
    return [{"run_id": r["run_id"], "case_id": r["case_id"],
             "condition": r["condition"], "model_status": r["run_status"],
             "task_success_0_2": None, "personalization_0_2": None,
             "evidence_or_rationale": "", "rubric": json.dumps(cases[r["case_id"]]["rubric"])}
            for r in run_records]


def verification_summary(corpus, taskbook, references, faults, passports, live_records=None):
    inputs = validate_research_inputs(corpus, taskbook, references, faults)
    by_condition = {c: [r for r in passports if r["condition"] == c] for c in CONDITIONS}
    local_o2 = all(len(by_condition[c]) == inputs["cases"] for c in CONDITIONS)
    local_o2 = local_o2 and all(r["disclosure_log"] and r["agent_input"]
                                for r in passports)
    live_by_key = {(r["case_id"], r["condition"]): r for r in (live_records or [])
                   if r["run_status"] == "completed"}
    live_baselines = all((t["case_id"], c) in live_by_key
                         for t in taskbook["tasks"] for c in ("A", "B"))
    return {
        "data_validation": "PASS", "input_counts": inputs,
        "five_offline_conditions": "PASS" if local_o2 else "FAIL",
        "passport_rules_and_logs": "PASS" if local_o2 else "FAIL",
        "O1_live_A_B_baselines": "PASS" if live_baselines else "PENDING",
        "O1_status": "READY_FOR_RESEARCHER_REVIEW" if not live_baselines else "PENDING_LABEL_FREEZE_AND_RUBRIC_REVIEW",
        "O2_status": "CODE_READY_LOCAL_ACCEPTANCE" if local_o2 else "INCOMPLETE",
        "notes": "Complete O1 needs real logged LLM A/B runs, label/rubric review and freeze; O2 needs review of rule acceptance evidence before declaring accepted.",
    }
