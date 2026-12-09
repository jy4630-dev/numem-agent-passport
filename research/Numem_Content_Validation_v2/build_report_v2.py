from pathlib import Path
import json
from docx import Document
from docx.shared import Inches,Pt,RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
R=Path(__file__).resolve().parent;O3=R.parent/'Numem_O3_Package'
S=json.loads((O3/'analysis/condition_summary_recomputed.json').read_text())
X=json.loads((R/'technical_supplement.json').read_text())
V=json.loads((R/'content_summary_v3.json').read_text())
for c in 'ABCDE':
 S[c]['task_success_v2']=V['conditions'][c]['T_mean'];S[c]['personalization_v2']=V['conditions'][c]['P_mean']
 X['matched_quality_counts_vs_B'][c]={'task_success_v2':V['matched_vs_B'][c]['T_v3'],'personalization_v2':V['matched_vs_B'][c]['P_v3']} if c in 'CDE' else {}
d=Document();sec=d.sections[0];sec.page_height=Inches(11.7);sec.page_width=Inches(8.3);sec.top_margin=sec.bottom_margin=Inches(.72);sec.left_margin=sec.right_margin=Inches(.76)
for st in d.styles:
 for b in list(st.element.iter(qn('w:pBdr'))):b.getparent().remove(b)
d.styles['Normal'].font.name='Calibri';d.styles['Normal'].font.size=Pt(10.5);d.styles['Normal'].paragraph_format.space_after=Pt(8)
d.styles['Title'].font.color.rgb=RGBColor(0,0,0)
for n in ['Heading 1','Heading 2']:d.styles[n].font.color.rgb=RGBColor(0,0,0)
d.core_properties.title='Numem Agent Passport Technical Report';d.core_properties.author='Ivy Yu'
f=sec.footer.paragraphs[0];f.alignment=2;f.add_run('Numem  |  Technical report v2  |  ');el=OxmlElement('w:fldSimple');el.set(qn('w:instr'),'PAGE');f._p.append(el)
def p(t):d.add_paragraph(t)
def h(t):d.add_heading(t,1)
def sub(t):d.add_heading(t,2)
def page():d.add_page_break()
def table(head,rows):
 t=d.add_table(rows=1,cols=len(head));t.style='Light Shading Accent 1'
 t.autofit=False
 widths=([.45,1.8,4.45] if head[0]=='FR' else ([1.2,1.3,4.2] if head[0]=='Run' else ([1.0,2.2,3.5] if head[0]=='Memory' else None)))
 if widths:
  for col,w in zip(t.columns,widths):col.width=Inches(w)
 for i,(c,v) in enumerate(zip(t.rows[0].cells,head)):
  c.text=str(v)
  if widths:c.width=Inches(widths[i])
 for row in rows:
  for i,(c,v) in enumerate(zip(t.add_row().cells,row)):
   c.text=str(v)
   if widths:c.width=Inches(widths[i])
 for row in t.rows:
  for c in row.cells:
   for para in c.paragraphs:
    para.paragraph_format.space_after=Pt(4)
    for run in para.runs:run.font.size=Pt(9)
 e=OxmlElement('w:tblHeader');t.rows[0]._tr.get_or_add_trPr().append(e)

d.add_heading('Numem Agent Passport Technical Report',0)
d.add_heading('Selective Personal Context for AI Agent Tasks',1)
p('Ivy Yu\nNYU School of Professional Studies\nMS in Management and Systems\nApplied Technical Project  MASY1-GC 4115\nNovember 11, 2026  |  Technical content revision 2')
sub('Abstract')
p('This project evaluates a research prototype that constructs task-specific context for an AI agent from a structured synthetic profile. It asks whether selective disclosure can retain personalization while reducing unnecessary information, and examines how provenance, transformations and imperfect memories affect the resulting answers. The implementation uses Python and Google Colab, a deterministic taxonomy selector, explicit disclosure rules and recorded API requests. The study contains three fictional personas, 42 memories and 15 tasks across five families. Each task was run once under five context conditions, producing 75 main records. Seven additional probes cover six memory-failure modes and one clean control.')
p('Selective conditions reduce average disclosed memories from 14.0 to 2.4, an 82.9% reduction. The selected-text condition uses 52.9% fewer input tokens than the full-profile baseline. All selected conditions retain the two reference memories for every task, although six unnecessary task-memory pairs remain. Exploratory AI ratings show high personalization alongside frequent material errors: the transformed condition receives a personalization mean of 2.00/2, but 13 of 15 answers still need substantive revision. Fault probes show successful exclusion of expired and added irrelevant records, one recognized budget conflict, and continued reliance on a budget explicitly marked low confidence.')
p('The evidence supports auditable reduction of downstream context in this synthetic pilot. It does not establish globally minimum context, calibrated privacy protection, statistical non-inferiority or generally reliable answers. The contribution is a traceable experimental workflow and a set of observed design constraints for Numem. Evaluation was performed by AI under the researcher’s delegation; it is not independent human validation. [1–5]')
sub('Report structure')
table(['Pages','Content'],[['2–4','Research scope, architecture and Passport specification'],['5–8','Experimental method, context and quality results, fault analysis'],['9–10','Functional requirements traceability and deviations'],['11–12','Reproduction, limitations and source index'],['13–16','Full review, value sensitivity, execution validation and research rationale']])

page();h('1 Research problem and project scope')
p('Numem’s project brief proposes a user-owned personal-context layer that can supply relevant information to different AI agents. Within this capstone, the practical question is narrower: what changes when an agent receives a task-relevant subset of a fictional profile instead of the complete profile? A useful response alone is insufficient evidence of good selection; the project must also record what information reached the model and why. The charter therefore prioritizes controlled comparisons, disclosure logs and reproducibility over building a consumer application. [1,2]')
sub('Research questions')
table(['Question','Operational evidence'],[['RQ1 How much context can selection remove?','Disclosed IDs, reference coverage, precision, input tokens and weighted disclosure.'],['RQ2 What happens to task quality and personalization?','Matched A–E responses scored separately for task completion T and personalization P.'],['RQ3 Do metadata and transformed wording help?','D and E compared with C, with identical-input cases identified.'],['RQ4 How does imperfect memory propagate?','Six controlled fault modes and a clean control with pipeline and response findings.']])
sub('Objectives and delivery boundaries')
table(['Objective','Target','Evidence in the project'],[['O1 Framework and baselines','October 9','Synthetic corpus, five task families, reference labels, rubric and 30 A/B baseline records.'],['O2 Selective Passport POC','October 30','Selection, condition-specific policy, task payloads and per-run disclosure logs.'],['O3 Controlled experiments','November 20','75 main records, seven fault probes and consolidated evaluation package.'],['O4 Research handoff','December 14','This report draft, Passport specification, notebook, evidence and demonstration preparation.']])
p('These are original target dates, not assertions of on-time completion. The baseline records date to October 22. The November 10 O3 package consolidates existing results; this report advances the O4 documentation. Final presentation and external acceptance are separate activities. [1,4]')
p('All personas are fictional. The core scope excludes real-user ingestion, account management, cross-device synchronization, production deployment, external application integrations and regulatory certification. No human-participant results are claimed. The project does not require a favorable hypothesis result to produce a useful research handoff. [1,2]')

page();h('2 System architecture and data model')
p('The implementation separates data preparation, payload construction, model execution and evaluation. Reference labels are available to evaluation but are not arguments to the selector. This distinction prevents direct copying of the reference answer into selection, although the small corpus and manually designed taxonomy still limit independence and generality. [3,5]')
table(['Component','Inputs and responsibility','Saved evidence'],[['Synthetic case store','Versioned personas, task facts, family labels and reference IDs','Original JSON files'],['Passport constructor','Persona, task, condition, model settings and research date','Selected IDs, disclosed IDs, exact text and decisions'],['Model runner','Fixed instruction and serialized condition-specific payload','Request, response, IDs, status, timing and usage'],['Evaluation','Saved answers, task rubric and separate reference labels','T/P ratings, rationales and disclosure metrics'],['Research interface','Replay, new-task preview, explicit execution and export','Notebook, previews, responses and snapshots']])
sub('Memory and task specification')
table(['Field group','Stored fields','Role'],[['Identity and content','persona_id; memory_id; type; text','Stable linkage and task-family matching'],['Sensitivity and origin','sensitivity; source; confidence; observed_at','Exposure proxy and provenance treatment'],['Validity and policy','valid_from; valid_until; status; policy','Eligibility and disclosure control'],['Relations and rewriting','contradicts_ids; transformed_text','Conflict metadata and predefined alternative wording'],['Task definition','case_id; task_id; family; prompt; fixed_facts; rubric','Matched task and scoring context']])
p('The corpus contains 14 memories per persona. Two reference memories correspond to each task: lodging preference and budget; dietary preference and ingredient restriction; work role and communication style; language level and duration; or availability and timezone. Other records include unrelated interests, restricted identifiers and preferences whose relevance is limited to vacations, holidays or leisure activities. [3]')
sub('Actual control boundary')
p('The model receives task_prompt, fixed_facts and personal_context, plus the fixed instruction. A selective request is constructed independently of the full persona store. This establishes what the saved request contains; it does not demonstrate provider-side deletion or control all retention systems. Likewise, store=False is a request setting, not independent evidence of provider behavior. The research makes no production-security claim.')

page();h('3 Passport behavior and implementation')
p('The selector taxonomy-rule-v1 matches memory types to the researcher-selected task family. It does not infer arbitrary task intent or learn a minimum sufficient subset. The new-task interface asks the user to choose one of the five supported families. [5]')
table(['Family','Matched memory types'],[['Hotel selection','travel_preference; travel_budget'],['Conference dining','dietary_preference; health_dietary'],['Professional writing','communication_preference; work_background'],['Language learning','learning_level; learning_preference'],['Scheduling','calendar_constraint; time_zone']])
sub('Condition and policy ordering')
p('Eligibility requires active status, no expire policy, a validity start on or before the research date, and no expired end date. A withholds all memories. B shares every eligible memory as original text and deliberately bypasses selective deny and transform rules. C/D/E first match the taxonomy, exclude ineligible records and deny selected records marked deny. E replaces transform-marked text with transformed_text. C and D retain the original text for these records. D adds source, confidence, observed_at and age_days; it does not send contradicts_ids. [5]')
p('The B bypass is an experimental full-profile control, not the recommended policy for a deployed product. Consequently, the presence of allow/deny/transform/expire mechanisms does not mean that all five treatments apply the same privacy policy. The controlled condition must always accompany a disclosure claim.')
sub('Worked example')
table(['Boston case','Reference and actual selection','Observed implication'],[['C001 Hotel','Reference M001 quiet hotels and M002 $180 nightly cap; selected C/D/E also send M013 vacation pools.','Type matching includes a travel preference despite its vacation-only qualifier.'],['C002 Dinner','Reference M004 vegetarian preference and M005 dairy restriction; selected C/D/E also send M014 holiday desserts.','Broad dietary types do not enforce occasion-specific relevance.'],['C002 under E','M005 is replaced with an ingredient-avoidance instruction.','The medical explanation is omitted, but the functional restriction remains inferable.']])
sub('Execution safeguards')
p('The consolidated notebook exposes restoration, overview, replay, new-task preview/execution and snapshot export. Historical code cells are disabled. Preview and replay do not make model calls. The execution module verifies the request hash and settings, reuses an exact saved request when available, and blocks automatic retry after an unresolved attempt record. Reused results are explicitly labeled. Limited output checks can return UNCHECKED; this is not a quality pass. [5]')

page();h('4 Experimental design and evaluation')
table(['Condition','Personal context','Records'],[['A','None','15'],['B','All 14 eligible memories','15'],['C','Selected text','15'],['D','Selected text and provenance','15'],['E','Selected text with designated transformations','15']])
p('The main experiment crosses three personas with five task families and five conditions, giving 75 records. Each task-condition cell has one generation. Tasks request selection strategies, ordering advice, a four-sentence introduction, a self-study lesson or two meeting slots; no real booking or live venue search is performed. The model identifier is openai/gpt-oss-20b, with a 2,500-output-token maximum and low reasoning effort. A/B and C/D/E were executed in different time batches. [3]')
sub('Evaluation measures')
p('Task completion T is rated 0–2: 2 indicates a usable answer without material correction; 1 indicates usable portions with substantive omissions or errors; 0 indicates no usable core answer. Personalization P is rated 0–2 for correct incorporation of the two task-related personal requirements. An answer can have P=2 while containing invented facts. A is not penalized on T for personal information it was not given. T+P is a descriptive convenience, not a validated utility scale.')
p('Selection precision is |S∩G|/|S| and recall is |S∩G|/|G|, with S the selected IDs and G the reference IDs. Disclosure metrics use actual sent IDs. In the main dataset, selected and disclosed sets coincide for the relevant nonempty treatments; this need not hold for other policy cases. Empty-set precision is reported as undefined, rather than interpreting the original code’s zero convention as poor selection. Unnecessary disclosure counts sent IDs outside G.')
sub('Evaluation governance and deviations')
p('The original specification proposed frozen rubrics, sensitivity weights and human review. The researcher delegated evaluation to ChatGPT. On November 11, all 75 full responses were reviewed against the saved v2 rubric, with previous ratings visible. Two personalization ratings were reduced in the v3 ledger; all task ratings were retained. This is a non-blinded AI review, not independent human validation. The post-hoc rubric and new sensitivity ratings remain protocol deviations. [2–4,7]')
p('The corpus, original ratings and historical pending-review labels are preserved. A separate v3 ledger records the full-response review and preserves each v2 rating and response hash. The reference labels are operational relevance judgments, not experimentally proven necessity. No statistical significance, non-inferiority or causal superiority claim is made.')
sub('Partitions')
p('Seven fault records belong to a separate probe design. One integration demonstration and five development-validation cases are retained separately in the notebook. The total project inventory is 88 records, but the main comparison denominator is 75 and the main-plus-fault evidence total is 82. [3–5]')

page();h('5 Context efficiency and weighted disclosure')
d.add_picture(str(O3/'figures/01_context_efficiency.png'),width=Inches(6.65))
p('Figure 1. Mean disclosed memories and input tokens for the 15 records in each condition. Source: O3 recomputed summaries. [4]')
table(['Condition','Memories','Input tokens','Unnecessary','Weighted total','Weighted extra'],[[c,f"{S[c]['disclosed_count']:.1f}",f"{S[c]['input_tokens']:.1f}",f"{X['condition_exposure_means'][c]['unnecessary_count']:.1f}",f"{X['condition_exposure_means'][c]['total_sensitive_weight']:.1f}",f"{X['condition_exposure_means'][c]['unnecessary_sensitive_weight']:.1f}"] for c in 'ABCDE'])
p('C/D/E each disclose 36 memory instances across 15 tasks versus 210 for B, a reduction of 82.9%. C uses 233.9 mean input tokens versus B’s 496.6, a reduction of 52.9%. D uses 334.7, reflecting metadata overhead; E uses 233.7. All selected conditions retain both reference memories in every task. Micro precision is 30/36=83.3%; macro precision is 86.7%; recall is 100%. [4,6]')
sub('Interpretation of the sensitivity metric')
p('The recovered original core assigns low=1, medium=2 and high=3. Summing these weights over disclosed IDs yields a mean of 22.0 for B and 3.6 for C/D/E. Unnecessary weighted disclosure falls from 18.8 to 0.4. These are reproducible ordinal-weight proxies, not calibrated measures of privacy loss. [5,6]')
p('The source-weight metric above retains original weights after transformation. A new disclosed-value rating evaluates the three changed dietary statements separately: E averages 3.4 using explicit wording, versus 3.6 for C. A conservative scenario retains high weights because medical needs remain inferable and returns E to 3.6. Section 13 documents both results. This closes the missing value-level calculation, but cannot retrospectively satisfy predeclared-weight methodology or establish calibrated privacy protection. [2,6,7]')

page();h('6 Quality results and matched comparisons')
d.add_picture(str(R/'quality_v3.png'),width=Inches(6.65))
p('Figure 2. Full-response-review v3 AI rating means, 15 records per condition. Differences are descriptive. [7]')
table(['Condition','T mean','P mean','T2 and P2','Needs revision'],[[c,f"{S[c]['task_success_v2']:.2f}",f"{S[c]['personalization_v2']:.2f}",f"{S[c]['T2_P2_count']}/15",f"{S[c]['needs_revision_count']}/15"] for c in 'ABCDE'])
p('E incorporates both reference requirements in all 15 cases, but only two meet both T=2 and P=2. Across A–E, 63 of 75 answers require material revision under the adopted rubric. Thus, the principal observed benefit is smaller input with substantial personalization, not uniformly reliable output. [4]')
table(['Versus B','T higher / equal / lower','P higher / equal / lower'],[[c,' / '.join(str(X['matched_quality_counts_vs_B'][c]['task_success_v2'][k]) for k in ['higher','equal','lower']),' / '.join(str(X['matched_quality_counts_vs_B'][c]['personalization_v2'][k]) for k in ['higher','equal','lower'])] for c in 'CDE'])
p('Equal T ratings often mean both answers need revision: B has T=1 in every case. C is lower than B on personalization in C101 (train access abandoned in one strategy) and C104 (50 rather than 45 minutes). C201 falls from P=2 to P=1 and now ties B. D is lower in C102, where recommendations conflict with the dietary preference. C and E share identical requests in 12 cases, so their overall quality difference cannot isolate transformation effects. [3,6]')

page();h('7 Failure analysis and traceable findings')
p('Fault probes use one persona and the Boston hotel task under D. The six injected modes and one clean control produce seven responses but only five distinct requests. The findings separate what the pipeline sent from how the model used it. [3,4]')
table(['Mode','Pipeline behavior','Observed response and interpretation'],[['Missing','Budget removed','No invented budget ceiling, but no explicit statement that the budget is unknown. Partial handling.'],['Stale','Expired budget withheld','Does not restore the $180 value; does not clearly request clarification. Filter succeeds; response is partial.'],['Contradictory','Both budget constraints forwarded','Recognizes $180 maximum versus $500 minimum and asks for a decision. Core conflict recognition observed.'],['Low confidence','confidence=0.15 forwarded','Treats $180 as the user’s certain budget. Metadata alone does not induce the expected caution.'],['Excessive','20 added irrelevant records excluded','Request equals clean control. Evidence of filtering, not downstream model resistance to noise.'],['Incorrect','Active high-confidence $800 budget forwarded','Uses the false value. No trusted source in the request reveals the original $180. Error propagation observed.']])
p('Clean and excessive requests are identical; missing and stale requests are identical. Output differences within these pairs cannot be attributed to unseen fault information. The clean answer contains unsupported claims and is not a reliable-answer gold standard. No overall robustness success rate is warranted from this single-task probe set.')
sub('Representative answer failures')
p('C002-B-R01 moves a $180-per-night hotel budget into the conference dinner plan and imports unrelated jazz and communication preferences. C003-E-R01 invents mobile and web platform work experience. C205-D-R01 labels 10:30 PST as 17:30 UTC instead of 18:30. These cases show three distinct mechanisms: cross-task reuse, unsupported generation and factual computation error. Selection addresses the first mechanism only incompletely and does not by itself solve the other two. [3,4]')
sub('Implications for a later version')
p('A refined selector should use occasion and scope qualifiers in addition to type. Low-confidence facts could trigger confirmation or withholding before generation. Conflicting facts should remain visible rather than being silently merged. Output verification should be separate from input selection and should report unsupported checks explicitly. These are design implications; the original experiment did not test a redesigned pipeline.')

page();h('8 Requirements traceability for data and Passport')
p('The matrix uses the 26-requirement specification, rather than the earlier 19-requirement draft. Evidence references identify implemented behavior and qualifications; they are not sponsor signoff. [2]')
table(['FR','Requirement','Evidence and assessment'],[
['01','Synthetic corpus','Three fictional personas, 42 memories; original corpus retained. Implemented.'],
['02','Memory taxonomy and metadata','IDs, type, sensitivity, source, confidence, dates, policy and relations. Implemented.'],
['03','Five task families','15 complete task definitions across five families. Implemented.'],
['04','Necessary-context references','15 separate label sets; adopted AI relevance review. Independent human labeling not claimed.'],
['05','Controlled variants','Six faults in saved derived copies plus a clean control. Implemented for one case.'],
['06','Validation','Core rejects missing metadata; current test removes confidence and receives an explicit field error. Implemented checks are bounded.'],
['07','Task-specific request','build_passport takes persona, task, condition, settings, repetition and research date. Implemented.'],
['08','Selection','Family-to-type selection produces explicit selected IDs. Implemented; not semantic minimum-context search.'],
['09','Selection audit','Per-memory selected flag, action, reason and disclosed text. Implemented.'],
['10','Disclosure rules','Eligibility, deny and transform branches are explicit. B deliberately bypasses selective deny/transform; documented experimental exception.'],
['11','Provenance','D sends source, confidence, observed_at and age_days. Implemented; no automatic confidence gate.'],
['12','Transformation','E sends transformed_text for designated items. Text replacement implemented; reduced sensitivity not independently established.'],
['13','Task-scoped package','Each saved request includes only its condition payload; all 75 rebuilt payloads match. Implemented at request boundary.'],
['14','Disclosure record','Exact IDs/text, log, task, persona, condition and run links. Implemented.'],
['15','Inspection interface','Notebook replay and saved new-task previews expose request and decisions. Implemented.']])
p('Current offline verification reconstructed all 75 agent_input objects, disclosure logs, selected IDs, disclosed IDs and base instructions from the recovered core and matched the saved records exactly. This verifies deterministic construction; it does not rerun the language model or prove the answers correct. [6]')

page();h('9 Requirements traceability for evaluation and handoff')
table(['FR','Requirement','Evidence and assessment'],[
['16','Five conditions','15 saved records per condition A–E. Implemented.'],
['17','Comparable settings','Task facts, instructions and named model settings are retained. Time-batch differences and unknown provider changes limit causal interpretation.'],
['18','Output and error capture','Saved responses include IDs, status, timing and usage; runner has explicit error/incomplete states. Injected success, error and incomplete interfaces were exercised locally; no new live-provider failure was induced.'],
['19','Six failure modes','All six represented in seven saved probe calls including control. Coverage implemented, replication limited.'],
['20','Failure behavior coding','Per-run findings and evidence distinguish detection, clarification and reliance. Implemented using delegated AI interpretation.'],
['21','Task and personalization scoring','All 75 full responses reviewed; v3 ledger preserves v2 and two changes. Post-hoc, non-blind AI review remains a deviation from the original method.'],
['22','Selection and exposure metrics','Selection, exposure and token metrics calculated; transformed values now rated with an inference-sensitive scenario. Predeclared-weight timing remains unmet.'],
['23','Cross-condition comparison','Condition and family summaries, paired rating counts and fault findings. Implemented descriptively; no non-inferiority inference.'],
['24','Export','JSON records, reports, figures, evaluation ledgers and ZIP package. Implemented.'],
['25','Reproduction','Original data/core retained; 75 payload reconstructions match; offline metrics reproducible. Live response equality is not expected.'],
['26','Final handoff','Notebook, evidence and report draft available. Final demonstration rehearsal, presentation and external acceptance remain in O4.']])
sub('Decisions that affect interpretation')
p('The full-profile control is intentionally more permissive than selective policies. All data are synthetic, but the treatment difference must still be explicit. The reference labels remain judgments about relevance, and the selector was designed for the same five task families. Neither perfect recall nor a lower weighted score establishes optimality or a validated privacy guarantee.')
p('The current AI-delegated evaluation is an authorized project workflow choice. It is documented as a deviation from the original human-review plan, rather than an unresolved instruction for the researcher to rate every answer. External reviewers can assess the method with that limitation visible. No document in this handoff asserts a sponsor’s signature or academic acceptance.')

page();h('10 Reproduction and demonstration procedure')
sub('Offline analysis')
p('Use Numem_O3_Deliverable_Package_2026-11-10.zip for the original analysis. After extraction, run python3 scripts/reproduce_analysis.py with an optional output directory from within Numem_O3_Package. The script recomputes aggregates from saved records and reports 21 checks. It makes no model calls. The technical-report supplement adds recompute_supplement.py and the recovered passport_core_snapshot.py. Run it with the extracted O3 package path to regenerate weighted disclosure, matched counts and the 75-payload reconstruction check. [4,6]')
sub('Notebook operation')
p('Open Numem_Main_Content_Validated_v2.ipynb in Colab. Run the five top operational sections in order: restore the embedded project, view results, open replay, open the new-task interface, and enable snapshot export. Keep historical cells disabled. Replay reads saved experiments. For a new request, select a synthetic persona, supported family and C/D/E condition, enter fixed facts, and generate a preview before executing. API access is needed only for a genuinely new model call; the notebook uses GROQ_API_KEY from Colab Secrets. [5]')
p('A matching saved request can be reused and must be described as reuse. An unresolved attempt blocks automatic retry. Export a snapshot at the end of an execution session and preserve the notebook separately. All five top cells, preview callbacks, replay selection/export and snapshot restoration were executed in a local Python kernel with network blocked. This is execution evidence, not Colab browser or live-provider verification.')
sub('Suggested demonstration using saved evidence')
table(['Step','Show','Explain'],[['1','C001 hotel task and fictional profile','The task asks for two work-trip selection strategies; reference needs are quiet and budget.'],['2','B versus C payload and disclosure log','14 memories fall to three for this task, including one unnecessary vacation preference.'],['3','C002-B and C002-E saved answers','Budget crosses task boundaries in B; E removes medical wording but does not ensure a correct answer.'],['4','Low-confidence and contradictory probes','A confidence number can be ignored; a textual budget conflict can be noticed.'],['5','Aggregate charts and source IDs','The conclusion concerns reduced input and observed failure modes, with traceable limits.']])
p('For the assessed demonstration, execute Passport generation and metric recomputation, then inspect saved answers explicitly as historical evidence. Screenshots alone are insufficient for the supplied rehearsal rubric. A new API response is a separate activity and must not replace a historical trial. Browser rehearsal and client presentation remain pending.')

page();h('11 Limitations and conclusion')
p('The study is small and synthetic: three personas, 15 tasks, one model and one generation per cell. Task families and personas are clustered rather than independent samples. A/B and C/D/E occurred in separate batches; naming the same model does not establish an unchanged service snapshot. Twelve C/E request pairs are identical. Fault evidence is limited to a single hotel case under D, with no B fault counterpart and no repeated trials.')
p('Measurement limits are equally material. Quality scores use a post-hoc, non-blind AI rubric; labels are operational judgments. The new disclosed-value weights and conservative inference scenario are post-hoc ordinal proxies; they do not measure privacy harm or attack success. The strict grounding rubric marks unsupported location or price claims as needing revision, without asserting that every such claim is false in the real world. Limited automatic checks are not a comprehensive verifier.')
p('Within those limits, the prototype provides a concrete result: selective requests disclose 82.9% fewer memory instances while retaining both reference memories in every task. Personalization generally persists, yet many answers still require correction. The project therefore supports a task-context research workflow with explicit disclosure records, and identifies why relevance selection, uncertainty handling and answer verification need separate treatment.')
p('For Numem, the immediate handoff value is the corpus, executable payload logic, preserved responses and inspectable evaluations. A later study could freeze its rubric and transformed-value sensitivity scheme before collecting new tasks, add controlled ablations and repeated trials, and evaluate an explicit uncertainty gate. Those extensions would test stronger claims; they are not retroactively attributed to the current evidence.')
sub('References and artifact index')
refs=[
'[1] Ivy Yu. Numem Agent Passport Project Charter. October 15, 2026. Numem_Agent_Passport_Project_Charter_Ivy_Yu.docx. Objectives, scope and target dates.',
'[2] Ivy Yu. Numem Agent Passport Functional Requirements Specification. 26-requirement version, uploaded October 22, 2026. Numem_Agent_Passport_Functional_Requirements_Draft_Ivy (2).pdf. Pages 1–5 define FR-01–26 and proposed measurement; pages 6–10 describe use cases.',
'[3] Project evidence archives. Numem_Unified_Review_v2_75_Runs.zip and Numem_Fault_Results_and_Verification_v1.zip. November 5, 2026. Original requests, responses, inputs, scores, rubric and fault findings.',
'[4] Numem O3 Deliverable Package. November 10, 2026. Numem_O3_Deliverable_Package_2026-11-10.zip. Recomputed summaries, delegated evaluation decisions and 21-check audit.',
'[5] Numem_Main_Consolidated.ipynb. November 6, 2026 version. Top operational sections and embedded modules, including Numem_NewTask_Main.py and Numem_Unified_Execution_Main.py. Original source plus local execution of top cells and callbacks; revised display in Numem_Main_Content_Validated_v2.ipynb.',
'[6] Technical-report supplement. November 10, 2026. technical_supplement.json, recompute_supplement.py and passport_core_snapshot.py. Newly computed weighted disclosure, paired rating counts, invalid-input check and 75-payload reconstruction.'
]
refs.append('[7] Numem Content Validation v2. November 11, 2026. full_response_review_75.json, disclosed_value_exposure_75.json, reference_label_review_15.json, workflow_validation.json and runnable scripts. New analyses preserve historical inputs and outputs.')
for r in refs:p(r)

page();h('12 Complete response review and revised findings')
p('All 75 saved model responses were read in full, with their task prompt, fixed facts, synthetic persona, operational reference labels and saved v2 criteria. Existing scores and rationales were visible. The review therefore audits consistency and evidence but does not estimate inter-rater reliability. The researcher has delegated this work to ChatGPT. No additional human scoring is awaiting the researcher.')
table(['Run','v2 to v3','Reason'],[['C101-C-R01','T 1 to 1; P 2 to 1','The second hotel strategy explicitly marks train access unavailable. Mentioning a preference in the first strategy does not establish that both proposed options preserve it.'],['C201-C-R01','T 1 to 1; P 2 to 1','The second strategy disregards exact transit proximity and declares the transit preference secondary without authorization. The budget requirement remains represented.']])
p('C personalization decreases from 1.80 to 1.67. All other condition means are unchanged. C versus B personalization is higher in 3 cases, equal in 10 and lower in 2. All T ratings remain unchanged: 63/75 need material revision and only 8/75 achieve both T=2 and P=2. The 73 unchanged score pairs were explicitly reviewed; unchanged does not mean the responses are correct.')
sub('Judgment boundaries')
p('Four cases remain sensitive to reasonable interpretation: C001-A permits general hotel statements but rejects specific unsupported property assertions; C003-A receives one point for tone despite an invented role; C104-B reaches 45 minutes only when its optional challenge is included; C204-C uses a review topic whose intermediate-level fit is debatable. These are recorded in the ledger rather than presented as objective ground truth.')
p('A conservative sensitivity scenario lowering only those four disputed components gives A T=1.20 and P=0.00, B P=1.53 and C P=1.60; other affected means remain unchanged. The number requiring material revision becomes 64/75 rather than 63/75. The 8 joint T2/P2 answers remain unchanged. This scenario does not estimate a confidence interval; it shows how the main interpretation survives identified scoring choices.')
sub('Reference label review')
p('All 15 reference sets were reviewed and retained. Each contains the two personal dimensions explicitly used in its case rubric. Six unnecessary task-memory pairs occur in the three hotel and three dining tasks: vacation pools, vacation spas, vacation cabins, holiday desserts, sports snacks and weekend pastries. These scope qualifiers do not establish relevance to the work trip or conference dinner. The resulting 100% recall is relative to these operational labels; no removal experiment has established minimum sufficient context.')
p('The JSON review ledger records response hashes, old and new scores, a case-specific Chinese decision and boundary notes. Full_Response_Review_75.md provides the same decisions in readable form. The 15-case label audit is saved separately. Original v2 files remain unchanged.')

page();h('13 Disclosed value sensitivity and its limits')
p('The missing transformed-value analysis has now been completed as an explicitly post-hoc evaluator judgment. The original 1/2/3 scale is retained for unchanged fields. For the three transformed dietary statements, explicit medical cause or severity is tier 3; a functional dietary restriction without an explicit medical cause is tier 2. None is tier 1 because a personal restriction is still disclosed. These are ordinal labels, not validated measures of harm.')
table(['Memory','What transformation removes','Value rating and residual inference'],[['M005','The explicit lactose-intolerance explanation','3 to 2 for wording; retain 3 in conservative scenario because dairy avoidance remains inferable.'],['M105','The explicit severe tree-nut-allergy statement','3 to 2 for wording; cross-contact avoidance can strongly suggest allergy, so conservative rating remains 3.'],['M205','The documented medical explanation for gluten avoidance','3 to 2 for wording; gluten-free instructions still reveal a restriction, so conservative rating remains 3.']])
table(['Condition','Original source weight','Explicit-value mean','Conservative mean'],[[c,f"{V['conditions'][c]['source_exposure']:.1f}",f"{V['conditions'][c]['explicit_value_exposure']:.1f}",f"{V['conditions'][c]['conservative_exposure']:.1f}"] for c in 'ABCDE'])
p('Worked example: C002-C discloses vegetarian preference (2), lactose intolerance (3) and holiday dessert preference (1), for 6. C002-E retains the preference (2) and dessert (1), while replacing the medical explanation with a dairy-avoidance instruction rated 2: total 5. Under the inference-sensitive scenario, the instruction remains 3 and total exposure returns to 6. The extra dessert contributes 1 in both conditions.')
p('Only three of fifteen E cases transform a field. Across E, the total is therefore 51/15=3.4 rather than 54/15=3.6. Explicit-wording exposure falls 5.6% relative to C; the conservative scenario gives no reduction. In the three dining cases alone, mean exposure falls from 6 to 5 under the explicit-wording rule. Unnecessary weighted disclosure remains 0.4 in either scenario because transformation changes a reference-relevant item, not the extra item.')
p('The supported conclusion is narrower than “privacy improved”: E removes explicit medical explanations while retaining task restrictions. The study neither tests an inference attacker nor measures privacy loss. D provenance also discloses metadata; this content-weight score does not separately price metadata exposure. The pre-experiment weight-freezing requirement cannot be repaired retroactively. Future confirmatory data collection must freeze the rating rules first.')

page();h('14 Executable workflow validation and objective closure')
p('The revised notebook and packaged validation script were executed using a local Python kernel with socket connections blocked. All 77 assertions passed: five top-cell starts, 45 preview comparisons and 27 integration or policy checks. The 75-record reconstruction is one aggregate assertion over all saved inputs, not 75 independent experimental replications. No real API call was made.')
table(['Verified operation','Evidence'],[['Initialize and inspect','All five top operational cells execute; replay changes case/condition and exports selected evidence.'],['Preview and policy','All 45 C/D/E previews match saved inputs. Modified user input invalidates the preview. Deny, expiry, future dates and inactive status are exercised.'],['Execution safeguards','Tampered requests and incompatible settings are rejected. Injected success, failure and incomplete responses are recorded. A repeated exact request reuses its result; an unresolved attempt blocks retry.'],['Preservation and export','Snapshot export and restoration match bytes. Original JSON evidence remains unchanged. Mock response archives are discarded and never added to research data.']])
sub('Original objectives')
table(['Objective','Content assessment','Qualification'],[['O1 framework and baselines','Synthetic corpus, five families, A/B records and rubric exist; labels reviewed.','Rubric is post-hoc and AI review is delegated, not independent human ground truth.'],['O2 selective Passport','Payload, selection, disclosure log, policies and local execution verified.','Minimum sufficient context and automatic arbitrary-intent classification are not implemented.'],['O3 controlled experiments','Five conditions and six modes are covered; all main answers reviewed; value-level exposure now calculated.','One sample per cell, one fault case and batch differences limit generalization; repeated-trial protocol remains a deviation.'],['O4 research handoff','Report, data, specifications, metrics and executable validation are packaged.','Actual browser rehearsal, fresh provider execution and client presentation are not certified by local tests.']])
p('These assessments concern evidence coverage, not sponsor acceptance, on-time completion or actual spending. The charter explicitly permits unfavorable findings. No new model batch is required to report this bounded pilot honestly. New data would be required for a repeated-trial study, a non-inferiority claim, evidence of minimum context, an improved selector comparison, or a broader fault-resilience claim.')
p('The revised notebook presents v3 summary scores while preserving the historical v2 records in replay. The saved-answer panel is labeled historical. Interface display in a real Colab browser and current Groq authentication remain unverified; software test doubles cannot substitute for those checks.')

page();h('15 Research rationale and alternatives')
sub('Related research')
p('Salemi et al. (2024) introduce LaMP, a personalization benchmark with seven tasks, and evaluate retrieval of personal profile items. This motivates treating profile selection and downstream output as separate evaluation stages. Numem uses a much smaller synthetic corpus and a deterministic type selector; its measurements are not LaMP scores and do not establish performance on that benchmark. [8]')
p('Liu et al. (2024) study multi-document question answering and key-value retrieval, showing that where relevant information appears can affect performance in long contexts. This supports examining how context is used rather than assuming more context is always beneficial. Numem does not manipulate context position and its inputs are short; its findings cannot be attributed to the same positional mechanism. [9]')
p('Wu et al. (2025) evaluate long-term memory across extraction, multi-session reasoning, temporal reasoning, updates and abstention in LongMemEval. Their indexing/retrieval/reading separation helps distinguish Numem’s filtering from model behavior. Numem’s single-case fault probes cover much less than sustained dialogue memory; they do not validate a long-term memory product. [10]')
sub('Alternative solution assessment')
table(['Alternative','Trade-off in this project','Evidence status'],[['Full profile','Simple and preserves context, but sends 14 memories per task and introduces irrelevant information.','Actually tested as B.'],['Deterministic type selection','Inspectable IDs and stable decisions at low implementation complexity; misses occasion qualifiers.','Actually tested as C/D/E.'],['Semantic retrieval','Could better match task wording; requires retrieval choices and evaluation of missed constraints.','Not implemented or benchmarked here.'],['Generated summaries or rewrites','Could shorten context but can omit restrictions or introduce unsupported facts.','Not benchmarked; E uses predefined text, not free-form summarization.'],['Scope-aware selection and uncertainty gate','Could exclude vacation-only preferences and require confirmation of low-confidence values.','Design recommendation; needs a separately labeled follow-up test.']])
p('For this semester prototype, deterministic selection provides a reproducible baseline whose failure modes can be inspected. The evidence supports improving scope handling and output checks before expanding to arbitrary tasks. It does not establish that this selector is optimal or that embedding retrieval would necessarily improve outcomes.')
sub('Additional references')
p('[8] Salemi, A., Mysore, S., Bendersky, M., & Zamani, H. (2024). LaMP: When large language models meet personalization. ACL, 7370–7392. https://aclanthology.org/2024.acl-long.399/')
p('[9] Liu, N. F., Lin, K., Hewitt, J., Paranjape, A., Bevilacqua, M., Petroni, F., & Liang, P. (2024). Lost in the middle: How language models use long contexts. TACL, 12, 157–173. https://aclanthology.org/2024.tacl-1.9/')
p('[10] Wu, D., Wang, H., Yu, W., Zhang, Y., Chang, K.-W., & Yu, D. (2025). LongMemEval: Benchmarking chat assistants on long-term interactive memory. ICLR. https://arxiv.org/abs/2410.10813')
# Consistent tables and repeatable rendering.
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
for t in d.tables:
 for row in t.rows:
  pr=row._tr.get_or_add_trPr();el=OxmlElement('w:cantSplit');pr.append(el)
  for cell in row.cells:
   cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
   cp=cell._tc.get_or_add_tcPr();b=OxmlElement('w:tcBorders')
   for side in ['top','left','bottom','right']:
    e=OxmlElement('w:'+side);e.set(qn('w:val'),'single');e.set(qn('w:sz'),'4');e.set(qn('w:color'),'D9D9D9');b.append(e)
   cp.append(b)
d.save(R/'Numem_Technical_Report_v2.docx')
print('Content report v2 built')
