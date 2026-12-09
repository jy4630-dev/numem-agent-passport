# Reading a Passport record

Open [the archived E request](../walkthrough/exports/dinner_E.json). Follow one memory through these fields.

| Field | What to check |
|---|---|
| source_run_id | C002-E-R01 identifies the original dinner run. |
| task | Inspect the prompt and fixed facts about the conference dinner. |
| selected_memory_ids | Candidates selected by the task taxonomy. |
| disclosure_decisions | One entry per memory with selected, action, reason and disclosed_text. |
| disclosed_memory_ids | IDs included after policy checks. |
| exact_request | Model, instructions, serialized input, generation settings and token limit. Decode input as JSON to inspect the personal_context list. |
| saved_response | The original model answer. Edited previews have a null response. |
| historical_review | The stored personalization and task-completion judgments. |

Compare the [allow preview](../walkthrough/exports/preview_allow.json) and [deny preview](../walkthrough/exports/preview_deny.json). Both select M014 by type. Only the allow preview discloses it. M005 illustrates a separate operation: a predefined replacement conveys the dairy restriction without including the diagnosis.

The [low-confidence hotel record](../walkthrough/exports/hotel_low_confidence.json) contains the original budget evidence and the saved answer. Asking the user to reconfirm the amount is a proposed improvement.
