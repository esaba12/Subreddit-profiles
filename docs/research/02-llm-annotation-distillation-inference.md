# 02 — LLM annotation, distillation, and valid aggregate inference

*Literature review, 2023–2026, compiled 2026-12-05. Every citation was checked against an arXiv, publisher, or ACL Anthology page. Numbers appear only where we saw them in an abstract or the paper text, and anything that is our own reading is marked as such.*

## TL;DR

1. **LLM labels are good but not free of bias.**
   - Zero-shot LLMs match or beat crowd workers on political stance (Gilardi et al. 2023; Törnberg 2023).
   - Their outputs shift with the prompt, the model, and political cues in the text (Atreja et al. 2024; Vallejo Vera & Driggers 2024/25).
   - Baumann et al. (2025) found wrong conclusions in about one in three hypotheses even with state-of-the-art annotators.
   - **Raw LLM labels cannot be ground truth for subreddit scores.**
2. **Distillation works, with caveats.**
   - Classifiers trained on GPT-4 labels perform comparably to ones trained on human labels (Pangakis & Wolken 2024).
   - LLM errors propagate in a non-random way, and training is unstable (Lu & Smith 2025).
   - **The student's errors must be corrected statistically, not ignored.**
3. **Our estimand is prevalence, not accuracy.**
   - The right tools are prediction-powered inference (PPI, PPI++, stratified, active and confidence-driven variants), design-based supervised learning (DSL), and quantification (adjusted counts, Calibrate-Extrapolate, multicalibration).
   - None of these, as published, handles three things at once: thousands of subreddit × issue × month groups, a three-tier label hierarchy (human → LLM → student), and annotator error that varies with community ideology. **That combination is the publishable gap.**
4. **The Israel–Gaza paper exists and checks out.** It is Oded, arXiv:2611.18594 (2026):
   - GPT-4o-mini labels: accuracy 86.96%, weighted F1 0.88.
   - Student: DistilBERT embeddings + RBF-SVM, weighted F1 0.7935, applied to 2.7M comments.
   - Its weaknesses are our openings: a single annotator, prompt selection done on the test set, no CIs, no subreddit-level output, and one issue.

---

## 1. LLM-as-annotator reliability (political and stance text)

**Gilardi, Alizadeh & Kubli (2023), *PNAS* 120(30).**
- **Data:** Four tweet and news datasets (n = 6,183) covering relevance, stance, topic, and frames.
- **Results:** ChatGPT's zero-shot accuracy beat crowd workers by about 25 percentage points on average. Its intercoder agreement beat both crowd workers and trained annotators, at under $0.003 per label.
- **Relevance:** The baseline case for LLM labeling, but the comparison is against MTurk, not trained experts.

**Törnberg (2023), arXiv:2304.06588.**
- **Results:** GPT-4 inferred US politicians' party from tweets more accurately and reliably than experts and crowd workers, with "equal or lower bias."
- **Relevance:** LLMs bring political background knowledge to labeling, and that knowledge is also the source of cue-driven bias.

**Ziems et al. (2024), *Computational Linguistics* 50(1).**
- **Data:** 13 models on 25 computational-social-science benchmarks.
- **Results:** On classification, LLMs "fail to outperform the best fine-tuned models but still achieve fair levels of agreement with humans."

**Fine-tuned models beat zero-shot LLMs.** Alizadeh et al. (2024, *JCSS*) found that fine-tuned open models match or surpass zero-shot GPT-3.5/4 on stance and relevance. Bucher & Martini (2024, arXiv:2406.08660) found that fine-tuned BERT-style models beat zero-shot GPT-4 and Claude Opus on every task, including party positions. Both support our "LLM as annotator, fine-tuned model as instrument" design.

**Party-cue bias.** Vallejo Vera & Driggers, arXiv:2408.15895 (2024); published in *Humanities and Social Sciences Communications* (2025).
- **Results:** LLMs use party cues to judge statements. Unlike humans, some LLMs are biased even for center-left and center-right parties, not only extreme ones.
- **Relevance:** Subreddit slang and in-group cues may shift stance labels in the same way, so **error is likely to differ by subreddit**.

**Stance-specific bias.** Li et al. (NAACL 2025, arXiv:2402.14296) document sentiment–stance spurious correlations and target preferences in LLM stance outputs. Angry pro-Palestinian comments versus angry pro-Israel comments are exactly this failure mode.

**Prompt sensitivity and validity.**
- **Reiss (2023, arXiv:2304.11085):** Small wording changes and repeated identical inputs change outputs.
- **Atreja et al. (2024, arXiv:2406.11980):** Minor prompt changes "can cause large changes in the distribution of generated labels." That is a prevalence-level effect.
- **Pangakis, Wolken & Fasching (2023, arXiv:2306.00176):** Across 27 tasks, performance is "highly contingent on both the dataset and the type of annotation task."
- **Baumann et al. (2025, arXiv:2509.08825), "LLM hacking":** 13M labels from 18 LLMs across 2,361 hypotheses. Incorrect conclusions in about a third of hypotheses for state-of-the-art models and about half for small ones.
- **Implication:** Freeze and pre-register the prompt and model, and report a multiverse across them.
- **Calderon, Reichart & Dror (ACL 2025):** The "alt-test" statistically justifies replacing human annotators with a modest multiply-annotated subset. Run it per issue.

**Confidence, calibration, and ensembles.**
- **Tian et al. (EMNLP 2023):** Verbalized confidence from RLHF models is often better calibrated than token probabilities, "often reducing the expected calibration error by a relative 50%." This was measured on QA, not stance.
- **CoAnnotating (Li et al., EMNLP 2023):** Routes uncertain items to humans, with up to 21% improvement over a random baseline.
- **LLM Chain Ensembles (Farr et al., IEEE BigData 2024):** Escalates low-confidence items to the next LLM. Often beats the best single model at lower cost.
- **Zhang & Martinez (arXiv:2510.23874):** Repeated samples from one LLM are highly correlated (ICC 0.50–0.93). Ten samples equal only 1.07–1.81 independent ratings, and naive latent-class models are miscalibrated.
- **Implication:** Self-consistency is a weak uncertainty signal. Disagreement across model families is likely more informative, but this should be tested, not assumed.

## 2. Weak supervision and distillation

**Smith, Fries, Hancock & Bach (2024), "Language Models in the Loop," *ACM/IMS J. Data Science*.**
- **Method:** Several prompts serve as Snorkel labeling functions, denoised before training an end classifier.
- **Result:** An average 19.5% error reduction over zero-shot on WRENCH.
- **Relevance:** Combine our prompts and LLMs with a label model, not a majority vote.

**Pangakis & Wolken (2024), "Knowledge Distillation in Automated Annotation," NLP+CSS.**
- **Result:** Across 14 tasks, classifiers fine-tuned on GPT-4 labels "perform comparably to models fine-tuned with labels from human annotators."
- **Relevance:** Our closest template for the distillation stage.

**Lu & Smith (2025), "Feeding LLM Annotations to BERT Classifiers at Your Own Risk," arXiv:2504.15432.**
- **Result:** Lower accuracy than gold-trained models, unstable training runs, and early plateaus. Entropy filtering and ensembles give only "partial relief."
- **Implication:** Use multiple seeds and report learning curves with variance.

**Students can beat their teachers.**
- **Horych et al. (Findings of NAACL 2025):** A student trained on 48k LLM labels "surpasses all of the annotator LLMs by 5–9%" in Matthews correlation coefficient.
- **Burns et al. (ICML 2024), weak-to-strong generalization:** Students trained on a weaker model's labels outperform their supervisors.
- **Caveat:** Our student is *smaller* than its teacher, so expect it to trail the LLM. The denoising effect and the auxiliary-confidence loss are still worth testing.

**Active learning with LLM annotators.** FreeAL (EMNLP 2023) and LLMaAA (Findings of EMNLP 2023) put the LLM in an active-learning loop. They are useful for choosing *which* comments get LLM labels, but they give no inferential guarantees.

## 3. Valid inference for aggregates

**Prediction-powered inference: Angelopoulos, Bates, Fannjiang, Jordan & Zrnic (2023), *Science* 382.**
- **What:** Valid confidence intervals for means, quantiles, and GLM coefficients from a small gold set plus abundant predictions, "without making any assumptions on the machine-learning algorithm."
- **Mechanism:** For a mean, the estimator is the mean of predictions plus the average gold-minus-prediction residual.

**PPI extensions.**
- **PPI++ (Angelopoulos, Duchi & Zrnic, arXiv:2311.01453):** Power tuning, so it never does worse than gold-only estimation.
- **Stratified PPI (Fisch et al., NeurIPS 2024):** Substantially tighter intervals via stratification and allocation.
- **Kluger et al. (arXiv:2501.18577):** Bootstrap intervals that stay valid for weighted, stratified, or clustered gold samples. We need this because our gold sample will be stratified.
- **Mozer (arXiv:2603.19160, 2026):** Shows PPI is the survey difference estimator and PPI++ is GREG, and flags differential prediction error for subgroup estimands. Cite it to pre-empt reviewers.

**DSL: Egami, Hinck, Stewart & Wei (NeurIPS 2023).**
- **Result:** Using surrogate labels directly "leads to substantial bias and invalid confidence intervals, even with high surrogate accuracy of 80–90%," which is our accuracy regime.
- **Method:** Doubly robust, and needs known gold-sampling probabilities.

**Choosing which items get human labels.**
- **Active Statistical Inference (Zrnic & Candès, ICML 2024):** Prioritizes uncertain items and keeps CIs valid.
- **Confidence-Driven Inference (Gligorić et al., NAACL 2025):** Uses LLM confidence to pick human labels. It reduced the human labels needed "by over 25%" on politeness, stance, and bias tasks, with a guarantee to be no worse than humans alone.
- **Budget allocation:**
  - Cost-optimal weak/strong rater allocation (Angelopoulos et al., arXiv:2506.07949).
  - Optimal allocation across many tasks (Ye & Yoganarasimhan, arXiv:2604.17267).
  - Active Multiple-PPI (Brawand et al., arXiv:2605.08429), which routes items across several predictors with different costs. It is the closest prior work to a human → LLM → student hierarchy.

**Many groups: estimates per subreddit.**
- **Multi-task PPI (Emmenegger, Stahler & Podimata, arXiv:2605.29249):** Cross-task recalibration borrows strength across tasks. It proves gains beyond power-tuned PPI need a *nonlinear* proxy–gold relationship.
- **Prediction-powered smoothing (Kawano, Li & Parker, arXiv:2609.20758):** Bayesian small-area smoothing of per-domain PPI estimates, plus design-based cross-validation for choosing an estimator.
- **Relevance:** Together these are the most reusable pieces for estimating thousands of sparse subreddit × issue × month cells.

**Framing papers.**
- **Ludwig, Mullainathan & Rambachan (NBER w33344):** Valid estimation "requires combining LLM outputs with a small validation sample."
- **Broska, Howes & van Loon (*SMR* 2025), the "Mixed Subjects Design":** Gives a PPI correlation and an effective-sample-size formula. Use it for power analysis.

### Quantification (prevalence estimation)

**Forman (2008), *DMKD* 17(2)** (pre-2023 background). Classify-and-count is biased when class distributions shift. Adjusted classify-and-count inverts the true-positive and false-positive rates, and Oded's inverse-confusion correction is this method. *Learning to Quantify* (Esuli, Fabris, Moreo & Sebastiani 2023) and the **QuaPy** library cover the standard baselines: CC, ACC, PCC, PACC, and EMQ/SLD.

**Wu & Resnick (ICWSM 2024), "Calibrate-Extrapolate."**
- **Idea:** Separates calibration from extrapolation, and makes explicit which stability assumption each method needs: a stable calibration curve, or stable class-conditional densities.
- **Practical gain:** It permits *disproportionate* sampling by classifier score.
- **For us:** The gold pool is the base dataset and each subreddit is a target. The question is whether calibration curves stay stable across subreddits.

**Linder et al. (arXiv:2604.21549, v2 Oct 2026), "Multicalibration for Unbiased Model-Based Prevalence Estimation."**
- **Idea:** A classifier calibrated within feature-defined subgroups gives unbiased prevalence under any covariate shift those groups can express.
- **Result:** In an LLM coding policy topics across four countries, prevalence error stays "below half a percentage point for shifts within the calibrated features."
- **For us:** This maps directly onto subreddits, by multicalibrating the student over community features.

## 4. The Israel–Gaza Reddit paper (verified)

**Oded, Shahar (2026), "Whose Side Are You On? Measuring Stance at Scale for Reddit Discourse Analysis During the Israel-Gaza War," arXiv:2611.18594 (cs.CL, cs.SI).**
- **Author:** Single author, Ben-Gurion University.
- **Date:** The arXiv listing shows v1 as 24 Aug 2026, which does not match the 2611 identifier. Cite by ID.

What we verified in the paper:
- **LLM labeler:** GPT-4o mini, labels Pro-Israel / Pro-Palestinian / Undefined.
  - Engineered prompt: accuracy 86.96%, weighted F1 0.88.
  - Zero-shot prompt: 83.55%, F1 0.84.
- **Gold set:** 1,057 comments from **one** annotator.
- **LLM training labels:** About 38k in the text, but 42,154 in Table 1. The table figure includes about 5k off-topic Russia–Ukraine comments as Undefined.
- **Student:** DistilBERT embeddings + RBF-SVM, weighted F1 0.7935. Fine-tuned DistilBERT scored 0.8003.
- **Corpus:** 2,697,930 comments from October 2023 to May 2025.
- **Correction:** Group means are corrected as μ_true = P⁻¹μ_obs, using the student's confusion matrix.
- **Aggregation:** By stance group, month, and topic only. No subreddit-level output.

**Weaknesses (our reading):**
- Prompts were compared on the same 1,057 comments behind the headline F1, with only a 50–100-comment development subset mentioned. The 0.88 is therefore optimistic.
- The student was trained on hard labels.
- There are no prevalence CIs.
- Error is assumed to be non-differential.

**Companion dataset:** Ali, Abrar, Hossain & Mridha (*Social Network Analysis and Mining* 2026; arXiv:2502.00414).
- **Data:** 9,969 human-labeled Israel–Palestine Reddit comments, Fleiss' κ = 0.93.
- **Best method:** "Scoring and Reflective Re-read" prompting on Mixtral 8×7B.
- **Use:** A ready **external test set**, after a license check.

---

## 5. Recommended protocol

**Estimand.**
- θ_{s,k,t} = P(pro-A | relevant to k) − P(pro-B | relevant to k) in subreddit s and month t, plus the relevance rate r_{s,k,t}.
- Report comment-weighted and author-weighted versions. Cells under the 50-distinct-author floor are not published.
- θ is a ratio, so use PPI++ M-estimation with the delta method. Pro-A and pro-B are issue-specific poles from `config/issues.yaml`, with no shared left/right axis.

**Step 0: Frozen prompt.**
- One structured-output call per comment returns relevance to each of the 5 issues, stance on each, and a verbalized confidence.
- Develop the prompt on about 500 *development* gold comments only.
- Freeze and version the prompt and model ID before the inferential gold set is drawn. This avoids Oded-style leakage and "LLM hacking."

**Step 1: Human gold set, about 3,000–4,000 comments.**
- **Design:** Stratified with known inclusion probabilities over issue × LLM class × LLM-confidence decile × community cluster (from text embeddings, not an ideology axis).
- **Oversampling:** More weight on low-confidence and cross-LLM-disagreement strata (active or confidence-driven inference).
- **Reliability:** Double-code 500 comments for κ.
- **Audit subreddits:** Also fully label about 10 audit subreddits with about 300 comments each, used *only* to measure empirical CI coverage.
- **Effort:** At an assumed 30 s per comment, about 40 coder-hours. This is the binding cost and a 🛑 step.

**Step 2: LLM labels, 100k–300k comments.**
- **Sampling:** Stratify so each target subreddit × issue gets a few hundred LLM labels, not just the large subreddits.
- **Models:** Use two model families. Treat disagreement as uncertainty, and combine them with a Snorkel or Dawid–Skene label model into soft labels.
- **Cost:** Assume about 700 input tokens (cached codebook plus comment) and 50 output tokens per call, so 300k calls ≈ 210M input and 15M output tokens. Prices are list prices at time of writing:
  - **Claude Haiku 5.5** ($0.10 / $0.50 per MTok for prompts up to 100K tokens): ≈ $28 before the 50% Batch discount.
  - **Claude Haiku 4.5** ($1 / $5): ≈ $285.
  - **GPT-4o-mini** ($0.15 / $0.60; OpenAI's docs now mark it *Deprecated*): ≈ $40.
  - **Conclusion:** LLM spend is negligible next to human time, so spend on a second model family and repeated runs.

**Step 3: Distillation.**
- **Training:** DeBERTa-v3-base, multi-task with relevance and stance heads per issue, trained on **soft** labels with 3–5 seeds.
- **Learning curves:** At 10k, 30k, 100k, and 300k LLM labels, compared with a student trained on human labels only.
- **Calibration:** Temperature-scale on gold, then multicalibrate over community-cluster features.

**Step 4: Inference with three tiers.**
- **(a) Global and per-cluster:** PPI++ or stratified PPI rectifies the student against human gold.
- **(b) Per subreddit:** Rectify the student against LLM labels within each subreddit (cheap and plentiful). Then rectify the LLM against humans within community clusters. This rests on a **transport assumption**: LLM-vs-human error is stable within a cluster. It is testable on the audit subreddits.
- **(c) Sparse cells:** Shrink with prediction-powered smoothing or multi-task PPI.
- **Baselines:** CC, ACC, PACC, and SLD (QuaPy), and Oded-style inverse-confusion correction.
- **Metrics:** CI coverage and width, and absolute error in θ, on the audit subreddits.

**Sample-size reasoning.**
- **Formula:** For a binary prevalence with a huge unlabeled pool, the PPI variance is approximately Var(Y − f)/n. If the predictor disagrees with gold on a fraction ε of items, Var(Y − f) ≤ ε. A ±0.05 half-width at 95% needs n ≈ ε·(1.96/0.05)² ≈ 1,537·ε.
- **Examples:** About 230 labels at ε = 0.15 and about 150 at ε = 0.10, against 384 classically at p = 0.5.
- **Implication:** Multiplied over 5 issues × hundreds of subreddits × months, human labels cannot be the per-cell rectifier. LLM labels, roughly 10⁴× cheaper per item, can.
- **Planning:** Re-estimate ε after a pilot, using Broska et al.'s effective-sample-size formula.

## 6. Open gaps and novel contributions

1. **Multi-fidelity (cascaded) PPI for many groups.**
   - The hierarchy is human → LLM → distilled student. The LLM tier does per-group rectification and the human tier does pooled rectification.
   - AM-PPI, multi-task PPI, and PP-smoothing each cover a piece. We found no paper combining all three with a distilled student, and that should be re-checked before claiming novelty.
   - Contributions would be a variance decomposition, a test of the transport assumption, and empirical coverage on audit subreddits.
2. **Community-dependent annotator error.** Party-cue bias predicts that LLM error varies with a subreddit's ideology and slang. Nobody has measured this per subreddit across several issues. We could measure it, then show that multicalibration and stratified rectification remove it while naive or inverse-confusion correction does not.
3. **Quantification-aware distillation.** Train the student for group-wise calibration, for example with a multicalibration-style loss or soft-label distillation, and evaluate on prevalence error, not F1.
4. **Uncertainty signals for routing labels.** Compare verbalized confidence, self-consistency, and disagreement across LLM families as selectors for confidence-driven or active inference.
5. **Aggregate-level LLM-hacking multiverse.** Run several prompts and models. Naive subreddit scores should swing, while PPI-rectified scores should agree within their CIs.
6. **Benchmark release.** A 5-issue Reddit stance gold set, double-coded, plus fully labeled audit subreddits. Existing Reddit sets cover a single issue (one with a single annotator) and have no subreddit audit sets.

## References

- Ali, H.J., Abrar, A., Hossain, S.M.H., Mridha, M.F. (2026). Social media polarization during conflict… *Social Network Analysis and Mining*. https://link.springer.com/article/10.1007/s13278-026-01604-5 ; arXiv:2502.00414 https://arxiv.org/abs/2502.00414
- Alizadeh, M. et al. (2024). Open-source LLMs for text annotation… *J. Comput. Soc. Sci.* https://doi.org/10.1007/s42001-024-00345-9 ; https://arxiv.org/abs/2307.02179
- Angelopoulos, A.N., Bates, S., Fannjiang, C., Jordan, M.I., Zrnic, T. (2023). Prediction-powered inference. *Science* 382. https://www.science.org/doi/10.1126/science.adi6000 ; https://arxiv.org/abs/2301.09633
- Angelopoulos, A.N., Duchi, J.C., Zrnic, T. PPI++: Efficient Prediction-Powered Inference. https://arxiv.org/abs/2311.01453
- Angelopoulos, A.N., Eisenstein, J., Berant, J., Agarwal, A., Fisch, A. (2025). Cost-Optimal Active AI Model Evaluation. https://arxiv.org/abs/2506.07949
- Atreja, S., Ashkinaze, J., Li, L., Mendelsohn, J., Hemphill, L. (2024). Prompt Design Matters for CSS Tasks but in Unpredictable Ways. https://arxiv.org/abs/2406.11980
- Baumann, J., Röttger, P., Urman, A., Wendsjö, A., Plaza-del-Arco, F.M., Gruber, J.B., Hovy, D. (2025). Large Language Model Hacking. https://arxiv.org/abs/2509.08825
- Brawand, N. et al. (2026). Active Multiple-Prediction-Powered Inference. https://arxiv.org/abs/2605.08429
- Broska, D., Howes, M., van Loon, A. (2025). The Mixed Subjects Design. *Sociol. Methods Res.* 54(3). https://journals.sagepub.com/doi/abs/10.1177/00491241251326865
- Bucher, M.J.J., Martini, M. (2024). Fine-Tuned 'Small' LLMs (Still) Significantly Outperform Zero-Shot Generative AI Models. https://arxiv.org/abs/2406.08660
- Burns, C. et al. (2024). Weak-to-Strong Generalization. ICML. https://proceedings.mlr.press/v235/burns24b.html ; https://arxiv.org/abs/2312.09390
- Burnham, M. (2025). Stance detection: a practical guide to classifying political beliefs in text. *PSRM* 13(3). https://doi.org/10.1017/psrm.2024.35 (landing: https://www.cambridge.org/core/journals/political-science-research-and-methods/article/stance-detection-a-practical-guide-to-classifying-political-beliefs-in-text/E227E746BD7D9751526DA0EC2C378787) ; https://arxiv.org/abs/2305.01723
- Calderon, N., Reichart, R., Dror, R. (2025). The Alternative Annotator Test for LLM-as-a-Judge. ACL. https://aclanthology.org/2025.acl-long.782/
- Egami, N., Hinck, M., Stewart, B.M., Wei, H. (2023). Using Imperfect Surrogates for Downstream Inference (DSL). NeurIPS. https://arxiv.org/abs/2306.04746
- Emmenegger, N., Stahler, E., Podimata, C. (2026). PPI Across Many Tasks. https://arxiv.org/abs/2605.29249
- Esuli, A., Fabris, A., Moreo, A., Sebastiani, F. (2023). *Learning to Quantify*. Springer. https://link.springer.com/book/10.1007/978-3-031-20467-8 ; QuaPy: https://arxiv.org/abs/2106.11057
- Farr, D., Manzonelli, N., Cruickshank, I., Starbird, K., West, J. (2024). LLM Chain Ensembles. IEEE BigData. https://arxiv.org/abs/2410.13006
- Fisch, A. et al. (2024). Stratified PPI for Hybrid LM Evaluation. NeurIPS. https://arxiv.org/abs/2406.04291
- Forman, G. (2008). Quantifying counts and costs via classification. *DMKD* 17(2). https://doi.org/10.1007/s10618-008-0097-y
- Gilardi, F., Alizadeh, M., Kubli, M. (2023). ChatGPT outperforms crowd workers for text-annotation tasks. *PNAS* 120(30). https://doi.org/10.1073/pnas.2305016120
- Gligorić, K., Zrnic, T., Lee, C., Candès, E.J., Jurafsky, D. (2025). Can Unconfident LLM Annotations Be Used for Confident Conclusions? NAACL. https://aclanthology.org/2025.naacl-long.179/ ; arXiv:2408.15204
- Horych, T. et al. (2025). Promises and Pitfalls of LLM Annotations… Media Bias. Findings of NAACL. https://aclanthology.org/2025.findings-naacl.75/
- Kawano, S., Li, Z.R., Parker, P.A. (2026). Prediction-Powered Smoothing and Validation for Disaggregated AI Evaluation. https://arxiv.org/abs/2609.20758
- Kluger, D.M., Lu, K., Zrnic, T., Wang, S., Bates, S. (2025). PPI with Imputed Covariates and Nonuniform Sampling. https://arxiv.org/abs/2501.18577
- Li, A. et al. (2025). Mitigating Biases of LLMs in Stance Detection with Counterfactual Augmented Calibration. NAACL. https://aclanthology.org/2025.naacl-long.362/
- Li, M. et al. (2023). CoAnnotating. EMNLP. https://aclanthology.org/2023.emnlp-main.92/
- Linder, F., Leeper, T., Haimovich, D., Tax, N., Perini, L., Vojnovic, M. (2026). Multicalibration for Unbiased Model-Based Prevalence Estimation. https://arxiv.org/abs/2604.21549
- Lu, Y., Smith, K. (2025). Feeding LLM Annotations to BERT Classifiers at Your Own Risk. https://arxiv.org/abs/2504.15432
- Ludwig, J., Mullainathan, S., Rambachan, A. LLMs: An Applied Econometric Framework. NBER w33344. https://www.nber.org/papers/w33344 ; https://arxiv.org/abs/2412.07031
- Mozer, R. (2026). PPI is the Difference Estimator. https://arxiv.org/abs/2603.19160
- Oded, S. (2026). Whose Side Are You On? Measuring Stance at Scale for Reddit Discourse Analysis During the Israel-Gaza War. https://arxiv.org/abs/2611.18594
- Pangakis, N., Wolken, S., Fasching, N. (2023). Automated Annotation with Generative AI Requires Validation. https://arxiv.org/abs/2306.00176
- Pangakis, N., Wolken, S. (2024). Knowledge Distillation in Automated Annotation. NLP+CSS. https://aclanthology.org/2024.nlpcss-1.9.pdf
- Reiss, M.V. (2023). Testing the Reliability of ChatGPT for Text Annotation and Classification. https://arxiv.org/abs/2304.11085
- Smith, R., Fries, J.A., Hancock, B., Bach, S.H. (2024). Language Models in the Loop. *ACM/IMS J. Data Sci.* https://dl.acm.org/doi/10.1145/3617130 ; https://arxiv.org/abs/2205.02318
- Tian, K. et al. (2023). Just Ask for Calibration. EMNLP. https://aclanthology.org/2023.emnlp-main.330/
- Törnberg, P. (2023). ChatGPT-4 Outperforms Experts and Crowd Workers in Annotating Political Twitter Messages. https://arxiv.org/abs/2304.06588
- Vallejo Vera, S., Driggers, H. (2024/2025). Bias in LLMs as Annotators: The Effect of Party Cues. https://arxiv.org/abs/2408.15895 ; *HSSC*: https://www.nature.com/articles/s41599-025-05834-4
- Wu, S., Resnick, P. (2024). Calibrate-Extrapolate. ICWSM. https://doi.org/10.1609/icwsm.v18i1.31414 ; https://arxiv.org/abs/2401.09329
- Xiao, R. et al. (2023). FreeAL. EMNLP. https://aclanthology.org/2023.emnlp-main.896/
- Ye, Z., Yoganarasimhan, H. (2026). Rectification Difficulty and Optimal Sample Allocation in LLM-Augmented Surveys. https://arxiv.org/abs/2604.17267
- Zhang, R. et al. (2023). LLMaAA. Findings of EMNLP. https://aclanthology.org/2023.findings-emnlp.872/
- Zhang, Y., Martinez, I. Beta-Binomial Latent Class Model for Correlated Repeated LLM Judgments. https://arxiv.org/abs/2510.23874
- Ziems, C. et al. (2024). Can LLMs Transform Computational Social Science? *Computational Linguistics* 50(1). https://aclanthology.org/2024.cl-1.8/
- Zrnic, T., Candès, E. (2024). Active Statistical Inference. ICML. https://proceedings.mlr.press/v235/zrnic24a.html
