# Related work (verified Dec 5–6, 2026)

*Every citation was checked on the web on Dec 5–6, 2026. Companion to the longer dives in this folder (01–04).*

**Closest prior work:** Oded 2026 (LLM teacher distilled to a small classifier, but one issue, Israel–Gaza); Coscia & Hohmann 2025/26 (LLM stance on 7 US issues, but per user and uncorrected); PairScale (Sarkar et al. 2025: community attitudes from LLMs, but 2 subreddits, no error bars); and on the methods side Gligorić et al. 2025 (NAACL), the closest estimator.

Every link below was opened. Where we couldn't confirm a venue, the arXiv version is cited.

### (a) Political lean and ideology of Reddit communities

1. **Waller & Anderson (2021).** "Quantifying social organization and political polarization in online platforms." *Nature*. [link](https://www.nature.com/articles/s41586-021-04167-x)
   - *Did:* built community embeddings from which users comment where. Derived partisan, age and gender axes for about 10k subreddits and showed a sharp polarization jump in 2016.
   - *Difference:* their ideology comes from who comments where, on one partisan axis. You measure what people write, issue by issue, and can test whether a community's place in their embedding predicts its stance on each issue.
2. **Kumar, Hamilton, Leskovec & Jurafsky (2018).** "Community Interaction and Conflict on the Web." *WWW*. [link](https://arxiv.org/abs/1803.03697)
   - *Did:* found that a few communities start most cross-subreddit mobilizations (brigades), which harm the target communities.
   - *Difference:* brigading confounds your "said vs upvoted" comparison. Their cross-link events can be used to validate it.
3. **Rajadesingan, Budak & Resnick (2021).** "Political Discussion is Abundant in Non-political Subreddits (and Less Toxic)." *ICWSM*. [link](https://ojs.aaai.org/index.php/ICWSM/article/view/18081)
   - *Did:* about half of political talk on Reddit happens in subreddits that are mostly non-political.
   - *Difference:* justifies profiling \~300 general subreddits rather than only political ones, and measuring how often each sub talks about each issue.
4. **Rajadesingan, Resnick & Budak (2020).** "Quick, Community-Specific Learning: How Distinctive Toxicity Norms Are Maintained in Political Subreddits." *ICWSM*. [link](https://ojs.aaai.org/index.php/ICWSM/article/download/7323/7177)
   - *Did:* newcomers pick up a subreddit's norms before they first post.
   - *Difference:* supports the community as the unit of analysis, and is one reason labeling errors could differ by community.
5. **Colacrai, Cinus, De Francisci Morales & Starnini (2024).** "Navigating Multidimensional Ideologies with Reddit's Political Compass." *WWW*. [link](https://dl.acm.org/doi/10.1145/3589334.3645606)
   - *Did:* used self-declared political-compass flairs to separate economic and social axes. People cluster socially; economic differences drive conflict.
   - *Difference:* their axes come from self-labels in 2 subreddits. You test whether a compass holds up for \~300 communities, using stance in what they write.
6. **Cinus, Monti, Bajardi & De Francisci Morales (2025).** "Uncovering the Sociodemographic Fabric of Reddit." arXiv. [link](https://arxiv.org/abs/2502.05049)
   - *Did:* inferred users' age, gender and partisanship from their activity, using more than 850k self-declarations.
   - *Difference:* a behavior-based baseline to compare your text-based stance against.
7. **Sarkar, Wu, Miler, Hoyle & Resnik (2025).** "PairScale: Analyzing Attitude Change with Pairwise Comparisons." *Findings of NAACL*. [link](https://aclanthology.org/2025.findings-naacl.94/)
   - *Did:* had an LLM compare comments in pairs (Bradley–Terry) to score community attitudes, for 2 issues in 2 subreddits, with human validation.
   - *Difference:* **one of the closest.** Same goal of community-level attitudes, but 2 communities, no design-based error bars and no distilled model.

### (b) Stance detection, and whether LLM labels can be trusted

1. **Mohammad et al. (2016).** "SemEval-2016 Task 6: Detecting Stance in Tweets." [link](https://aclanthology.org/S16-1003/)
   - *Did:* defined the favor/against/neither task toward a target, including abortion.
   - *Difference:* you use the same framing, on Reddit, across several issues, rolled up to communities.
2. **Li et al. (2021).** "P-Stance: A Large Dataset for Stance Detection in Political Domain." *Findings of ACL*. [link](https://aclanthology.org/2021.findings-acl.208/)
   - *Did:* 21k tweets labeled for stance toward politicians.
   - *Difference:* yours targets issues rather than politicians, uses Reddit, and evaluates community-level estimates rather than F1.
3. **Gilardi, Alizadeh & Kubli (2023).** "ChatGPT outperforms crowd workers for text-annotation tasks." *PNAS*. [link](https://www.pnas.org/doi/10.1073/pnas.2305016120)
   - *Did:* zero-shot ChatGPT beat MTurk workers by about 25 points on stance and related tasks.
   - *Difference:* the case for using an LLM as the teacher. You don't treat its labels as the truth.
4. **Törnberg (2023).** "ChatGPT-4 Outperforms Experts and Crowd Workers in Annotating Political Twitter Messages." arXiv. [link](https://arxiv.org/abs/2304.06588)
   - *Did:* GPT-4 beat experts at labeling which party politicians' tweets lean toward.
   - *Difference:* you test on anonymous Reddit comments, where there are no party cues.
5. **Ziems et al. (2024).** "Can Large Language Models Transform Computational Social Science?" *Computational Linguistics*. [link](https://aclanthology.org/2024.cl-1.8/)
   - *Did:* across 25 tasks, LLMs didn't beat fine-tuned models but were useful as co-annotators.
   - *Difference:* supports your design of LLM labels plus a distilled model plus human checks.
6. **Pangakis, Wolken & Fasching (2023).** "Automated Annotation with Generative AI Requires Validation." arXiv. [link](https://arxiv.org/abs/2306.00176)
   - *Did:* LLM label quality varied a lot across 27 tasks.
   - *Difference:* you build the validation into the estimator itself.
7. **Vallejo Vera & Driggers (2024).** "Bias in LLMs as Annotators: The Effect of Party Cues on Labelling Decision." arXiv. [link](https://arxiv.org/abs/2408.15895)
   - *Did:* party cues shift LLM labels.
   - *Difference:* a mechanism for errors that differ by community (your RQ3), which you correct for.
8. **Baumann, Röttger, Urman et al. (2025).** "Large Language Model Hacking: Quantifying the Hidden Risks of Using LLMs for Text Annotation." arXiv. [link](https://arxiv.org/abs/2509.08825)
   - *Did:* across 13M labels, the choice of model and prompt flipped the conclusion for about a third to a half of hypotheses.
   - *Difference:* the strongest argument for correcting with human labels and fixing the prompt before drawing the gold sample.
9. **Lu & Smith (2025).** "Feeding LLM Annotations to BERT Classifiers at Your Own Risk." arXiv. [link](https://arxiv.org/abs/2504.15432)
   - *Did:* LLM label errors compound when you distill them into BERT-style models.
   - *Difference:* directly motivates your cascaded correction: humans correct the LLM, and the LLM corrects the small model.

### (c) Correcting estimates built on LLM labels

1. **Angelopoulos, Bates, Fannjiang, Jordan & Zrnic (2023).** "Prediction-powered inference." *Science*. [link](https://www.science.org/doi/10.1126/science.adi6000)
   - *Did:* valid confidence intervals from a small gold set plus many model predictions.
   - *Difference:* your base estimator. You extend it to many community × issue cells, three tiers of labels, and a ratio estimand.
2. **Angelopoulos, Duchi & Zrnic (2023).** "PPI++: Efficient Prediction-Powered Inference." arXiv. [link](https://arxiv.org/abs/2311.01453)
   - *Did:* tunes how much weight the predictions get, so the estimate is never worse than using gold labels alone.
   - *Difference:* needed for your net-stance ratio and for cells where the model is weak.
3. **Egami, Hinck, Stewart & Wei (2023).** "Using Imperfect Surrogates for Downstream Inference: Design-based Supervised Learning…" *NeurIPS*. [link](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d862f7f5445255090de13b825b880d59-Abstract-Conference.html)
   - *Did:* showed that even 80–90%-accurate labels bias downstream estimates, and fixed it with design-based supervised learning (DSL).
   - *Difference:* a baseline to compare against. Your stratified gold set, with known sampling probabilities, uses the same idea.
4. **Gligorić, Zrnic, Lee, Candès & Jurafsky (2025).** "Can Unconfident LLM Annotations Be Used for Confident Conclusions?" *NAACL*. [link](https://aclanthology.org/2025.naacl-long.179/)
   - *Did:* confidence-driven inference: send the items the LLM is least sure of to humans, while keeping the estimates valid.
   - *Difference:* **the closest estimator.** You add a third tier (the distilled model) and estimate per community.
5. **Broska, Howes & van Loon (2025).** "The Mixed Subjects Design." *Sociological Methods & Research*. [link](https://journals.sagepub.com/doi/abs/10.1177/00491241251326865)
   - *Did:* PPI-based power analysis and effective sample size for mixing human and LLM data.
   - *Difference:* a way to decide how many gold labels each stratum needs.
6. **Fisch et al. (2024).** "Stratified Prediction-Powered Inference for Hybrid Language Model Evaluation." arXiv. [link](https://arxiv.org/abs/2406.04291)
   - *Did:* stratified PPI, which is more efficient.
   - *Difference:* the template for correcting within community clusters.
7. **Wu & Resnick (2024).** "Calibrate-Extrapolate: Rethinking Prevalence Estimation with Black Box Classifiers." ICWSM. [link](https://arxiv.org/abs/2401.09329)
   - *Did:* estimating how common a label is when the data distribution shifts (UMich).
   - *Difference:* covers estimating proportions when errors differ between communities, which you combine with PPI intervals.

### (d) Reddit political and issue datasets

1. **Baumgartner et al. (2020).** "The Pushshift Reddit Dataset." *ICWSM*. [link](https://ojs.aaai.org/index.php/ICWSM/article/download/7347/7201/)
   - *Did:* the standard Reddit archive.
   - *Difference:* you use its successor, Arctic Shift, whose re-fetch of scores about 36 hours after posting is what makes the vote analysis possible.
2. **Hofmann, Schütze & Pierrehumbert (2022).** "The Reddit Politosphere." *ICWSM*. [link](https://zenodo.org/records/5851729)
   - *Did:* text and networks for 605 political subreddits, 2008–2019, with no stance labels.
   - *Difference:* you cover general subreddits, 2026 data, and issue stance.
3. **Oded (2026).** "Whose Side Are You On? Measuring Stance at Scale for Reddit Discourse Analysis During the Israel-Gaza War." arXiv. [link](https://arxiv.org/abs/2611.18594)
   - *Did:* 1,057 gold labels plus GPT-4o-mini labels, distilled into a classifier and applied to 2.7M comments.
   - *Difference:* **the closest pipeline.** One issue, no per-subreddit estimates, no correction and no error bars.
4. **Coscia & Hohmann (2025/26).** "Multi-Topic Reddit Political User Interactions." Zenodo dataset. [link](https://zenodo.org/records/18183596)
   - *Did:* Llama-3 stance on 7 US issues for users of political subreddits, 2007–2022.
   - *Difference:* **close on scope.** Stance per user, political subreddits only, no human correction and no intervals.
5. **Ali et al. (2025).** "…An Ideological Stance Dataset on Israel-Palestine Reddit Comments." arXiv. [link](https://arxiv.org/abs/2502.00414)
   - *Did:* about 10k human-labeled comments.
   - *Difference:* one issue at the comment level. Yours covers several issues and is evaluated at the community level.

Related newer PPI papers (verified on arXiv): Active Multiple-Prediction-Powered Inference ([2605.08429](https://arxiv.org/abs/2605.08429)), PPI across many tasks ([2605.29249](https://arxiv.org/abs/2605.29249)), Prediction-Powered Smoothing ([2609.20758](https://arxiv.org/abs/2609.20758)), "PPI is the Difference Estimator" ([2603.19160](https://arxiv.org/abs/2603.19160)). To get down to 25 entries, drop #6, #13 and #23.

### The gap

Community-ideology work (Waller & Anderson, Colacrai et al., Cinus et al.) infers lean from behavior or self-labels, usually on one left–right axis. It doesn't measure what communities actually say on specific issues. Reddit stance work has moved to LLM labels plus a distilled model (Oded) or multi-issue LLM stance (Coscia & Hohmann), but stops at comment-level F1 or per-user scores. None of it corrects for LLM error or gives valid error bars for community estimates, even though Egami et al., Baumann et al. and Vallejo Vera & Driggers show those errors change conclusions. PPI-style methods (PPI, PPI++, DSL, confidence-driven inference, stratified PPI) give valid inference but have been shown with one predictor and few groups. As far as we found, this paper would be the first to give multi-issue stance profiles for hundreds of general subreddits with corrected error bars cascaded through human, LLM and distilled-model tiers, plus a said-vs-upvoted comparison.
