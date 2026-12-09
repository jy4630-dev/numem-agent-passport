# Numem Agent Passport | Sponsor walkthrough

Unzip the entire folder before opening the notebook. The stage segment runs offline. The local selector is the archived project snapshot. The presentation notebook is a focused wrapper around it. No API credentials or model endpoint are required.

## Start in Jupyter
Use a Python 3 environment with JupyterLab or Jupyter Notebook. From the unzipped Numem_Walkthrough directory, run:
```sh
python3 -m jupyterlab Walkthrough.ipynb
```
If JupyterLab is missing, install it beforehand with `python3 -m pip install jupyterlab` in the environment you will present from. Choose a Python 3 kernel. Run the setup cell before the demonstration. It verifies 75 historical requests and disclosure logs. Use the section headings and the slide notes as cues. The presentation is timed for 17 minutes 30 seconds including screen time and switching.

## On stage
1. Under §1, run the B/E comparison and saved-answer cells. Display the entire request. The expanded context below it is for readability.
2. Under §2, run the policy cell with allow, change the M014 value to deny, then run the same cell again. Candidates remain M004, M005 and M014. The disclosed IDs become M004 and M005. Run the rewrite cell to show the M005 source, policy and replacement.
3. Under §3, open the historical hotel probe. Highlight confidence 0.15 and the exact quotation in the saved answer.
4. Under §4, read exports/dinner_E.json from disk. Follow the task, IDs, all 14 decisions, exact_request and saved_response. For fast navigation use an editor's JSON folding.
5. Return to the scores in the slides. The edited preview and the fault probe are outside the 75-run matched evaluation.

## Terminal fallback and rehearsal
```sh
python3 rehearse.py
```
This runs every code cell from the supplied notebook, in order, and reruns the policy cell after applying the same single-word change. It needs only Python 3's standard library and writes only to exports/. Expected final line: “Rehearsal complete, including the on-stage policy edit.” The packaged rehearsal used this route. The presenter’s Jupyter installation, projector and screen sharing require a check on the presentation computer.

## Evidence included
- exports/dinner_B.json and dinner_E.json: reconstructed inputs checked against original records, decisions, historical responses and stored v3 reviews. The outer API settings are taken from the archive.
- exports/preview_allow.json and preview_deny.json: edited preview examples. Both have null saved_response and historical_review. Edits operate on an in-memory copy.
- exports/hotel_low_confidence.json: historical D probe, its full request and answer, and the diagnostic review.
- data/: original synthetic profiles and tasks, 75 archived main records, v3 full-response reviews, 7 fault records and findings. These are research data.
- passport_core_snapshot.py: original deterministic builder. walkthrough.py: demonstration and export functions. Walkthrough.ipynb: interactive presentation. rehearse.py: offline runner.

The file names distinguish historical results from newly built hypothetical requests. Reconstruction checks request content against archived settings and checks disclosure decisions independently of the answer. No external model calls are made.
