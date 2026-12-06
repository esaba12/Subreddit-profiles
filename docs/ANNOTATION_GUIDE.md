# Annotation guide (human labels)

Human labels are the **gold standard** every LLM label, model and subreddit score is checked against. They're expensive, so they're used for: (a) validating the LLM labeler, (b) the test set, and (c) the PPI / debiasing "rectifier" set (see docs/RESEARCH_PLAN.md). They are never used for training unless an experiment explicitly says so.

Who labels: Ethan + at least one friend (two independent annotators per item on the agreement set). Tool: Label Studio (local) or a simple Streamlit app (`sip annotate`). Exports to `data/gold/{issue}/{batch}.parquet`.

## Labels
Same scale as the LLM prompt (prompts/stance_label_v1.md): `not_about`, `-2..+2`, plus flags `uncertain`, `hostile`, `inherits_parent`, `sarcasm`. Read the issue definitions in config/issues.yaml before each session.

## Rules
1. **Label the author, not the thread.** Read the post title and parent for context, but label only what the target comment's author expresses.
2. **Don't use the subreddit name.** The labeling UI hides it by default. This matters: if you know it's r/Conservative you'll read stances in. (We test the effect of showing it in an ablation; keep it hidden for gold.)
3. **No research while labeling.** If you need to google a term to understand the comment, label `0` + `uncertain`.
4. **Neutral (0) vs not_about:** `0` means the issue is discussed but no side is clear. `not_about` means it isn't discussed. Most comments, even in political subs, are `not_about` for most issues.
5. **Strength:** `±2` = explicit, strong, unhedged; `±1` = leaning, hedged, or implied.
6. **Sarcasm:** label the intended meaning and tick `sarcasm`. If unsure whether it's sarcastic, `0` + `uncertain`.
7. **Hostile:** tick for slurs, dehumanisation, calls for violence. Still give the stance. Do not engage; take breaks (see wellbeing).
8. **Disagreements are data.** Don't discuss items with the other annotator until both of you have finished a batch. Then adjudicate a subset and record the final label plus both originals.

## Process
- **Pilot:** 100 items per core issue, both annotators. Compute Krippendorff's α (ordinal) per issue. Target α ≥ 0.6 for stance-direction; if lower, revise these rules and the issue definitions, then re-pilot. Record every revision in the changelog below.
- **Gold sets** (sizes and sampling in SPEC §3 step 4; every item carries its stratum and inclusion probability, assigned by `sip sample`, never hand-picked):
  - `gold_dev` (~500): prompt development. The only gold you may discuss while iterating on prompts.
  - `gold_infer` (~3,000–4,000): test set and statistical rectifier. 500 double-coded. Labeled **after** the prompt is frozen.
  - `gold_audit` (~10 subreddits × ~300 on-topic comments): measures whether our confidence intervals are honest. Same rules; the UI hides which batch an item is from.
- **Time:** budget ~30 s per item including context reading (≈8 h per 1,000 items). Total across all gold sets ≈ 50–60 coder-hours; this is the project's binding cost.

## Wellbeing
This material includes hate and graphic war content, especially Israel/Palestine and Ukraine. Sessions ≤ 45 minutes, skip button always available, no obligation to label any item.

## Changelog
- v1 (Dec 2026): initial rules.
