# 01: Stance Detection and Ideology Scaling, State of the Art (2023–2026)

*Literature review for "Subreddit Issue Profiles". Compiled 2026-12-05.*

*Verification policy: I checked every paper below against at least one primary listing (ACL Anthology, arXiv, a publisher DOI page, or the authors' PDF). I quote numbers only when I saw them in the source abstract, page, or tables. Anything I could not fully confirm is marked **[unverified detail]**.*

---

## TL;DR

1. **Benchmark F1 has stopped being the bottleneck.** Zero-shot LLM pipelines now reach roughly 80–87 F_avg on P-Stance and about 73 macro-F1 on VAST (COLA, ICWSM 2024). Systematic evaluations, however, find that LLMs do **not** reliably beat fine-tuned small models (Cruickshank & Ng, TIST 2026; Ziems et al., CL 2024). LLM labels distilled into a small model is a standard and defensible pipeline, but it is no longer novel in itself.
2. **Reddit-specific, issue-specific stance resources are thin and appeared only recently.** Israel–Palestine has two 2025–26 Reddit stance datasets: Ali et al. (9,969 comments, κ = 0.93) and Oded (GPT-4o-mini labels distilled into a classifier over 2.7M comments). A Coscia & Hohmann Zenodo release (2025/2026) gives Llama-3 stance on 7 US issues for users in political subreddits. **That release is our closest prior work.** None of these produces *community-level, multi-issue profiles with valid uncertainty.*
3. **Turning comment labels into a subreddit "lean" is a statistics problem that most stance papers ignore.** Classify-and-count is biased under prior shift. Egami et al. (NeurIPS 2023) show that even 80–90%-accurate surrogate labels give biased downstream estimates and invalid confidence intervals. Prediction-powered inference (PPI) and quantification methods fix this, but I found no application of them to community-level stance.
4. **Waller & Anderson (Nature 2021) gives a behavior-only, one-axis-per-concept community embedding.** Its 150-d vectors for about 10k subreddits are public. Follow-ups use it for campaigns, news polarization, and echo chambers. **Nobody has checked whether the partisan axis predicts *issue-specific* text stance, or where issues such as Israel/Palestine and Ukraine break from the left–right axis.**
5. **Dimensionality is an open empirical question, not a settled fact.** Survey research says at least two dimensions, economic and social (Feldman & Johnston 2014), and finds weak issue alignment (Baldassarri & Gelman 2008). Social-media studies find strong issue alignment (Pournaki et al. 2025) and a dominant liberal–conservative axis in the US (Ramaciotti et al. 2024). Reddit's PoliticalCompass self-labels show the two compass axes behave differently (Colacrai et al., WWW 2024). A subreddit × issue matrix would let us test this directly at community scale.

---

## 1. Stance detection on social text

### 1.1 Core benchmarks (what reviewers will expect us to report on or relate to)

- **SemEval-2016 Task 6.** Mohammad, Kiritchenko, Sobhani, Zhu, Cherry. *SemEval 2016.* Tweets labeled favor/against/neither toward 6 targets, including "Legalization of Abortion". Task A is in-target and Task B is a held-out target. Best systems scored 67.82 (A) and 56.28 (B) F. **Relevance:** it established the formulation we use, where the target need not be mentioned (implicit stance). Its abortion target is the closest public benchmark to our abortion issue.
- **P-Stance.** Li, Sosea, Sawant, Nair, Inkpen, Caragea. *Findings of ACL 2021.* 21,574 tweets about Trump, Biden, and Sanders, with a BERTweet baseline of 80.53 macro-F1. Commonly used for cross-target transfer. **Relevance:** it is political but candidate-targeted, not issue-targeted. Useful as an out-of-domain sanity check for our student model.
- **VAST.** Allaway & McKeown. *EMNLP 2020.* A zero-shot stance benchmark with many lexically varied topics (e.g., "a Palestinian state", "guns on campus"). **Relevance:** it is the reference benchmark if we claim zero-shot generalization to new issues.
- **EZ-STANCE.** Zhao & Caragea. *ACL 2024.* 47,316 text–target pairs, about 2.5× VAST, with noun-phrase *and* claim targets and a harder neutral class. They recast zero-shot stance as NLI. **Relevance:** NLI-style "target as hypothesis" formatting is the natural design for a single DeBERTa student that covers all our issues and can accept new ones.
- **MT-CSD (conversational stance).** Niu, Yang, Li, Zhang, Peng, Zhang. *LREC-COLING 2024.* 15,876 **Reddit** instances in multi-turn threads, with 5 targets (Tesla, SpaceX, Trump, Biden, Bitcoin). Their GLAN model reached only 50.47% accuracy. **Relevance:** a reply's stance often depends on its parent, and our pipeline works on Reddit comments, so this is direct evidence that context matters.
- **DEBAGREEMENT.** Pougué-Biyong et al. *NeurIPS Datasets & Benchmarks 2021.* 42,894 Reddit comment–reply pairs labeled agree/neutral/disagree, from r/BlackLivesMatter, r/Brexit, r/climate, r/democrats, and r/Republican. **Relevance:** agreement-with-parent is a cheap auxiliary signal for propagating stance through threads.

### 1.2 LLM-era stance detection (2023–2026)

- **Gilardi, Alizadeh, Kubli. "ChatGPT outperforms crowd workers for text-annotation tasks." *PNAS* 2023.** On n = 6,183 tweets and news items, including a stance task, zero-shot ChatGPT beat MTurk accuracy by about 25 pp on average at under $0.003 per annotation. **Relevance:** the standard citation for using LLMs as annotators. It covers annotation, not validity of downstream aggregates.
- **Ziems, Held, Shaikh, Chen, Zhang, Yang. "Can Large Language Models Transform Computational Social Science?" *Computational Linguistics* 50(1), 2024.** Evaluates 13 LLMs on 25 CSS benchmarks. On classification, LLMs do *not* beat the best fine-tuned models but reach "fair" agreement with humans. They recommend LLMs as one annotator on a human team. **Relevance:** supports our design of an LLM teacher plus a human gold set plus a small student.
- **Cruickshank & Ng. "Prompting and Fine-Tuning Open Source LLMs for Stance Classification." *ACM TIST* 17(4), 2026 (arXiv 2309.13734).** Tests 10 open LLMs with 7 prompting schemes. LLMs are competitive with in-domain supervised models but inconsistent, fine-tuning does not reliably help, and LLMs "do not routinely outperform" smaller supervised models. **Relevance:** justifies spending effort on the student and on calibration rather than on prompts.
- **Lan, Gao, Jin, Li. "Stance Detection with Collaborative Role-Infused LLM-Based Agents" (COLA). *ICWSM 2024* (arXiv 2310.10467).** A multi-agent analysis, debate, and judgment pipeline. Zero-shot F_avg: P-Stance Trump 86.6, Biden 84.0, Sanders 79.7. SemEval Legalization of Abortion 71.0. VAST macro-F1 73.0 (Table 2 of the arXiv HTML). **Relevance:** roughly the ceiling for an expensive teacher. Running it on millions of comments is unaffordable for us, which motivates distillation.
- **Aiyappa, Senthilmani, An, Kwak, Ahn. "Benchmarking zero-shot stance detection with FlanT5-XXL…" arXiv 2403.00236 (2024).** A zero-shot open model matches or beats fine-tuned SOTA on SemEval-2016 and P-Stance. It is sensitive to prompts and decoding and shows a **positivity bias**. **Relevance:** teacher bias is a measurement problem, not just noise.
- **Li, Zhao, Liang, Gui, Wang, Zeng, Liang, Wong, Xu. "Mitigating Biases of LLMs in Stance Detection with Counterfactual Augmented Calibration" (FACTUAL). *NAACL 2025.*** Shows LLM stance labels suffer from sentiment–stance spurious correlation and from *preferences toward particular individuals and topics*. Bias correlates strongly and negatively with accuracy. **Relevance:** critical for Israel/Palestine, where a teacher LLM's topic preference could shift every subreddit estimate in one direction.
- **Akash, Fahmy, Trabelsi. "Can LLMs Address Open-Target Stance Detection?" arXiv 2409.00222 (2024–25).** LLMs generate the target as well as the stance. **Relevance:** a possible way to discover issues automatically later.
- **Gambini, Senette, Fagni, Tesconi. "Evaluating LLMs for user stance detection on X" (Tweets2Stance). *Machine Learning* 2024.** Infers a user's 5-point stance on policy statements from their timeline, using Voting Advice Application answers as ground truth across 9 elections. **Relevance:** the closest template for validating *aggregated* stance against an external ground truth.
- **Burnham. "Stance detection: a practical guide to classifying political beliefs in text." *PSRM* 13(3), 2025.** A political-science guide covering supervised, NLI, and in-context approaches and their validation. **Relevance:** the methods citation political scientists will expect.
- **Surveys:** Pangtey et al., "LLMs Meet Stance Detection: A Survey…" (arXiv 2505.08464, 2025/26). Zhang et al., "A Survey of Stance Detection on Social Media: New Directions and Perspectives" (arXiv 2409.15690, 2024). Gera (first author), "Deep Learning in Stance Detection: A Survey", *ACM Computing Surveys* 58(1), 2025.

### 1.3 Distilling LLMs into small stance models

- **Li & Caragea. "Distilling Calibrated Knowledge for Stance Detection." *Findings of ACL 2023.*** Multi-generation knowledge distillation with dynamic temperature scaling. Soft labels beat hard labels across three stance datasets. **Relevance:** distill the teacher's *probabilities* (e.g., from repeated sampling or verbalized confidence), not argmax labels.
- **Wagner, Behrendt, Ziegele, Harmeling. "The Power of LLM-Generated Synthetic Data for Stance Detection in Online Political Discussions." *ICLR 2025* (arXiv 2406.12480).** Mistral-7B generates synthetic data per debate question, and a BERT-class model fine-tuned on it improves. The paper argues small models are safer to deploy than LLMs because of inconsistency, bias, and adversarial vulnerability. The companion **SQBC** paper (arXiv 2404.08078) uses synthetic data as a query-by-committee oracle for active learning, and training on the actively selected subset beat training on the full dataset. **Relevance:** an active-learning recipe for spending our small human-gold budget.
- **Zhang, Li, Zhang, Xu. "LLM-Driven Knowledge Injection Advances Zero-Shot and Cross-Target Stance Detection." *NAACL 2024 (short).*** LLM-extracted text–target relations are injected into BART. **Relevance:** an alternative to plain label distillation.

### 1.4 Reddit and issue-specific resources (our issues)

- **Ali, Abrar, Hossain, Mridha. "Social media polarization during conflict: Insights from an ideological stance dataset on Israel-Palestine Reddit comments." arXiv 2502.00414 (v2 2026). Published in *Social Network Analysis and Mining* (2026) as "…on Reddit comments".** 9,969 comments from October 2023 to August 2024 across 12 subreddits, mainly r/IsraelPalestine, r/worldnews, and r/Palestine. Labels are Pro-Israel, Pro-Palestine, or Neutral with Fleiss κ = 0.93, and the data are public. In arXiv v2, Mixtral-8x7B with "Scoring + Reflective Re-read" prompting scored macro-F1 0.729, while fine-tuned DistilBERT scored only 0.565. **Relevance:** a ready-made human gold set for our Israel/Palestine issue. The weak small-model result is a warning, and a stronger student (DeBERTa-v3 trained on many teacher labels) should beat it.
- **Oded, Shahar. "Whose Side Are You On? Measuring Stance at Scale for Reddit Discourse Analysis During the Israel-Gaza War." arXiv 2611.18594 (Aug 2026).** (arXiv lists the author as "Shahar Oded" and the PDF header gives "Oded Shahar".) A 1,057-comment single-annotator gold set and about 42k GPT-4o-mini labels, whose weighted-F1 against gold is 0.88. The student is DistilBERT embeddings with an RBF-SVM (weighted-F1 0.7935), applied to about 2.7M comments from 2023–2025. It reports **no per-subreddit aggregates**. **Relevance:** the same teacher-to-student pipeline we plan. It is the most direct baseline, and its gaps (no community aggregation, no uncertainty, single annotator) are where we can differentiate.
- **Chen, He, Burghardt, Zhang, Lerman. "IsamasRed." arXiv 2401.08202 (2024).** About 400k conversations and over 8M comments on the Israel–Hamas conflict (August–November 2023), collected with LLM-generated keywords. It has no stance labels. **Relevance:** an unlabeled corpus and keyword list for retrieving issue-relevant comments.
- **Coscia & Hohmann. "Multi-Topic Reddit Political User Interactions." Zenodo dataset, v1 2025-08, v2 2026-01 (doi:10.5281/zenodo.16875723).** Political subreddits 2007–2022. Each message has a BERTopic topic, Detoxify toxicity, and a **Llama-3 stance** on 7 topics: abortion, climate, gender, guns, health, unauthorized immigration, and racial issues. Users carry weekly per-topic stance plus a PCA first component. **Relevance:** the **closest existing artifact to our idea**, but user- and network-level and restricted to political subreddits. I could not identify its companion paper **[unverified detail]**, so check before claiming novelty. A related method paper: Hohmann, Devriendt, Coscia, "Quantifying ideological polarization on a network using generalized Euclidean distance," *Science Advances* 2023.
- **Sarkar, Wu, Miler, Hoyle, Resnik. "PairScale: Analyzing Attitude Change with Pairwise Comparisons." *Findings of NAACL 2025.*** LLMs extract attitude evidence and then compare pairs. Bradley–Terry turns the comparisons into a *continuous* community attitude score, tracked for two US issues in two Reddit communities from 2016 to 2022 and validated with human judgments. **Relevance:** the strongest prior work on *community-level continuous* issue attitudes on Reddit. It covers few communities and is expensive per comparison, while we target thousands of subreddits with a cheap student.
- **Ukraine/Russia.** Chen & Ferrara, "Tweets in Time of Conflict" (*ICWSM 2023*) has about half a billion tweets but no stance labels. Ai et al., "TweetIntent@Crisis" (*ICWSM 2024*) has 17,854 government-affiliated tweets labeled for intent, not stance. "RUW" (GitHub multi-target/RUW) has 6,000 tweets labeled for multi-target stance and was "under review" **[unverified venue]**. Vysotska et al. (CEUR-WS Vol-4160) cover multilingual Reddit stance on the Ukraine war at a low-profile venue. **Relevance:** no strong Reddit stance benchmark exists for Ukraine, so a human-validated Reddit gold set for it would be a contribution in itself.

### 1.5 From comment labels to community estimates (measurement validity)

- **Egami, Hinck, Stewart, Wei. "Using Imperfect Surrogates for Downstream Inference: Design-based Supervised Learning (DSL)…" *NeurIPS 2023.*** Using LLM labels directly in downstream analyses gives bias and invalid confidence intervals "even with high surrogate accuracy of 80–90%". DSL combines surrogates with a small random gold sample through a doubly robust estimator.
- **Angelopoulos, Bates, Fannjiang, Jordan, Zrnic. "Prediction-powered inference." *Science* 382, 2023.** Gives valid confidence intervals for means and regression coefficients from model predictions plus a small labeled set, with no assumptions about the model. **Relevance for both:** a subreddit's lean is a *mean of stance*, exactly the estimand PPI handles. Per-subreddit gold labels are scarce, which is the open challenge.
- **Quantification and prevalence estimation.** Küçük, "Stance Quantification: Definition of the Problem" (arXiv 2112.13288). Daughton & Paul, "A bootstrapping approach to social media quantification" (*SNAM* 2021). Moreo & Sebastiani, "Tweet sentiment quantification: An experimental re-evaluation" (*PLOS One* 2022). The ICWSM 2023/2024 tutorial "Prevalence Estimation in Social Media Using Black Box Classifiers". **Relevance:** subreddits are a textbook case of label shift. r/IsraelPalestine and r/Palestine have very different priors, so classify-and-count is biased in a predictable direction toward the training prior.

---

## 2. Ideology scaling of communities and users

### 2.1 Waller & Anderson and follow-ups (behavioral community embeddings)

- **Waller & Anderson. "Quantifying social organization and political polarization in online platforms." *Nature* 600:264–268, 2021 (arXiv 2010.00590).** A word2vec-style embedding of communities from co-commenting patterns: 5.1B comments, 10k subreddits, 14 years. Social dimensions such as age, gender, and partisanship are built from seed-pair directions. Findings: a platform-wide polarization event around 2016, rare individual-level polarization, and a shift driven by new users. **Data:** `CSSLab/social-dimensions` releases the 150-d vectors and metadata. **Relevance:** gives us a free behavioral prior and baseline. It measures *who comments where*, not *what they say*, so it cannot see issue stance within a partisan coalition.
- **Raymond, Waller, Anderson. "Measuring Alignment of Online Grassroots Political Communities with Political Campaigns." *ICWSM 2022.*** Applies the embedding to 2020 Democratic primary subreddits and adds temporal embeddings. The dimensions track candidates' *supporters* more than the candidates themselves.
- **Mok, Inzlicht, Anderson. "Echo Tunnels: Polarized News Sharing Online Runs Narrow but Deep." *ICWSM 2023.*** Reddit news sharing looks polarized at the macro level, but most of the effect comes from small hyper-partisan segments.
- **Cirulli, Desiderio, Cimini, Saracco. "Polarization and echo chambers in Reddit's political discourse." arXiv 2510.27467 (2025).** Statistically validated subreddit communities (Democratic, Conservative, and Banned) around 2016.
- **Monti, D'Ignazi, Starnini, De Francisci Morales. "Evidence of Demographic rather than Ideological Segregation in News Discussion on Reddit." *WWW 2023.*** In r/news, users interact *across* ideology more than chance would predict, but segregate by age and income.
- **Cinus, Monti, Bajardi, De Francisci Morales. "Uncovering the Sociodemographic Fabric of Reddit." arXiv 2502.05049 (2025).** Uses more than 850k self-declarations of age, gender, and **partisan affiliation**. Naive Bayes on subreddit activity beats embedding models by up to 19% ROC-AUC, with quantification error below 15%. A version appears to be in *Scientific Reports* (2026) under a different title **[unverified detail]**. **Relevance:** possible user-level partisan ground truth for validating our profiles.
- **Rajadesingan, Budak, Resnick. "Political Discussion is Abundant in Non-political Subreddits (and Less Toxic)." *ICWSM 2021.*** Nearly half of political talk happens in subreddits that are less than 25% political. **Relevance:** profiling only political subreddits would miss most of the signal, which argues for covering thousands of general subreddits.

### 2.2 Text-based scaling (pre-LLM)

- **Wordfish.** Slapin & Proksch, *AJPS* 52(3), 2008. An unsupervised Poisson scaling of word counts that recovers one latent position per document or actor. It is the classic baseline but needs a corpus whose main variation is ideological, which subreddits are not.
- **Rheault & Cochrane. "Word Embeddings for the Analysis of Ideological Placement in Parliamentary Corpora." *Political Analysis* 28(1), 2020.** "Party embeddings" learned alongside word embeddings and validated against manifesto, expert, and roll-call measures. **Relevance:** the template for "subreddit embeddings" learned from text.
- **Kozlowski, Taddy, Evans. "The Geometry of Culture." *ASR* 84(5), 2019.** Antonym-pair directions in embedding space as cultural dimensions. This is the method Waller & Anderson adapted to communities.
- **Vafa, Naidu, Blei. "Text-Based Ideal Points" (TBIP). *ACL 2020.*** An unsupervised Poisson-factorization model that recovers vote-like ideal points from senators' speeches and tweets, with topic-specific ideological word use. **Relevance:** a principled text-only scaling baseline. Its per-topic framing is the closest classical analogue of issue-specific positions.
- **Hofmann, Dong, Pierrehumbert, Schütze. "Modeling Ideological Salience and Framing in Polarized Online Groups with GNNs and Structured Sparsity." *Findings of NAACL 2022* (arXiv 2104.08829).** A minimally supervised method on Reddit networks (600+ groups over 12 years) that separates **salience** (what a group talks about) from **framing** (how it talks about it) for polarized concepts such as abortion. **Relevance:** directly relevant, because our "lean" should separate attention to an issue from position on it.
- **Milbauer, Mathew, Evans. "Aligning Multidimensional Worldviews and Discovering Ideological Differences." *EMNLP 2021.*** Aligns per-community word embeddings across more than 1B comments (about 40% of Reddit activity) to find multi-axis ideological differences. **Relevance:** an earlier argument against a one-dimensional view of Reddit communities.

### 2.3 LLM-based scaling (2023–2025)

- **Wu, Nagler, Tucker, Messing. "Large Language Models Can Be Used to Estimate the Latent Positions of Politicians." arXiv 2303.12057 (2023).** Pairwise LLM comparisons scaled with Bradley–Terry. Produces *issue-specific* scales for senators on gun control and abortion, and the liberal–conservative scale correlates strongly with NOMINATE.
- **O'Hagan & Schein. "Measurement in the Age of LLMs: An Application to Ideological Scaling." arXiv 2312.09203.** Asks the LLM directly for numeric scores of legislators and texts, and finds close agreement with established measures.
- **Le Mens & Gallego. "Positioning Political Texts with LLMs by Asking and Averaging." *Political Analysis* 33(3), 2025.** Asks an LLM where each tweet or sentence stands, then averages to the actor level. Correlations with expert, crowd, and roll-call benchmarks exceed 0.90, across **10 languages**, and the approach beats supervised classifiers trained on large research datasets. **Relevance:** "ask and average" is essentially our aggregation step. Their validation design (actor-level correlation with external benchmarks) is the one to copy.
- **PairScale** (Sarkar et al. 2025, §1.4) is the community-level Reddit instance of this family.

### 2.4 Network and behavioral ideal points

- **Barberá. "Birds of the Same Feather Tweet Together." *Political Analysis* 23(1), 2015.** A Bayesian spatial-following model that infers ideology from which elites a user follows. **Relevance:** the analogue on Reddit is "which subreddits a user comments in", which is what the Waller & Anderson embedding captures.
- **Ramaciotti Morales et al. "Inferring attitudinal spaces in social networks." *SNAM* 13, 2023.** Ramaciotti & Vagena, *ASONAM 2022* (multiple national settings). Ramaciotti, Cassells, Vagena, Cointet, Bailey, "American politics in 3D," *Applied Network Science* 2024. These embed users in *multidimensional* spaces anchored to survey or expert reference frames such as the Chapel Hill Expert Survey (left–right, anti-elite, and others). The US paper notes the "relative dominance of a principal liberal–conservative dimension" and still recovers additional dimensions using text. **Relevance:** the methodological model for anchoring our community axes to external references rather than leaving them as unlabeled PCA components.

### 2.5 Issue-specific and multidimensional ideology: does a 2-axis compass hold?

- **Feldman & Johnston. *Political Psychology* 35(3), 2014.** At least two dimensions, economic and social, are needed to account for US domestic policy preferences, and the two have different determinants.
- **Baldassarri & Gelman. "Partisans without Constraint." *AJS* 114(2), 2008.** In NES data from 1972 to 2004, issue *partisanship* rose but issue *alignment* (correlation between pairs of issues) barely did. **Relevance:** a population that is strongly partisan but weakly constrained is exactly the case where issue-specific profiles carry information a single partisan axis does not.
- **Pournaki, Gaisbauer, Olbrich. "How Influencers and Multipliers Drive Polarization and Issue Alignment on Twitter/X." arXiv 2505.14280 (2025).** On German Twitter, issues are *strongly aligned*, "contrary to what one may expect from surveys", and the alignment is driven by influencers and multipliers. **Relevance:** online alignment may be stronger than offline, which is testable on Reddit.
- **Colacrai, Cinus, De Francisci Morales, Starnini. "Navigating Multidimensional Ideologies with Reddit's Political Compass." *WWW 2024* (arXiv 2401.13656).** Uses self-declared compass flairs over more than 8M comments in r/PoliticalCompass and r/PoliticalCompassMemes, 2020–2022. Users show homophily along the *social* axis but interact across the *economic* axis. **Relevance:** the only Reddit ground truth for a 2-axis compass, although that population is unrepresentative.
- **Lauderdale & Clark. "Scaling Politically Meaningful Dimensions Using Texts and Votes." *AJPS* 58(3), 2014.** Uses topic models over metadata to estimate *issue-specific* ideal points. **Shin, "Measuring Issue Specific Ideal Points from Roll Call Votes" (IssueIRT, working paper, Oct 2025)** fits a multidimensional IRT model and projects onto issue axes, finding that polarization trends differ across 33 issues. **Relevance:** IRT machinery to adapt. Replace legislators with subreddits and roll calls with comment stances, and we get "issue-specific ideal points for communities".
- **Röttger et al. "Political Compass or Spinning Arrow?" *ACL 2024.*** LLM answers to the Political Compass Test change depending on how the model is forced to answer and lack paraphrase robustness. **Relevance:** a caution against using an LLM's own "compass" judgments as labels. Label specific, concrete issue stances instead.

**Synthesis.** The evidence points to a dominant partisan axis in US online data plus real but weaker extra dimensions. Foreign-policy issues (Israel/Palestine, Ukraine/Russia) are the most plausible places where communities break from the left–right axis. No one has measured this at the level of thousands of communities with issue-specific text stance. That measurement is the scientific core available to us.

---

## 3. Multilingual stance (brief)

- **X-Stance.** Vamvas & Sennrich, *SwissText/KONVENS 2020.* 67k comments in German, French, and Italian on more than 150 Swiss political questions. A single model handles all issues by prepending the question as text ("Do you support X?"). The cross-lingual and cross-target baseline uses multilingual BERT. This is the same target-as-text design we would use for a multi-issue DeBERTa student.
- **Hardalov, Arora, Nakov, Augenstein. "Few-Shot Cross-Lingual Stance Detection with Sentiment-Based Pre-Training." *AAAI 2022.*** Covers 15 datasets in 12 languages using pattern-exploiting training with a label encoder.
- **Le Mens & Gallego (2025)** validated LLM ask-and-average scaling in 10 languages.
- **Implication:** mDeBERTa or XLM-R students are feasible later. Only expand to non-English subreddits after the English pipeline is validated; it is an extension, not a core contribution.

---

## 4. Design implications for this project

1. Write the student input as **(issue hypothesis, parent context, comment)**, NLI-style (EZ-STANCE, X-Stance). Distill **soft** teacher probabilities (Li & Caragea 2023).
2. Use ≥2 teacher LLMs plus **counterfactual target-swap probes** to measure teacher topic bias (Li et al. 2025) before distilling.
3. Report subreddit lean as a **PPI/DSL-corrected prevalence with confidence intervals**, not classify-and-count. Stratify the human gold set by subreddit type.
4. Separate **salience** (share of on-issue comments) from **position** (stance among on-issue comments), following Hofmann et al. 2022.
5. Never use a partisan or compass axis *as* the score (CLAUDE.md). Use such axes only as external validation, and run user-level validation (self-declared flairs) in memory, saving only aggregate metrics. Validate externally against: the Waller & Anderson partisan axis (public vectors), Reddit self-declared partisanship (Cinus et al.), and PoliticalCompass flairs (Colacrai et al.). For Israel/Palestine, use Ali et al.'s gold set.

---

## 5. Open gaps we could fill (ranked by novelty × feasibility; ~1 GPU, ~$500)

| # | Research question | Novelty | Feasibility | Why it is open |
|---|---|---|---|---|
| **1** | **Behavior vs. text, issue by issue.** How well does a subreddit's position on the Waller & Anderson partisan axis predict its *text-measured* stance on each issue? Which issues and communities are off-axis? What is the effective dimensionality of the subreddit × issue matrix (factor analysis or IRT; does a 2-axis compass suffice)? | High | High (embeddings are public; the student model is cheap) | W&A measure *who is there*, while stance papers measure *what is said*. No one has crossed them at ~10k-community scale (§2.1, §2.5). Directly answers "does the compass hold?" for communities. |
| **2** | **Valid community-level stance estimates from distilled LLM labels.** How biased is classify-and-count subreddit lean under label shift? How much do PPI, DSL, or quantification (e.g., adjusted classify-and-count) reduce error? How many human labels per stratum give a target CI width? Does teacher topic bias pass through distillation into aggregate bias? | High (method plus benchmark) | High (gold labeling of ~1–2k comments plus API teacher fits in $500) | Egami et al. and PPI exist but have not been applied to stance aggregation across communities. Oded 2026 and Ali 2025 stop at comment-level F1 (§1.4–1.5). This is a clean ML or measurement paper. |
| **3** | **Expressed vs. endorsed stance (votes as signal).** Does weighting stance by comment score shift a subreddit's lean relative to raw comment counts? Can a per-subreddit model of score given stance reveal what the community *rewards* rather than what individuals *say*? | High | Medium (net scores only, vote fuzzing, time and visibility confounds; needs careful controls such as within-thread comparisons) | Vote studies on Reddit address norms and discourse style (Papakyriakopoulos et al. CHI 2023; Goyal et al. 2025) but not issue stance. This is a unique Reddit signal that the user's brief already highlights. |
| 4 | **Who drives issue shifts after shocks?** Following W&A's decomposition, are post-October-7, 2023 changes in subreddit Israel/Palestine stance driven by user replacement or by within-user change? | High | Medium (needs per-user longitudinal data; under CLAUDE.md privacy rules 1 and 6, only cohort-level aggregates such as "new vs. returning authors" may be saved) | W&A did this for partisanship only. Issue-level temporal decomposition is open. |
| 5 | **Context-aware Reddit stance.** How much does adding parent-comment context or agreement signals (DEBAGREEMENT-style) improve student accuracy on replies, given that MT-CSD accuracy is about 50%? | Medium | High | An incremental but solid ablation that strengthens paper 1 or 2. |
| 6 | **Cheap issue onboarding.** How many teacher labels does an NLI-style student need to add a new issue at fixed F1, compared with zero-shot? | Medium-low | High | Partly covered by the EZ-STANCE and X-Stance lines of work. |
| 7 | **Ukraine/Russia Reddit gold set.** A human-validated Reddit stance benchmark for Ukraine/Russia. | Medium | Medium (annotation cost) | Existing resources are Twitter, unlabeled, or low-profile (§1.4). |

**Main risk to novelty:** the Coscia & Hohmann Zenodo dataset (user-level, 7 issues, Llama-3 stance, political subreddits only) and PairScale (continuous community attitudes, few communities). Before committing to gap 1, find and read Coscia & Hohmann's companion paper. Our differentiation is (a) ~10k general subreddits rather than political ones only, (b) foreign-policy issues, (c) comparison against a behavioral embedding, and (d) valid uncertainty.

---

## References

**Stance benchmarks and datasets**
- Mohammad, S., Kiritchenko, S., Sobhani, P., Zhu, X., Cherry, C. (2016). SemEval-2016 Task 6: Detecting Stance in Tweets. *SemEval*. https://aclanthology.org/S16-1003/
- Li, Y., Sosea, T., Sawant, A., Nair, A. J., Inkpen, D., Caragea, C. (2021). P-Stance. *Findings of ACL-IJCNLP*. https://doi.org/10.18653/v1/2021.findings-acl.208
- Allaway, E., McKeown, K. (2020). Zero-Shot Stance Detection: A Dataset and Model using Generalized Topic Representations. *EMNLP*. https://aclanthology.org/2020.emnlp-main.717/ (arXiv 2010.03640)
- Zhao, C., Caragea, C. (2024). EZ-STANCE. *ACL*. https://aclanthology.org/2024.acl-long.838/
- Niu, F., et al. (2024). A Challenge Dataset and Effective Models for Conversational Stance Detection (MT-CSD). *LREC-COLING*. https://aclanthology.org/2024.lrec-main.11/ (arXiv 2403.11145)
- Pougué-Biyong, J., et al. (2021). DEBAGREEMENT. *NeurIPS Datasets & Benchmarks*. https://datasets-benchmarks-proceedings.neurips.cc/paper/2021/file/6f3ef77ac0e3619e98159e9b6febf557-Paper-round2.pdf
- Ali, H. J., Abrar, A., Hossain, S. M. H., Mridha, M. F. (2025/2026). Social media polarization during conflict… Israel-Palestine Reddit comments. arXiv 2502.00414; *SNAM* 2026, https://link.springer.com/article/10.1007/s13278-026-01604-5
- Oded, S. (2026). Whose Side Are You On? Measuring Stance at Scale for Reddit Discourse Analysis During the Israel-Gaza War. arXiv 2611.18594. https://arxiv.org/abs/2611.18594
- Chen, K., He, Z., Burghardt, K., Zhang, J., Lerman, K. (2024). IsamasRed. arXiv 2401.08202. https://arxiv.org/abs/2401.08202
- Coscia, M., Hohmann, M. (2025/2026). Multi-Topic Reddit Political User Interactions [dataset]. Zenodo. https://doi.org/10.5281/zenodo.16875723
- Chen, E., Ferrara, E. (2023). Tweets in Time of Conflict. *ICWSM*. https://ojs.aaai.org/index.php/ICWSM/article/view/22208
- Ai, L., et al. (2024). TweetIntent@Crisis. *ICWSM*. https://zenodo.org/records/10499589
- RUW multi-target Russia–Ukraine stance dataset (venue unverified). https://github.com/multi-target/RUW
- Vysotska, V., et al. A multilingual analysis for political stance and manipulative language in Reddit comments on the Ukraine war. CEUR-WS Vol-4160. https://ceur-ws.org/Vol-4160/paper21.pdf
- Vamvas, J., Sennrich, R. (2020). X-Stance. *SwissText/KONVENS*. https://arxiv.org/abs/2003.08385

**LLM-era stance, annotation, and distillation**
- Gilardi, F., Alizadeh, M., Kubli, M. (2023). ChatGPT outperforms crowd workers for text-annotation tasks. *PNAS* 120(30). https://doi.org/10.1073/pnas.2305016120
- Ziems, C., Held, W., Shaikh, O., Chen, J., Zhang, Z., Yang, D. (2024). Can LLMs Transform Computational Social Science? *Computational Linguistics* 50(1). https://aclanthology.org/2024.cl-1.8/
- Cruickshank, I. J., Ng, L. H. X. (2026). Prompting and Fine-Tuning Open Source LLMs for Stance Classification. *ACM TIST* 17(4). https://doi.org/10.1145/3725816 (arXiv 2309.13734)
- Lan, X., Gao, C., Jin, D., Li, Y. (2024). Stance Detection with Collaborative Role-Infused LLM-Based Agents. *ICWSM*. https://arxiv.org/abs/2310.10467
- Aiyappa, R., Senthilmani, S., An, J., Kwak, H., Ahn, Y.-Y. (2024). Benchmarking zero-shot stance detection with FlanT5-XXL. arXiv 2403.00236. https://arxiv.org/abs/2403.00236
- Li, A., Zhao, J., Liang, B., et al. (2025). Mitigating Biases of LLMs in Stance Detection with Counterfactual Augmented Calibration. *NAACL*. https://aclanthology.org/2025.naacl-long.362/
- Akash, A. U., Fahmy, A., Trabelsi, A. (2024). Can LLMs Address Open-Target Stance Detection? arXiv 2409.00222. https://arxiv.org/abs/2409.00222
- Gambini, M., Senette, C., Fagni, T., Tesconi, M. (2024). Evaluating LLMs for user stance detection on X. *Machine Learning*. https://link.springer.com/article/10.1007/s10994-024-06587-y
- Burnham, M. (2025). Stance detection: a practical guide to classifying political beliefs in text. *PSRM* 13(3). https://www.cambridge.org/core/journals/political-science-research-and-methods/article/stance-detection-a-practical-guide-to-classifying-political-beliefs-in-text/E227E746BD7D9751526DA0EC2C378787
- Li, Y., Caragea, C. (2023). Distilling Calibrated Knowledge for Stance Detection. *Findings of ACL*. https://aclanthology.org/2023.findings-acl.393/
- Wagner, S. S., Behrendt, M., Ziegele, M., Harmeling, S. (2025). The Power of LLM-Generated Synthetic Data for Stance Detection in Online Political Discussions. *ICLR*. https://arxiv.org/abs/2406.12480
- Wagner, S. S., et al. (2024). SQBC: Active Learning using LLM-Generated Synthetic Data for Stance Detection. arXiv 2404.08078. https://arxiv.org/abs/2404.08078
- Zhang, Z., Li, Y., Zhang, J., Xu, H. (2024). LLM-Driven Knowledge Injection Advances Zero-Shot and Cross-Target Stance Detection. *NAACL (short)*. https://aclanthology.org/2024.naacl-short.32/
- Pangtey, L., et al. (2025). LLMs Meet Stance Detection: A Survey. arXiv 2505.08464. https://arxiv.org/abs/2505.08464
- Zhang, B., et al. (2024). A Survey of Stance Detection on Social Media. arXiv 2409.15690. https://arxiv.org/abs/2409.15690
- Gera, P. (first author) (2025). Deep Learning in Stance Detection: A Survey. *ACM Computing Surveys* 58(1). https://doi.org/10.1145/3744641
- Hardalov, M., Arora, A., Nakov, P., Augenstein, I. (2022). Few-Shot Cross-Lingual Stance Detection with Sentiment-Based Pre-Training. *AAAI*. https://arxiv.org/abs/2109.06050

**Measurement and aggregation**
- Egami, N., Hinck, M., Stewart, B. M., Wei, H. (2023). Using Imperfect Surrogates for Downstream Inference (DSL). *NeurIPS*. https://proceedings.neurips.cc/paper_files/paper/2023/hash/d862f7f5445255090de13b825b880d59-Abstract-Conference.html
- Angelopoulos, A. N., Bates, S., Fannjiang, C., Jordan, M. I., Zrnic, T. (2023). Prediction-powered inference. *Science* 382(6671). https://doi.org/10.1126/science.adi6000
- Küçük, D. (2021). Stance Quantification: Definition of the Problem. arXiv 2112.13288. https://arxiv.org/abs/2112.13288
- Daughton, A. R., Paul, M. J. (2021). A bootstrapping approach to social media quantification. *SNAM*. https://link.springer.com/article/10.1007/s13278-021-00760-0
- Moreo, A., Sebastiani, F. (2022). Tweet sentiment quantification: An experimental re-evaluation. *PLOS One*. https://doi.org/10.1371/journal.pone.0263449
- Prevalence Estimation in Social Media Using Black Box Classifiers (ICWSM 2023/2024 tutorial). https://avalanchesiqi.github.io/prevalence-estimation-tutorial/

**Community and ideology scaling**
- Waller, I., Anderson, A. (2021). Quantifying social organization and political polarization in online platforms. *Nature* 600. https://doi.org/10.1038/s41586-021-04167-x (arXiv 2010.00590; data: https://github.com/CSSLab/social-dimensions)
- Raymond, C., Waller, I., Anderson, A. (2022). Measuring Alignment of Online Grassroots Political Communities with Political Campaigns. *ICWSM*. http://www.cs.utoronto.ca/~ashton/pubs/reddit-grassroots-comms-icwsm2022.pdf
- Mok, L., Inzlicht, M., Anderson, A. (2023). Echo Tunnels. *ICWSM*. https://www.cs.toronto.edu/~ashton/pubs/echo_tunnels_icwsm23.pdf
- Cirulli, D., Desiderio, A., Cimini, G., Saracco, F. (2025). Polarization and echo chambers in Reddit's political discourse. arXiv 2510.27467. https://arxiv.org/abs/2510.27467
- Monti, C., D'Ignazi, J., Starnini, M., De Francisci Morales, G. (2023). Evidence of Demographic rather than Ideological Segregation in News Discussion on Reddit. *WWW*. https://doi.org/10.1145/3543507.3583468
- Cinus, F., Monti, C., Bajardi, P., De Francisci Morales, G. (2025). Uncovering the Sociodemographic Fabric of Reddit. arXiv 2502.05049. https://arxiv.org/abs/2502.05049
- Rajadesingan, A., Budak, C., Resnick, P. (2021). Political Discussion is Abundant in Non-political Subreddits (and Less Toxic). *ICWSM*. https://doi.org/10.1609/icwsm.v15i1.18081
- Colacrai, E., Cinus, F., De Francisci Morales, G., Starnini, M. (2024). Navigating Multidimensional Ideologies with Reddit's Political Compass. *WWW*. https://doi.org/10.1145/3589334.3645606
- Hofmann, V., Dong, X., Pierrehumbert, J., Schütze, H. (2022). Modeling Ideological Salience and Framing in Polarized Online Groups… *Findings of NAACL*. https://aclanthology.org/2022.findings-naacl.41/
- Milbauer, J., Mathew, A., Evans, J. (2021). Aligning Multidimensional Worldviews and Discovering Ideological Differences. *EMNLP*. https://aclanthology.org/2021.emnlp-main.396/
- Hohmann, M., Devriendt, K., Coscia, M. (2023). Quantifying ideological polarization on a network using generalized Euclidean distance. *Science Advances*. https://doi.org/10.1126/sciadv.abq2044
- Sarkar, R., Wu, P. Y., Miler, K., Hoyle, A., Resnik, P. (2025). PairScale: Analyzing Attitude Change with Pairwise Comparisons. *Findings of NAACL*. https://aclanthology.org/2025.findings-naacl.94/
- Slapin, J. B., Proksch, S.-O. (2008). A Scaling Model for Estimating Time-Series Party Positions from Texts. *AJPS* 52(3). https://ideas.repec.org/a/wly/amposc/v52y2008i3p705-722.html
- Rheault, L., Cochrane, C. (2020). Word Embeddings for the Analysis of Ideological Placement in Parliamentary Corpora. *Political Analysis* 28(1). https://www.cambridge.org/core/journals/political-analysis/article/abs/word-embeddings-for-the-analysis-of-ideological-placement-in-parliamentary-corpora/017F0CEA9B3DB6E1B94AC36A509A8A7B
- Kozlowski, A. C., Taddy, M., Evans, J. A. (2019). The Geometry of Culture. *ASR* 84(5). https://doi.org/10.1177/0003122419877135
- Vafa, K., Naidu, S., Blei, D. (2020). Text-Based Ideal Points. *ACL*. https://aclanthology.org/2020.acl-main.475/
- Wu, P. Y., Nagler, J., Tucker, J. A., Messing, S. (2023). LLMs Can Be Used to Estimate the Latent Positions of Politicians. arXiv 2303.12057. https://arxiv.org/abs/2303.12057
- O'Hagan, S., Schein, A. (2023). Measurement in the Age of LLMs: An Application to Ideological Scaling. arXiv 2312.09203. https://arxiv.org/abs/2312.09203
- Le Mens, G., Gallego, A. (2025). Positioning Political Texts with LLMs by Asking and Averaging. *Political Analysis* 33(3). https://www.cambridge.org/core/journals/political-analysis/article/positioning-political-texts-with-large-language-models-by-asking-and-averaging/BB17F58E7329B53BC4B5F4065C7E00FF
- Barberá, P. (2015). Birds of the Same Feather Tweet Together. *Political Analysis* 23(1). https://doi.org/10.1093/pan/mpu011
- Ramaciotti Morales, P., et al. (2023). Inferring attitudinal spaces in social networks. *SNAM* 13. https://link.springer.com/article/10.1007/s13278-022-01013-4
- Ramaciotti, P., Vagena, Z. (2022). Embedding Social Graphs from Multiple National Settings in Common Empirical Opinion Spaces. *ASONAM*. https://doi.org/10.1109/ASONAM55673.2022.10068567
- Ramaciotti, P., Cassells, D., Vagena, Z., Cointet, J.-P., Bailey, M. (2024). American politics in 3D. *Applied Network Science*. https://link.springer.com/article/10.1007/s41109-023-00608-w
- Lauderdale, B. E., Clark, T. S. (2014). Scaling Politically Meaningful Dimensions Using Texts and Votes. *AJPS* 58(3). https://doi.org/10.1111/ajps.12085
- Shin, S. (2025). Measuring Issue Specific Ideal Points from Roll Call Votes (working paper). https://sooahnshin.com/issueirt.pdf
- Feldman, S., Johnston, C. (2014). Understanding the Determinants of Political Ideology: Implications of Structural Complexity. *Political Psychology* 35(3). https://doi.org/10.1111/pops.12055
- Baldassarri, D., Gelman, A. (2008). Partisans without Constraint. *AJS* 114(2). https://doi.org/10.1086/590649
- Pournaki, A., Gaisbauer, F., Olbrich, E. (2025). How Influencers and Multipliers Drive Polarization and Issue Alignment on Twitter/X. arXiv 2505.14280. https://arxiv.org/abs/2505.14280
- Röttger, P., Hofmann, V., Pyatkin, V., Hinck, M., Kirk, H. R., Schütze, H., Hovy, D. (2024). Political Compass or Spinning Arrow? *ACL*. https://aclanthology.org/2024.acl-long.816/

**Votes and norms (for gap 3)**
- Papakyriakopoulos, O., Engelmann, S., Winecoff, A. (2023). Upvotes? Downvotes? No Votes? *CHI*. https://doi.org/10.1145/3544548.3580644
- Goyal, A., Lambert, C., Jain, Y., Chandrasekharan, E. (2025). Uncovering the Internet's Hidden Values… Highly-Upvoted Content on Reddit. arXiv 2410.13036. https://arxiv.org/abs/2410.13036
