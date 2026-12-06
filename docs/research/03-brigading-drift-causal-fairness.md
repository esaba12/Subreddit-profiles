# 03 — Brigading, Temporal Drift, Causal Designs, Evaluation and Ethics

*Literature track for "Subreddit Issue Profiles". Compiled 2026-12-05. Every citation below was checked against a publisher, arXiv, ACL Anthology, AAAI/ACM or official page (URLs in References). Numbers are quoted only as they appear in the sources. Items marked [journalism] or [unverified claim] are not peer-reviewed.*

## TL;DR

- **Scores do not measure endorsement directly.** Reddit fuzzes displayed counts (Reddiquette calls vote polls unreliable for this reason). Herding is strong: one random early upvote raised final ratings 25% (Muchnik et al. 2013); a negative early vote cut Reddit comment scores 37.4% (Glenski & Weninger 2017); 73% of votes in one log study came without viewing content. Estimate any vote–text gap **within threads**, controlling for timing and exposure.
- **Archive scores are snapshots taken at retrieval time.** Arctic Shift records `retrieved_on` and, since 2023-11, re-fetches every item ~36 h later, overwriting `score`/`ups`/`upvote_ratio`. Harmonise the lag before comparing communities or periods.
- **Brigading is concentrated and detectable.** <1% of communities start 74% of conflicts (Kumar et al. 2018); coordinated voting has been detected from vote counts alone (Jeong et al. 2020).
- **Shifts in community stance are often driven by who is present, not by people changing their minds.** Reddit's 2016 polarization was driven disproportionately by new users (Waller & Anderson 2021). Our Oct 7 design must split shifts into composition vs within-user change.
- **Measurement validity is the main risk.** Temporal misalignment, prior shift (minority views under-counted), dialect/identity-term bias; LLM surrogate labels bias downstream estimates even at 80–90% accuracy. Use calibrated quantification plus design-based correction.
- **Ethics are binding, not optional.** Under CJEU C-252/21, Art. 9 GDPR applies regardless of an inference's correctness or the controller's intent; Reddit removed "guilt-by-association" auto-bans in March 2026. Outputs must never become a Masstagger-style membership blocklist.

---

## 1. Brigading, coordinated behavior, and what scores measure

### 1.1 Inter-community conflict and mobilization

- **Kumar, Hamilton, Leskovec, Jurafsky (WWW 2018), "Community Interaction and Conflict on the Web."** Studies 36,000 subreddits, where users of one community are "mobilized by negative sentiment" (via cross-links) to comment in another. Fewer than 1% of communities start 74% of conflicts. Conflicts are initiated by highly active members but carried out by less active ones. They form echo chambers and reduce target-community activity over the long run. *Relevance:* negative-sentiment cross-links are our best observable weak label for "a brigade was possible here."
- **Datta & Adar (ICWSM 2019), "Extracting Inter-community Conflicts in Reddit."** Builds a subreddit conflict network from how users are "sanctioned and rewarded", i.e. votes on users who are foreign to a community, and finds that conflict focus shifts over time. *Relevance:* precedent for votes-on-outsiders as a conflict signal.
- **Russo, Horta Ribeiro, West (ICWSM 2024), "Stranger Danger!"** Uses text-based causal inference. Receiving a comment from a fringe-community member raises the chance of joining that fringe community by up to 4.2 pp versus matched users, and by 5 pp more when the interaction is toxic. *Relevance:* contact changes membership — the composition confound in §3.
- **Xia, Monti, Keller, Kivelä (ICWSM 2025), "Integrated or Segregated?"** After a cross-party reply, users do not significantly increase out-party subreddit activity, except in nested replies. Their in-party activity does increase, but by about as much as after a same-party reply.
- **Krohn & Weninger (arXiv 2203.10155).** Subreddit links drive activity in the referenced subreddit but are also created in response to it — reverse causality if links are our treatment.

### 1.2 Coordinated inauthentic behavior and vote manipulation

- **Jeong, Kang, Moon (ICWSM 2020), Naver News.** A classifier that uses **only up/down vote counts** flags comment threads hit by coordinated voting, and finds more than ten thousand likely-manipulated threads over six years. *Relevance:* closest precedent; transfers partly, since dumps expose `score` and sometimes `ups`/`upvote_ratio`.
- **Cinus, Minici, Luceri, Ferrara (WWW 2025)** on cross-platform coordinated inauthentic activity before the 2024 US election, and **Pilaud & McCulloh (arXiv 2025)** on r/Sino and r/China, which combines co-participation networks with behavioral anomalies such as account age and karma distribution.
- **"Unmasking Brigading" (IEEE TEMSMET 2025).** Uses hyperlink graphs, downvote bursts and sentiment alignment. Low-citation; a feature list at best.
- **Platform ground truth.** Reddit's help center defines vote manipulation to include "coordinated voting with an organized group of people (or bots)". The July–Dec 2024 Transparency Report puts content manipulation at 0.7% of admin removals. There are no public labels at the item level.
- **[journalism] Israel/Palestine moderation networks.** Pirate Wires (Feb 2025) and NPOV allege that a network around r/Palestine coordinated cross-subreddit moderation and "vote brigading". Contested, not peer-reviewed: motivation, not labels.

### 1.3 What a Reddit score is

- **Muchnik, Aral, Taylor (Science 2013).** A randomized single up- or down-vote on comments at a social news site. Positive treatment raised the likelihood of further positive ratings by 32% and final ratings by 25% on average. Negative treatment was corrected; herding was topic-dependent.
- **Glenski & Weninger (ACM TIST 2017), Reddit field experiments.** Positive treatment: +11.02% final score for posts, no effect for comments. Negative treatment: −5.15% for posts and −37.4% for comments.
- **Glenski, Pennycuff, Weninger (2017), "Consumers and Curators."** Logs from 309 users show that 73% of posts were rated without viewing the content.
- **Tausczik & Cupani (working paper).** Uses the moderator option, introduced in 2013, to hide comment scores for a set time as exogenous variation across 68 matched subreddits. *Relevance:* score-hiding is a ready-made herding moderator.
- **Duguay (Social Science Computer Review 2022), "Read it on Reddit."** Across immigration, macroeconomics and defense, upvotes/downvotes "illustrate a far greater diversity of opinion" than comments alone. *Relevance:* closest prior evidence that votes and text diverge — and that the gap can be organic (lurkers), not brigades.
- **Papakyriakopoulos, Engelmann, Winecoff (CHI 2023).** Uses DiD on 155M comments from 55 political subreddits (2010–2018) to link reaction mechanisms to deliberative, civic or demagogic rhetoric. **Guimarães et al. (ICWSM 2019)** split "controversy" into *disputes, disruptions and discrepancies* using votes, replies and sentiment. A direct conceptual ancestor of our divergence score.
- **Weld, Glenski, Althoff (ICWSM 2021).** Rates political bias of 550M links across more than 100,000 communities. Right-leaning communities show 105% more variance in source bias. *Relevance:* external link-based lean for convergent validity (validation only — CLAUDE.md forbids a hard-coded left/right axis in scoring).
- **Data mechanics.** Reddiquette says polls by vote "are not reliable because of vote fuzzing". Reddit's help center says vote counts are hidden for a period after creation to prevent manipulation. Pushshift (Baumgartner et al., ICWSM 2020) and Arctic Shift record `retrieved_on`. Arctic Shift has re-fetched with a ~36 h delay since 2023-11 and stores `_meta.retrieved_2nd_on`. Pre-2023 Pushshift lags vary.

## 2. Temporal drift

- **Röttger & Pierrehumbert (Findings EMNLP 2021).** On Reddit comments, temporal adaptation of BERT helps masked language modelling, and temporal fine-tuning helps downstream classification. Time-and-domain adaptation does not beat domain-only adaptation.
- **Luu et al. (NAACL 2022), "Time Waits for No One!"** Across 8 tasks, temporal misalignment hurts more than previously reported. Continued pretraining gives small gains compared with fine-tuning on target-period labels. *Implication:* re-label a small sample in each period. Do not rely on unlabeled adaptation.
- **Mu, Jin, Bontcheva, Song (LREC-COLING 2024).** For COVID-vaccine stance, chronological splits "significantly reduce" accuracy compared with random splits. **Mu et al. (Findings EACL 2023)** show that random splits overestimate rumor-detection performance. *Implication:* all our model selection should use chronological splits.
- **Conflict-specific Reddit corpora.** IsamasRed (Chen et al., ICWSM 2024) has about 400,000 conversations and more than 8M comments from Aug–Nov 2023. Oded (arXiv 2611.18594, 2026) built an LLM-assisted stance instrument (weighted F1 = 0.88 versus held-out humans), distilled it to DistilBERT+SVM (weighted F1 = 0.7935), and applied it to about 2.7M comments from 2023–2025. That is almost exactly our label-distillation pipeline for one issue. Guerra et al. (arXiv 2024) find lexicon "extremism" peaks aligned with war events. For Ukraine: Zhu et al. (arXiv 2022) built a 12-subreddit dataset with over 300k posts and 8M comments, and Hanley, Kumar, Durumeric (arXiv) report that 39.6% of r/Russia comments matched pro-Russian state-media narratives.
- **Change-point detection.** Truong, Oudre, Vayatis (Signal Processing 2020) review offline methods (cost, search method, penalty) and provide the `ruptures` library. Use it to find data-driven break dates per subreddit × issue series, rather than assuming Oct 7 is the only break.

## 3. Causal designs: events, moderation, migration, selection vs influence

- **Bans.** Chandrasekharan et al. (CSCW 2017) studied the 2015 ban of r/fatpeoplehate and r/CoonTown using more than 100M posts and comments. Users who stayed cut hate-speech use by at least 80%, and receiving subreddits did not inherit the problem.
- **Quarantine.** Chandrasekharan, Jhaver, Bruckman, Gilbert (TOCHI 2022) studied r/TheRedPill and r/The_Donald using 85M posts. Newcomer influx fell 79.5% and 58% respectively, while existing users' misogyny and racism were unaffected.
- **Sequence of interventions.** Trujillo & Cresci (CSCW 2022) looked at r/The_Donald's quarantine, restriction and ban using more than 15M posts. Activity fell but toxicity rose, and the restriction had stronger effects than the quarantine.
- **Migration and spillover.** Horta Ribeiro et al. (CSCW 2021) found that after migrating off Reddit, activity dropped on the new platforms, but r/The_Donald users showed more signals of toxicity and radicalization. Russo et al. (ICWSM 2023) used DiD on about 70,000 co-active users and found that participating in fringe platforms increased antisocial behavior back on Reddit.
- **Selection vs influence.** Waller & Anderson (Nature 2021) used community embeddings over 5.1B comments, 10K communities and 14 years. The 2016 shift was "disproportionately driven by the arrival of new users", and individual-level polarization was rare. Their public 150-dimensional embeddings fit directly into our community-embedding component. Rizoiu et al. (arXiv 2026, r/Brexit) find survivorship bias: persuadable users disengage, and prior polarity is the dominant predictor of future polarity. Koshy et al. (arXiv 2026) find socialization is bidirectional (112 subreddits). Attanasio et al. (arXiv 2025/26) find selection rather than amplification after r/conspiracy's Epstein visibility shock.
- **Estimators.** Use Callaway & Sant'Anna (J. Econometrics 2021) for staggered or conditional-parallel-trends DiD, and synthetic DiD (Arkhangelsky et al., AER 2021) when there are few treated communities and long pre-periods.

## 4. Evaluation and fairness

- **Dialect and identity terms.** In Sap et al. (ACL 2019), AAE tweets were "up to two times more likely" to be labelled offensive; Dixon et al. (AIES 2018) measure unintended bias with identity-term test sets. Risk for us: "Jewish", "Muslim", "Palestinian", "Zionist" or "Ukrainian" acting as stance shortcuts.
- **Functional tests.** HateCheck (Röttger et al., ACL 2021) defines 29 functionalities, including negation, counter-speech, quoting and reclaimed slurs. Build an issue-stance analogue (§5.3).
- **Sarcasm.** SARC (Khodak et al., LREC 2018) contains 1.3M self-labelled sarcastic Reddit statements. Stress test: sarcasm inverts stance.
- **Proportions, calibration and minority viewpoints.** Card & Smith (NAACL 2018): calibration is central to estimating proportions; classify-and-count is biased under prior shift — exactly the subreddit-to-subreddit case, under-counting minority stances in lopsided communities. Egami et al. (NeurIPS 2023, DSL) show that using LLM surrogate labels directly in downstream regressions gives "substantial bias and invalid confidence intervals, even with high surrogate accuracy of 80–90%". Remedy: doubly-robust combination with a random gold sample.

## 5. Concrete measurement designs

### 5.1 Vote–text divergence (VTD): definition

For subreddit *s*, issue *k* and period *t*, let *ŝ_i ∈ [−1, 1]* be the calibrated stance of comment *i*, set to 0 or excluded if off-issue.

1. **Text lean** *T_skt*: calibrated, DSL-corrected mean stance with one vote per comment (or per hashed author, to curb prolific users), with CI.
2. **Endorsement premium** *β_skt*: fit a within-thread model on comments in issue threads,
   `y_i = α_thread(i) + β_skt · ŝ_i + γ·X_i + ε_i`.
   Here `y_i` is the rank-normalised score within the thread, or log(1+score−min), observed at a **fixed retrieval lag** (Arctic Shift's 36 h re-fetch since 2023-11; restrict earlier data to comparable lags or model the lag). `X_i` holds the minutes between parent post and comment, depth, sibling count at entry, length, `score_hidden`/hide window, the author's tenure in *s*, and an "is OP" flag. Thread fixed effects absorb post-level exposure (the main herding/position confound).
3. **VTD_skt** = β_skt on the same stance scale. The naive vote-weighted mean minus *T_skt* is reported only alongside β (raw weights are herding-dominated).

**Interpretation guardrail:** a nonzero VTD has three explanations: (a) voters differ from commenters (lurkers, the Duguay pattern); (b) herding or ranking artifacts; (c) coordinated manipulation. Only (c) is brigading, so present VTD as an *audience–author gap*, and build a separate brigading indicator from signatures (a) and (b) do not produce.

### 5.2 Validating VTD and separating brigading

- **Natural mobilization events.** Use Kumar-style cross-links from subreddit *A* to a thread in *B*, with negative source sentiment. Event-time DiD of thread-level β, linked vs unlinked threads (same subreddit, same day); prediction: β moves toward *A*'s text lean. Dose = aggregate commenter influx from *A* (hashed IDs, never stored per user).
- **Temporal signature.** For post-2023-11 items, the change in score between first and second retrieval shows late vote accrual. Brigades should show late, bursty accrual concentrated in linked threads; organic lurker effects should not.
- **Herding moderator.** Score-hiding should reduce herding-driven β but not brigading.
- **Placebos.** Non-political topics and pre-period windows; synthetic injection of Naver-style vote patterns (Jeong et al.) on a known-stance subset, measuring recovery.
- **Convergent validity.** *T_skt* vs Waller–Anderson dimensions and Weld et al. link bias; VTD vs `controversiality`/`upvote_ratio`.

### 5.3 Measurement-validity suite (per issue)

- Chronological splits; re-label a stratified random sample each quarter; ECE per period and per subreddit.
- "IssueCheck" (HateCheck-style): negation, quoting/reporting the other side, sarcasm, contested slogans, stance-free identity mentions, counter-speech; per-function pass rates for LLM labeler and distilled model.
- Per-subreddit quantification error, oversampling lopsided subreddits to measure minority-stance recall; CI on every cell and the project's 50-distinct-author publish floor.

### 5.4 Event study around Oct 7, 2023

- **Units and outcomes:** weekly *T_skt* and β_skt for *k* = Israel/Palestine, from roughly Jan 2023 to the end of 2024.
- **Within-subreddit, cross-issue DiD.** Every subreddit is treated, so use other issues in the same subreddit (guns, abortion, Ukraine) as controls for subreddit-level composition drift; estimand = I/P change minus other-issue change, with event-time leads/lags for pre-trends. Caveat: cross-issue spillovers (e.g., Ukraine framing) violate SUTVA and need a robustness check.
- **Heterogeneity by dose.** Define dose as pre-Oct-7 I/P salience, or as embedding proximity to r/Israel and r/Palestine (Callaway–Sant'Anna); `ruptures` for subreddit-specific breaks.
- **Composition vs within-user change.** Shift-share split of Δ*T_skt* (and Δβ) into (i) within-incumbent change (hashed-ID panel), (ii) entry/exit (Waller–Anderson, Rizoiu), (iii) per-user volume. Computed in memory; only the aggregate components are saved (privacy rule 6).
- **Drift control.** One frozen labeler for both periods, per-period gold audits, DSL estimation, so classifier drift cannot masquerade as stance shift. Watch post-cutoff named entities in LLM labels.

### 5.5 Policy natural experiment: Reddit's 2026 ban-bot change

On 2026-03-05, Reddit announced that from 2026-03-19, SaferBot and Hive-Protect would no longer auto-ban users "based solely on their participation in other subreddits". Treated = subreddits that ran these bots (identifiable from bot activity in dumps — to be checked); controls = embedding-matched subreddits; estimator = synthetic DiD. Outcomes (aggregate only): share of commenters also active in previously-banned-from communities, text-lean dispersion, VTD. Tests whether membership filtering manufactured measured lean. We found no published study of this change.

## 6. Ethics and legal constraints

- **GDPR Art. 9 and CJEU C-252/21 (Grand Chamber, 4 July 2023).** The prohibition on processing special-category data, which includes political opinions, applies "independent of whether or not the information revealed … is correct" and independent of whether the controller aims to obtain such information (para. 69). Data about visits to websites or apps "may, in certain cases, reveal such information" (para. 72). Data count as "manifestly made public" only where the user has explicitly made that choice beforehand, for example through settings chosen "with full knowledge of the facts" (paras. 82–85). *Implication:* aggregates are defensible; any **user-level** inference (incl. "posts in high-lean communities") is Art. 9 processing needing a research basis (Art. 9(2)(j) + Art. 89 safeguards; confirm with a DPO).
- **Masstagger (2018).** This was a browser extension, whose developer was a pseudonymous Reddit user, that tagged users who had posted in a list of far-right and manosphere subreddits (GBAtemp thread, Sept 2018). Sourcing is thin (forum discussion); cite cautiously. The canonical case of community lean turned into individual labels.
- **Reddit's "guilt-by-association" policy (r/modnews, 5 March 2026).** Reddit removed bulk auto-bans based on community association, saying they "can't discern between well-intentioned users and bad actors". [unverified claim] A widely repeated figure says r/JusticeServed banned more than 70,000 r/Conservative posters; PiunikaWeb reported it from X and noted it did not verify it.
- **Release policy (matches CLAUDE.md):** aggregates only, 50-distinct-author floor, no username lookup, no ban-bot-ready "lean list"; intended-use statement in the dataset card.

## 7. Open gaps and possible novel contributions

1. **Vote–text divergence as a validated construct.** Divergence is noted (Duguay; Guimarães et al.) but no one estimates a within-thread, lag-harmonised premium validated against mobilization events and dual-retrieval accrual; we found no paper using the Arctic Shift 36 h re-fetch.
2. **Multi-issue, drift-audited subreddit stance panel.** Existing Reddit stance work is single-issue (IsamasRed, Oded 2026, Zhu 2022); a calibrated 5-issue panel enables cross-issue DiD for platform-wide shocks.
3. **Decomposing post–Oct 7 shifts** into incumbent change, entry and exit, extending Waller & Anderson's composition finding from partisanship to specific issues.
4. **The March 2026 ban-bot policy as a natural experiment** on how membership filtering shapes measured community lean.
5. **An "IssueCheck" functional test suite** and per-subreddit minority-recall reporting for political stance.
6. **Privacy-by-design community profiling** that explicitly follows C-252/21 and the guilt-by-association precedent.

---

## References

- Arctic Shift — file content explanations (retrieved_on; 36 h second retrieval). https://github.com/ArthurHeitmann/arctic_shift/blob/master/file_content_explanations.md
- Arkhangelsky, D., Athey, S., Hirshberg, D. A., Imbens, G. W., Wager, S. (2021). Synthetic Difference-in-Differences. *American Economic Review* 111(12):4088–4118. https://www.aeaweb.org/articles?id=10.1257/aer.20190159
- Attanasio, A., Corso, F., De Francisci Morales, G., Pierri, F. Effects of Mainstream Visibility on Conspiracy Communities: Reddit after Epstein's 'Suicide'. arXiv:2512.24351. https://arxiv.org/html/2512.24351v2
- Baumgartner, J., Zannettou, S., Keegan, B., Squire, M., Blackburn, J. (2020). The Pushshift Reddit Dataset. *ICWSM*. https://arxiv.org/abs/2001.08435
- Callaway, B., Sant'Anna, P. H. C. (2021). Difference-in-Differences with multiple time periods. *Journal of Econometrics* 225(2):200–230. https://ideas.repec.org/a/eee/econom/v225y2021i2p200-230.html
- Card, D., Smith, N. A. (2018). The Importance of Calibration for Estimating Proportions from Annotations. *NAACL*. https://aclanthology.org/N18-1148/
- Chandrasekharan, E., Pavalanathan, U., Srinivasan, A., Glynn, A., Eisenstein, J., Gilbert, E. (2017). You Can't Stay Here: The Efficacy of Reddit's 2015 Ban Examined Through Hate Speech. *PACM HCI (CSCW)*. https://dl.acm.org/doi/10.1145/3134666
- Chandrasekharan, E., Jhaver, S., Bruckman, A., Gilbert, E. (2022). Quarantined! Examining the Effects of a Community-Wide Moderation Intervention on Reddit. *ACM TOCHI* 29(4). https://dl.acm.org/doi/10.1145/3490499
- Chen, K., He, Z., Burghardt, K., Zhang, J., Lerman, K. (2024). IsamasRed: A Public Dataset Tracking Reddit Discussions on Israel-Hamas Conflict. *ICWSM*. https://ojs.aaai.org/index.php/ICWSM/article/view/31434
- Cinus, F., Minici, M., Luceri, L., Ferrara, E. (2025). Exposing Cross-Platform Coordinated Inauthentic Activity in the Run-Up to the 2024 U.S. Election. *WWW*. https://arxiv.org/abs/2410.22716v2
- CJEU, C-252/21 *Meta Platforms and Others v Bundeskartellamt*, Grand Chamber, 4 July 2023, ECLI:EU:C:2023:537. https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX%3A62021CJ0252
- Datta, S., Adar, E. (2019). Extracting Inter-community Conflicts in Reddit. *ICWSM*. https://ojs.aaai.org/index.php/ICWSM/article/view/3217
- Dixon, L., Li, J., Sorensen, J., Thain, N., Vasserman, L. (2018). Measuring and Mitigating Unintended Bias in Text Classification. *AIES*. https://dl.acm.org/doi/10.1145/3278721.3278729
- Duguay, P. A. (2022). Read it on Reddit: Homogeneity and Ideological Segregation in the Age of Social News. *Social Science Computer Review* 40(5):1186–1202. https://doi.org/10.1177/08944393211001053
- Egami, N., Hinck, M., Stewart, B. M., Wei, H. (2023). Using Imperfect Surrogates for Downstream Inference: Design-based Supervised Learning for Social Science Applications of LLMs. *NeurIPS*. https://arxiv.org/abs/2306.04746
- GBAtemp (Sept 2018). "Mass tagging reddit users – What are your thoughts?" (Masstagger). https://gbatemp.net/threads/mass-tagging-reddit-users-what-are-your-thoughts.517978/
- Glenski, M., Weninger, T. (2017). Rating Effects on Social News Posts and Comments. *ACM TIST* 8(6). https://arxiv.org/abs/1606.06140
- Glenski, M., Pennycuff, C., Weninger, T. (2017). Consumers and Curators: Browsing and Voting Patterns on Reddit. IEEE. https://arxiv.org/abs/1703.05267 ; https://ieeexplore.ieee.org/document/8026184/
- Guerra, A., Lepre, M., Karakuş, O. (2024). Quantifying Extreme Opinions on Reddit Amidst the 2023 Israeli-Palestinian Conflict. arXiv:2412.10913. https://arxiv.org/html/2412.10913v1
- Guimarães, A., Balalau, O., Terolli, E., Weikum, G. (2019). Analyzing the Traits and Anomalies of Political Discussions on Reddit. *ICWSM*. https://doi.org/10.1609/icwsm.v13i01.3222
- Hanley, H. W. A., Kumar, D., Durumeric, Z. Happenstance: Utilizing Semantic Search to Track Russian State Media Narratives about the Russo-Ukrainian War on Reddit. arXiv:2205.14484. https://arxiv.org/html/2205.14484v3
- Horta Ribeiro, M., Jhaver, S., Zannettou, S., Blackburn, J., Stringhini, G., De Cristofaro, E., West, R. (2021). Do Platform Migrations Compromise Content Moderation? Evidence from r/The_Donald and r/Incels. *PACM HCI (CSCW)*. https://doi.org/10.1145/3476057 ; https://arxiv.org/abs/2010.10397
- Jeong, J., Kang, J., Moon, S. (2020). Identifying and Quantifying Coordinated Manipulation of Upvotes and Downvotes in Naver News Comments. *ICWSM* 14:303–314. https://doi.org/10.1609/icwsm.v14i1.7301
- Khodak, M., Saunshi, N., Vodrahalli, K. (2018). A Large Self-Annotated Corpus for Sarcasm. *LREC*. https://aclanthology.org/L18-1102/
- Koshy, V., Zhong, I., Karahalios, K., Hill, B. M., Zhang, A. X. (2026). Modeling Group Socialization in Online Communities. arXiv:2610.24140. https://arxiv.org/abs/2610.24140
- Krohn, R., Weninger, T. Subreddit Links Drive Community Creation and User Engagement on Reddit. arXiv:2203.10155. https://arxiv.org/html/2203.10155v1
- Kumar, S., Hamilton, W. L., Leskovec, J., Jurafsky, D. (2018). Community Interaction and Conflict on the Web. *WWW*, 933–943. https://dl.acm.org/doi/10.1145/3178876.3186141
- Luu, K., Khashabi, D., Gururangan, S., Mandyam, K., Smith, N. A. (2022). Time Waits for No One! Analysis and Challenges of Temporal Misalignment. *NAACL*. https://aclanthology.org/2022.naacl-main.435/
- Mu, Y., Jin, M., Bontcheva, K., Song, X. (2024). Examining Temporalities on Stance Detection towards COVID-19 Vaccination. *LREC-COLING*. https://aclanthology.org/2024.lrec-main.594/
- Mu, Y., Bontcheva, K., Aletras, N. (2023). It's about Time: Rethinking Evaluation on Rumor Detection Benchmarks using Chronological Splits. *Findings of EACL*. https://aclanthology.org/2023.findings-eacl.55.pdf
- Muchnik, L., Aral, S., Taylor, S. J. (2013). Social Influence Bias: A Randomized Experiment. *Science* 341(6146):647–651. https://www.science.org/doi/10.1126/science.1240466
- Oded, S. (2026). Whose Side Are You On? Measuring Stance at Scale for Reddit Discourse Analysis During the Israel-Gaza War. arXiv:2611.18594. https://arxiv.org/abs/2611.18594
- Papakyriakopoulos, O., Engelmann, S., Winecoff, A. (2023). Upvotes? Downvotes? No Votes? *CHI*. https://dl.acm.org/doi/10.1145/3544548.3580644
- Pilaud, M., McCulloh, I. (2025). Cross-Subreddit Behavior as Open-Source Indicators of Coordinated Influence: r/Sino & r/China. arXiv:2507.16857. https://arxiv.org/abs/2507.16857
- PiunikaWeb (6 Mar 2026). Reddit to disable auto-ban features in SaferBot, Hive-Protect. https://piunikaweb.com/2026/03/06/reddit-disable-auto-ban-features-saferbot-hive-protect/
- [journalism] Rindsberg, A. (2025). The Terrorist Propaganda to Reddit Pipeline. *Pirate Wires*. https://www.piratewires.com/p/the-terrorist-propaganda-to-reddit-pipeline
- Reddit Help — Reddiquette (vote fuzzing). https://support.reddithelp.com/hc/en-us/articles/205926439-Reddiquette
- Reddit Help — vote cheating/manipulation (archived). https://web.archive.org/web/20180724142103/www.reddithelp.com/en/categories/rules-reporting/account-and-community-restrictions/what-constitutes-vote-cheating-or
- Reddit r/modnews (5 Mar 2026). Ban bot policy update: removing automated bans based on community association (mirror). https://r.datuan.dev/r/modnews/comments/1rllqrw/ban_bot_policy_update_removing_automated_bans/
- Reddit Transparency Report, July–December 2024. https://redditinc.com/hubfs/Reddit%20Inc/Content/Transparency%20Reports/RTR%20H2%202024/PDF/Reddit%20Transparency%20Report%20for%20July%20-%20December%202024.pdf
- Rizoiu, M.-A., Khuu, D., Law, A., Largeron, C. (2026). Brexit Means Brexit: Selection Bias, Echo Chambers, and Entrenched Opinion on Reddit. arXiv:2603.07509. https://arxiv.org/abs/2603.07509
- Röttger, P., Pierrehumbert, J. (2021). Temporal Adaptation of BERT and Performance on Downstream Document Classification: Insights from Social Media. *Findings of EMNLP*. https://aclanthology.org/2021.findings-emnlp.206/
- Röttger, P., Vidgen, B., Nguyen, D., Waseem, Z., Margetts, H., Pierrehumbert, J. (2021). HateCheck: Functional Tests for Hate Speech Detection Models. *ACL*. https://aclanthology.org/2021.acl-long.4/
- Russo, G., Verginer, L., Horta Ribeiro, M., Casiraghi, G. (2023). Spillover of Antisocial Behavior from Fringe Platforms. *ICWSM*. https://arxiv.org/abs/2209.09803
- Russo, G., Horta Ribeiro, M., Casiraghi, G., Verginer, L. (2023). Understanding Online Migration Decisions Following the Banning of Radical Communities. *WebSci*. https://dl.acm.org/doi/10.1145/3578503.3583608
- Russo, G., Horta Ribeiro, M., West, R. (2024). Stranger Danger! Cross-Community Interactions with Fringe Users Increase the Growth of Fringe Communities on Reddit. *ICWSM*. https://doi.org/10.1609/icwsm.v18i1.31393
- Sap, M., Card, D., Gabriel, S., Choi, Y., Smith, N. A. (2019). The Risk of Racial Bias in Hate Speech Detection. *ACL*. https://aclanthology.org/P19-1163/
- Tausczik, Y., Cupani, J. How Collaborative Filtering Shapes Discussion on Reddit. Working paper. https://ylataus.github.io/files/TausczikCupani2020.pdf
- Trujillo, A., Cresci, S. (2022). Make Reddit Great Again: Assessing Community Effects of Moderation Interventions on r/The_Donald. *CSCW*. https://arxiv.org/abs/2201.06455
- Truong, C., Oudre, L., Vayatis, N. (2020). Selective review of offline change point detection methods. *Signal Processing*. https://arxiv.org/abs/1801.00718
- "Unmasking Brigading: A Network-Based Framework for Detecting Coordinated Manipulation on Reddit" (2025). IEEE TEMSMET. https://doi.org/10.1109/temsmet65536.2025.11467228
- Waller, I., Anderson, A. (2021). Quantifying social organization and political polarization in online platforms. *Nature* 600:264–268. https://www.nature.com/articles/s41586-021-04167-x ; data: https://github.com/CSSLab/social-dimensions
- Weld, G., Glenski, M., Althoff, T. (2021). Political Bias and Factualness in News Sharing across more than 100,000 Online Communities. *ICWSM*. https://arxiv.org/abs/2102.08537
- Xia, Y., Monti, C., Keller, B., Kivelä, M. (2025). Integrated or Segregated? User Behavior Change After Cross-Party Interactions on Reddit. *ICWSM*. https://ojs.aaai.org/index.php/ICWSM/article/view/35918
- Zhu, Y., Haq, E., Lee, L.-H., Tyson, G., Hui, P. (2022). A Reddit Dataset for the Russo-Ukrainian Conflict in 2022. arXiv:2206.05107. https://arxiv.org/abs/2206.05107
