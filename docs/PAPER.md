# Measuring what subreddits think, issue by issue, with error bars you can trust

*A plain-English write-up of the method and the proof of concept. Draft, December 2026. For the formal version see [RESEARCH_PLAN.md](RESEARCH_PLAN.md); for the build spec see [SPEC.md](SPEC.md).*

---

## Contents

1. [The problem](#1-the-problem)
2. [The idea in one picture](#2-the-idea-in-one-picture)
3. [Glossary](#3-glossary)
4. [The proof of concept: the smallest version that proves it works](#4-the-proof-of-concept)
5. [Data: where it comes from](#5-data-where-it-comes-from)
6. [Labeling: LLM, humans, small model, and why each exists](#6-labeling-llm-humans-small-model)
7. [From comments to a subreddit score, with error bars (worked example)](#7-from-comments-to-a-subreddit-score)
8. [How we'll know it works](#8-how-well-know-it-works)
9. [Two bonus angles: said vs upvoted, and who vs what](#9-two-bonus-angles)
10. [Risks, ethics, limits](#10-risks-ethics-limits)
11. [Costs and timeline](#11-costs-and-timeline)
12. [From proof of concept to real paper](#12-from-proof-of-concept-to-real-paper)

---

## 1. The problem

Reddit is organized into communities, and each one has a vibe. Everyone "knows" r/conservative leans right and r/politics leans left. But that knowledge is fuzzy, partisan-flavored and mostly wrong in the details:

- **Communities don't line up on one left/right axis.** A sub can be very pro-Ukraine and very pro-gun at the same time. Israel/Palestine in particular cuts across the usual left/right split. A two-axis "political compass" for subreddits has never actually been shown to hold up ([research 01, §2.5](research/01-stance-and-ideology-sota.md)).
- **What people say isn't the same as what gets upvoted.** A sub's comments might be split 50/50 on an issue while only one side gets upvoted. That gap tells you something: who the silent audience is, or whether outsiders are brigading.
- **Nobody publishes this.** As far as our research found, no maintained public tool shows current subreddit leanings across several issues ([RESEARCH.md](RESEARCH.md)).

So the product is a **per-issue profile** for each subreddit, like a personality test:

```
r/worldnews   (Sep 2026, 41,200 on-topic comments)
                         anti ◄──────────────┼──────────────► pro
Israel/Palestine   pro-Pal ·········[■■■]●··┼·······  pro-Isr     said: +0.21 ±0.06
Ukraine/Russia     pro-Rus ·········│········┼···[■●■]  pro-Ukr   said: +0.62 ±0.05
Guns               control ·········│···[■●■]┼·······  rights      said: -0.08 ±0.09
Abortion           (not enough data: 31 authors)
                                    ● = estimate   [■ ■] = 90% range
```
*(Numbers are made up, purely to show the format.)*

**Why this is a real research problem and not just an app.** The hard part isn't labeling comments: modern LLMs label political stance about as well as crowd workers ([research 01, §1.2](research/01-stance-and-ideology-sota.md), Gilardi et al. 2023). The hard part is **turning millions of imperfect per-comment labels into one number per subreddit that you can trust, with an honest error bar.** Most papers stop at "our classifier gets 80% accuracy." But an 80%-accurate classifier can give a badly wrong subreddit average if its mistakes lean one way in some communities. Sarcasm, in-group slang and quoting the other side all trip it up differently in different subs. Egami et al. (NeurIPS 2023) showed that downstream estimates stay biased even with 80–90%-accurate machine labels, unless you correct with a small set of human labels ([research 02, §3](research/02-llm-annotation-distillation-inference.md)). That correction, done for thousands of communities at once, is the ML contribution.

---

## 2. The idea in one picture

```mermaid
flowchart LR
    A[Reddit archive<br/>millions of comments] --> B[Find on-topic comments<br/>per issue]
    B --> C[LLM labels a sample<br/>~50k comments]
    B --> H[Humans label a smaller sample<br/>~1,650 comments]
    C --> D[Train a small fast model<br/>on the LLM labels]
    D --> E[Small model labels<br/>every on-topic comment]
    H -.checks & corrects.-> C
    C -.checks & corrects.-> E
    E --> F[Subreddit × issue × month<br/>score + error bar]
    F --> G[Profiles / website / paper]
```

Three tiers of labelers, from expensive and trustworthy to cheap and fast:

| Tier | Who labels | How many | Cost per label | Trust |
|---|---|---|---|---|
| 1 | Humans (Ethan + one more person) | ~1,650 in the PoC | ~30 seconds of a person's time | the reference |
| 2 | An LLM (OpenAI `gpt-6.1-terra`, paid with Ethan's startup credits) | ~50,000 in the PoC | ~$0.0005 | good, but has biases we measure |
| 3 | A small distilled model (DeBERTa or ModernBERT) | every on-topic comment (hundreds of thousands to millions) | ~free | decent, inherits the LLM's mistakes plus its own |

Each tier checks the one below it. The final score uses all three. That chain of checks is what makes the error bars honest (§7).

---

## 3. Glossary

Every term used below, in one place.

- **Issue:** one specific topic with two sides, e.g. guns (gun rights vs gun control). Defined in [config/issues.yaml](../config/issues.yaml).
- **Stance:** which side a comment's author takes on an issue, on a 5-point scale: −2 (strongly side B), −1, 0 (on topic but neutral or unclear), +1, +2 (strongly side A). The sign is arbitrary; it only fixes a direction per issue.
- **Not about:** the comment doesn't discuss that issue at all. Most comments are "not about" most issues.
- **On-topic / relevance:** whether a comment is about the issue at all.
- **Salience:** what share of a subreddit's comments are about an issue. High salience = the sub talks about it a lot.
- **Net stance:** (share of on-topic comments on side A) − (share on side B). Runs from −1 (everyone on side B) to +1 (everyone on side A). This is the headline "said" number.
- **Cell:** one combination of subreddit × issue × month, e.g. (r/guns, abortion, Sep 2026). Each cell gets its own score.
- **LLM:** large language model (Claude, GPT and so on). Here it's used as a fast, cheap annotator.
- **Gold labels / gold set:** comments labeled by humans, treated as ground truth.
- **Distillation:** training a small model to imitate a big one. The LLM is the "teacher", the small model is the "student". The student is thousands of times cheaper to run.
- **DeBERTa / ModernBERT:** well-known small text models (~150–400M parameters) that are very good at classification after fine-tuning. The base sizes train on Ethan's home PC (RTX 2080) or his MacBook.
- **Soft labels:** instead of the teacher saying "this is +1", it says "60% +1, 30% 0, 10% +2". Training on these passes along the teacher's uncertainty.
- **Error bar / confidence interval (CI):** a range that should contain the true value most of the time. A "90% interval" should contain the truth 9 times out of 10.
- **Coverage:** how often the error bars actually contain the truth, when you check against cases where you know the truth. If your 90% bars only cover 60% of the time, they're lying. **Coverage is the main thing we test.**
- **Bias (statistical):** an estimate that's systematically off in one direction, not just noisy.
- **Classify-and-count:** the naive method: label everything with the model and take the average. Fast but biased when the model's errors lean one way.
- **Prediction-powered inference (PPI):** a 2023 statistics method (Angelopoulos et al.) for using lots of machine labels plus a few human labels. It measures how wrong the machine is on the human-labeled sample and subtracts that out, with correct error bars ([research 02, §3](research/02-llm-annotation-distillation-inference.md)).
- **Audit subreddit:** a subreddit where humans label a big random sample of on-topic comments, so we know its true score well enough to check our method's answer and error bars.
- **Community embedding:** a vector (list of numbers) for each subreddit, built from *which people comment in which subs*. Two subs are close if many of the same people comment in both. Waller & Anderson (Nature 2021) built these for ~10,000 subreddits ([research 01, §2.1](research/01-stance-and-ideology-sota.md)).
- **Brigading:** people from one community flooding another to vote or comment.
- **Arctic Shift:** a free, unofficial archive of Reddit data, the main source now that the official API is closing ([research 04](research/04-data-access.md)).
- **Baseline:** a simpler method we compare against, to show ours is actually better.

---

## 4. The proof of concept

The full project is 18 issues × thousands of subreddits × years of data. The **proof of concept (PoC)** is the smallest version that still answers the key question: *can we produce subreddit-level issue scores whose error bars are honest, and are they meaningfully better than the naive approach?*

### PoC scope

| | PoC | Full project |
|---|---|---|
| Issues | **6**: Israel/Palestine (hard, cuts across left/right), guns and abortion (easier, partisan), immigration, healthcare, capitalism vs socialism (economic) | **18** (list below) |
| Subreddits | **~300**: the most active subs with real political discussion, plus every "seed" sub from issues.yaml (r/guns, r/prolife, r/Palestine, r/Israel and so on) | 2,000–5,000 |
| Time | **3 months**: Jul–Sep 2026 (recent, complete, and with the cleaner score timing; see §5) | Jan 2023 → now, monthly |
| LLM labels | **~50,000 comments** (free: OpenAI credits) | 300k main + ~2M cheap-model labels |
| Human labels | **~1,650 comments** (pilot 300, dev 150, test/correction 900, audit 300) | ~6,000–8,000 |
| Small model | DeBERTa-v3-base or ModernBERT-base, one multi-issue model, trained on the home PC | several architectures compared |
| Output | a table of cell scores + error bars, an evaluation report, one simple profile page | public site + two papers |

The six issues span difficulty and type (social, economic, foreign policy). If the method works on guns and abortion but struggles on Israel/Palestine, that's a finding, not a failure: the best published Israel/Palestine Reddit classifier gets about 73% macro-F1 ([RESEARCH.md](RESEARCH.md)). Macro-F1 is the average accuracy-style score across classes.

### The 18 issues

All defined in policy terms (no party names) in [config/issues.yaml](../config/issues.yaml). Each has a "+" side and a "−" side; the sign is just a direction.

| Group | Issue | + side | − side | In PoC? |
|---|---|---|---|---|
| Foreign policy | Israel / Palestine | pro-Israel | pro-Palestine | ✅ |
| | Ukraine / Russia | pro-Ukraine | pro-Russia or anti-involvement | |
| | China policy | hawkish | engagement | |
| | America's role abroad | internationalist | non-interventionist | |
| Economic | Capitalism vs socialism | pro-capitalism | pro-socialism | ✅ |
| | Healthcare system | public (single-payer, public option) | market / private insurance | ✅ |
| | Taxes & spending | smaller government | bigger government | |
| | Labor, unions & wages | pro-labor | pro-employer / market wages | |
| | Housing & zoning | build more (YIMBY) | restrict building / rent control | |
| Social | Abortion | pro-choice | pro-life | ✅ |
| | Guns | gun rights | gun control | ✅ |
| | Immigration | pro-immigration | restrictionist | ✅ |
| | Policing & criminal justice | reform | law-and-order | |
| | Drug policy | liberalize | prohibition | |
| | Transgender policy | supportive | restrictive | (last, extra safeguards) |
| Tech & science | Climate & energy | pro climate action | skeptical | |
| | AI regulation | pro-regulation | anti-regulation / accelerationist | |
| | Speech & content moderation | speech-maximalist | pro-moderation | |

Adding issues is cheap on the LLM side (one call labels all 18 at once) but each issue needs its own human check set. That's why the PoC starts with 6. The MVP adds the other 12 with a lighter human check (~100 labels each), marked as such on the site.

### What the PoC proves (if it works)

1. The LLM labeler agrees with humans nearly as well as two humans agree with each other.
2. The small model keeps most of the LLM's accuracy at a tiny fraction of the cost.
3. **The naive average is measurably wrong** on some subreddits, and our corrected estimate fixes it.
4. **The error bars are honest**: on audit subreddits, the true value lands inside our 90% bars about 90% of the time.
5. The scores pass common-sense checks: r/guns comes out pro-gun-rights, r/prolife comes out pro-life.

Exact success numbers are in §8.

---

## 5. Data: where it comes from

### The situation in December 2026 (verified, [research 04](research/04-data-access.md))

- **Reddit's official API is closing.** Reddit's own announcement (r/redditdev, Sep 30 2026): no new access requests after Oct 31 2026, removals start Jan 12 2027, all remaining public access ends March 2027.
- **Arctic Shift** is a free archive that has collected Reddit since 2023 and publishes monthly dump files, currently through Oct 2026. Its future after March 2027 is uncertain, so **we download what we need now**.
- The older per-subreddit archive files (Watchful1's on Academic Torrents) were **taken down at Reddit's request in July 2026**.
- **Reddit for Researchers** is an official academic program (data through Google BigQuery). It needs a faculty sponsor and an ethics letter, so it's off the table while this stays a personal project.

### What a comment looks like in the dump

Each line of a dump file is one comment, as JSON:

```json
{"id": "lx3k9a2", "subreddit": "guns", "author": "someuser", "created_utc": 1725000000,
 "body": "Every new law just punishes law-abiding owners.", "score": 14,
 "parent_id": "t1_lx3k1zz", "link_id": "t3_1f2abc", "retrieved_on": 1725129600}
```

We keep the text, the subreddit, the time, the score, and the thread structure (which comment replies to which). **Usernames are replaced with a scrambled code (a salted hash) the moment we read them**, so no real username is ever stored. The code lets us count distinct authors without knowing who anyone is.

### Score timing (why we picked Jul–Sep 2026)

A comment's score (upvotes minus downvotes) keeps changing for days. The archive snapshots it at a particular moment. Since Nov 2023, Arctic Shift re-checks every item about **36 hours after posting**, so all scores are measured at roughly the same "age" ([research 04](research/04-data-access.md)). Before that, scores were captured at inconsistent times, and some 2023 months recorded almost every comment at score 1. For the said-vs-upvoted analysis (§9), consistent timing matters, so the PoC uses recent months. We stop before Oct 2026 because Reddit changed its comment IDs then and the archive is only ~90–95% complete afterwards.

### How much data

The full 2023–2026 comment archive is ~1.8 TB compressed. For the PoC we pull only our ~300 subreddits for 3 months: tens of millions of comments, likely **tens of GB**, using Arctic Shift's per-subreddit download tool. Keyword and similarity filtering then shrinks that to **a few hundred thousand on-topic comments** per issue (§6.1).

---

## 6. Labeling: LLM, humans, small model

```mermaid
flowchart TD
    R[All comments in 300 subs × 3 months] --> F[Step 1: relevance filter<br/>keywords + similarity search]
    F --> S[Step 2: draw samples<br/>with known probabilities]
    S --> L[Step 3: LLM labels ~50k]
    S --> HU[Step 4: humans label ~1.2k]
    L --> T[Step 5: train small model<br/>on LLM soft labels]
    T --> P[Step 6: small model labels<br/>all on-topic comments]
    HU --> C[Step 7: correct & compute error bars]
    L --> C
    P --> C
```

### Step 1: Find on-topic comments (relevance filter)

**What:** for each issue, flag comments that might be about it. There are two cheap methods, combined:

- **Keywords:** "gaza", "idf", "second amendment", "roe v wade" and so on, from [issues.yaml](../config/issues.yaml).
- **Similarity search:** turn each comment into a vector with a small embedding model, and flag comments whose vector is close to a description of the issue. This catches comments with no keywords ("they're starving two million people" never says "Gaza").

**Why:** most comments aren't political. Sending everything to the LLM would waste money, and the small model works better when the stance task is separate from finding the topic. We deliberately catch too much here (high recall). Later steps throw out what isn't really on topic, and we *measure* how many on-topic comments the filter misses.

### Step 2: Draw samples, with known probabilities

**What:** randomly pick which comments go to the LLM and which go to humans. The draw is **stratified**: we split comments into groups (issue × how relevant they look × subreddit size) and draw from each group. Every sampled comment records **the probability it had of being picked**.

**Why:** the statistics in §7 only give correct answers if we know how the human-labeled comments were chosen. If we hand-picked "interesting" comments, the correction would be biased. Recording the probabilities lets the math reweight everything properly.

### Step 3: LLM labels (~50,000 comments)

**What:** send each comment, with its post title and parent comment for context, to an LLM with our labeling prompt ([prompts/stance_label_v1.md](../prompts/stance_label_v1.md)). The prompt asks for each issue: not about, or −2…+2, plus flags (uncertain, sarcastic, hostile). It's done in bulk through the Batch API.

**Which LLM:** OpenAI's `gpt-6.1-terra` through the Batch API (half price), paid entirely with Ethan's $2,500 OpenAI startup credits ([CREDITS.md](CREDITS.md)). A cheaper model (`gpt-6-luna`) labels the same comments for comparison, and a stronger one (`gpt-6.2-sol`) labels 5,000 as a reference. A non-OpenAI labeler (Claude via any remaining Anthropic credits, or a free open-weights model on the home PC) is optional; it helps the bias analysis but isn't needed for the PoC.

**Why an LLM:** humans can't label 50,000 comments cheaply; an LLM can, for roughly $30–110 of credits. Published work finds LLM labels for stance are usable ([research 02, §1](research/02-llm-annotation-distillation-inference.md)). The closest prior project, on Israel–Gaza Reddit comments, found GPT-4o-mini labels 87% accurate against a human (Oded 2026).

**Known LLM failure modes we design around** ([research 02](research/02-llm-annotation-distillation-inference.md)):

- **Party-name bias:** just mentioning a party name shifts LLM labels about twice as much as it shifts human labels (arXiv 2408.15895). So the prompt describes sides by policy, never by party.
- **Prompt sensitivity:** rewording the prompt can change results. So we **freeze the prompt** before measuring anything and never tweak it while looking at the test labels.
- **The subreddit name is a shortcut:** if the LLM sees "r/Conservative" it may read stances in. So the prompt says not to use it, and the small model never sees it.
- We run a cheap **bias test**: rewrite a few hundred comments, swapping "Israel" ↔ "Palestine" or adding a party name, and count how often the label flips when it shouldn't.

### Step 4: Human labels (~1,650 comments)

**What:** Ethan labels comments himself (decided; QUESTIONS Q4). Agreement is checked by blindly re-labeling a random 10–15% subset and by a second LLM family, instead of a second person. He uses the same scale, following [ANNOTATION_GUIDE.md](ANNOTATION_GUIDE.md), with the subreddit name hidden while labeling.

| Batch | Size | Purpose |
|---|---|---|
| Pilot | 300 (50 per issue), both annotators | Check the rules are clear: do we agree? Fix the guide if not |
| Dev | 150 | Used to write and fix the LLM prompt. The **only** human labels we're allowed to look at while tuning |
| Test / correction | 900 (150 per issue), 20% double-labeled | Measures LLM and model accuracy, and feeds the correction math in §7 |
| Audit | 300 (e.g. 6 subreddit-issue cells × 50) | Known-truth subreddits for checking the error bars |

**Why humans at all:** the LLM is the thing we're checking. Without human labels we'd have no way to know if it's biased, and no way to correct its bias. Humans are the "ground truth", imperfect too, which is why we measure how often two humans agree. **Time:** at ~30 seconds per comment, ~1,650 labels is about 14 hours, split between two people (~7 h each).

### Step 5: Train the small model (distillation)

**What:** fine-tune DeBERTa-v3-base (or ModernBERT-base, which is faster; we'll try both) on the 50,000 LLM-labeled comments. For each issue, it predicts whether the comment is on topic and, if so, the stance (−2…+2). We train it on the LLM's **soft labels** (its probabilities), not just its top answer.

**Why not just use the LLM for everything?** Scale and cost. The PoC's few hundred thousand on-topic comments would be affordable with the LLM. The full project's tens of millions, re-run every time we change something, wouldn't be. The small model runs over a million comments in roughly an hour on Ethan's home GPU (estimate, to be measured), and it can run in a web browser (useful for the self-analysis feature). The PoC proves the distillation works before we need it at scale. A known catch: the student copies the teacher's mistakes ([research 02, §2](research/02-llm-annotation-distillation-inference.md)). That's fine, because §7 corrects for it.

### Step 6: Label everything with the small model

Run it over every on-topic comment in the 300 subreddits. For each comment and issue, it outputs probabilities, e.g. *P(not about)=0.1, P(−2)=0.02, P(−1)=0.08, P(0)=0.2, P(+1)=0.4, P(+2)=0.2*.

### Step 7: Correct and compute error bars

This is the core, and it gets its own section.

---

## 7. From comments to a subreddit score

### 7.1 The naive way, and why it's wrong

The naive approach (**classify-and-count**): take the small model's label for every on-topic comment in r/X and average it. Done.

The problem is that the model's errors aren't random. Consider a sub where most people are pro-gun-rights and the few gun-control comments are sarcastic or quoted ("sure, 'common sense' laws, that'll work"). The model might misread those as pro-gun. Its error then pushes the sub's score *further* pro-gun than reality. In a different sub, it might err the other way. **The average error in each sub depends on that sub's mix of opinions and its style.** Statisticians call this label shift, and it's why the naive count is biased exactly in the lopsided communities we care most about ([research 01, §1.5](research/01-stance-and-ideology-sota.md); [research 03, §4](research/03-brigading-drift-causal-fairness.md)).

### 7.2 The fix: measure the mistake, subtract it

The core trick is **prediction-powered inference (PPI)**:

> *Machine average* − *how much the machine overshoots on the comments where we also have the truth* = *corrected estimate*

…with an error bar that accounts for both the machine's noise and the uncertainty in our measurement of its mistake.

### 7.3 Worked toy example (one tier)

Take r/ExampleGuns, issue = guns, September 2026. To keep the arithmetic simple, track only "share of on-topic comments that are pro-gun-rights" (yes/no).

**Machine labels.** The small model labels all **1,000** on-topic comments; it calls **700** of them pro-gun.
Naive estimate: **70%**.

**Human check.** Humans labeled **100** randomly drawn comments from the same pool. On those 100:

|  | Human: pro-gun | Human: not pro-gun | total |
|---|---|---|---|
| **Model: pro-gun** | 60 | **12** ← model overcalled | 72 |
| **Model: not pro-gun** | **4** ← model missed | 24 | 28 |
| total | 64 | 36 | 100 |

On this sample the model says 72% while humans say 64%, so the model **overshoots by 8 points**.

**Correction:**
$$\text{corrected} = 70\% - (72\% - 64\%) = 62\%$$

**Error bar.** There are two sources of uncertainty:

1. *How noisy is our measurement of the overshoot?* For each of the 100 human-checked comments, write down d = (human says pro? 1:0) − (model says pro? 1:0). That's −1 for the 12 overcalls, +1 for the 4 misses, 0 for the 84 agreements. Their average is −0.08 (the overshoot). Their spread gives a standard error of √(variance/100) = √(0.1536/100) ≈ **0.039**.
2. *How noisy is the machine average itself?* With 1,000 comments at 70%: √(0.7×0.3/1000) ≈ **0.0145**.

Combine them: √(0.039² + 0.0145²) ≈ **0.042**. A 90% interval is ±1.645 × 0.042 ≈ **±7 points**.

**Result: 62% pro-gun, 90% range 55%–69%.** The naive 70% is outside the range: the naive method was confidently wrong.

What would humans alone give? 100 human labels alone give 64% ± 8 points. So the correction gives a tighter range than humans alone *and* removes the machine's bias. The machine labels contribute precision; the human labels contribute honesty.

### 7.4 The real problem: we can't afford 100 human labels per subreddit

The toy assumed 100 human labels *for this one subreddit*. In the full project there are thousands of subreddits × 18 issues × many months: tens of thousands of cells. Human labels can't cover each one. This is where the **three-tier cascade** comes in, which is the method we're proposing as new ([RESEARCH_PLAN C1](RESEARCH_PLAN.md); [research 02, §5–6](research/02-llm-annotation-distillation-inference.md)):

```
 Tier 3: small model       labels every comment in r/X            → raw average
            ▲ corrected by
 Tier 2: LLM               labels a few hundred comments IN r/X   → "how far is the small model off, in this sub?"
            ▲ corrected by
 Tier 1: humans            label comments across a CLUSTER of     → "how far is the LLM off, in subs like this?"
                           similar subs (not necessarily r/X)
```

**Toy cascade, same sub:**

- Small model over all 1,000 comments: **70%**.
- The LLM labeled 300 of r/ExampleGuns' comments. On those, the small model says 71% and the LLM says 67%, so the small model overshoots the LLM by **4 points in this sub**.
- Humans labeled 400 comments across a cluster of ~20 similar gun/outdoors subs. There, the LLM overshoots humans by **3 points**.
- Corrected: 70 − 4 − 3 = **63%**. The error bar now combines three uncertainty pieces (small-model noise, the LLM-vs-model gap in this sub, the human-vs-LLM gap in the cluster).

**The key assumption:** *the LLM makes about the same mistakes across similar subreddits.* This is the "transport assumption". It might be false, so **we test it**: on audit subreddits, where we know the truth, we check whether the cascade's error bars still cover it (§8). If they don't, that's a publishable negative result, and the fallback is spending more human labels in clusters where it fails.

"Clusters" are groups of subreddits with similar *text* (computed from comment embeddings). They are never groups defined by political lean, so no left/right assumption sneaks into the method.

### 7.5 From toy to real

The real version differs from the toy in four ways:

- **Net stance, not just "% pro":** net = %side A − %side B among on-topic comments, from −1 to +1. The same PPI logic applies, with slightly fancier math because it's a ratio.
- **Sampling weights:** the human and LLM samples were stratified (§6, step 2), so each label is weighted by 1 / (its probability of being picked).
- **Author-balanced option:** one prolific poster shouldn't count as 300 people. The default "said" score weights each author equally within a cell. This is computed in memory; per-author results are never saved.
- **Sparse cells:** a cell with little data borrows strength from similar subreddits (statistical "shrinkage"), and its error bar is wide. Below 50 distinct authors, the cell isn't shown at all.

### 7.6 Salience

Separately from stance, we report **salience**: what share of the sub's comments are about the issue. It's corrected the same way, since the relevance filter makes mistakes too. A sub can be strongly pro-Ukraine but rarely talk about it, and the profile shows both.

---

## 8. How we'll know it works

### 8.1 Three levels of evaluation

```mermaid
flowchart LR
    A[Comment level<br/>is each label right?] --> B[Community level<br/>is each subreddit's score right?<br/>are the error bars honest?] --> C[Sanity level<br/>do the results make sense<br/>against outside evidence?]
```

**Comment level** (against the 600 human test labels):

- Agreement between the two humans (Krippendorff's α, a standard agreement score where 1 = perfect and 0 = chance).
- LLM vs humans: agreement and macro-F1 on direction (side A / neutral / side B).
- Small model vs humans: same.
- Relevance filter: what share of truly on-topic comments it catches (recall).

**Community level, the one that matters:**

- **Audit cells:** ~6 subreddit-issue cells where humans labeled ~50 random on-topic comments each, giving a human estimate of the true score. We compare each method's score to it.
- **A simulation study:** we build thousands of fake "subreddits" by resampling human-labeled comments to any opinion mix we want (e.g. 90% pro, 10% anti), so we *know* the truth exactly. Then we check which methods recover it and whether their error bars cover it. This is cheap (no new labels) and is the most convincing test of the method.

**Sanity level:**

- **Seed subreddits:** r/guns should come out gun-rights, r/prochoice pro-choice, r/Palestine pro-Palestine, and so on.
- **Waller & Anderson's community map:** for partisan-aligned issues (guns, abortion), our text scores should correlate with their left/right interaction score. For Israel/Palestine we expect a *weaker* correlation, and that's interesting (§9).

### 8.2 Baselines: what we have to beat

| Baseline | What it is |
|---|---|
| Keyword counting | Count pro-side vs anti-side keywords. The "dumb" approach. |
| Off-the-shelf zero-shot model | A pre-trained "does this text support X?" model, no fine-tuning |
| The LLM alone, naive average | Expensive, and still biased without correction |
| Small model, naive average (classify-and-count) | The method most papers would use |
| Standard quantification corrections | Known fixes from the "estimate class proportions" literature ([research 02, §3](research/02-llm-annotation-distillation-inference.md)) |
| Humans only | Unbiased but very wide error bars with few labels |

### 8.3 Success bar for the PoC (in numbers)

| # | Check | Pass if | Why this number |
|---|---|---|---|
| 1 | Human–human agreement | α ≥ 0.6 on direction, per issue | Below that, the issue definition is too fuzzy to label |
| 2 | LLM vs humans | Within 0.1 α of human–human; direction macro-F1 ≥ 0.75 on guns and abortion, ≥ 0.65 on Israel/Palestine | Best published I/P Reddit result is ~0.73 ([RESEARCH.md](RESEARCH.md)) |
| 3 | Small model vs LLM | Loses ≤ 5 F1 points against the LLM | Otherwise distillation isn't worth it |
| 4 | Relevance filter | Catches ≥ 90% of on-topic comments | Missed comments bias salience and stance |
| 5 | **Naive is wrong** | Naive average misses the audit-cell truth by ≥ 0.1 net stance in at least some cells, *or* under-covers in simulation | Shows the correction is needed at all |
| 6 | **Corrected is right** | Corrected scores within ±0.15 net stance of audit truth; in simulation, **90% bars cover 85–95% of the time** | The core claim |
| 7 | Sanity | ≥ 90% of seed subreddits come out on the expected side; guns/abortion correlate with Waller & Anderson at Spearman ρ ≥ 0.6 | Common sense + outside validation |
| 8 | Cost | **$0 out of pocket** (≤ ~$110 of OpenAI credits), ≤ ~8 hours human labeling each | It's a PoC |

**PoC "works"** = 1–4 pass for at least guns and abortion, 6 passes in simulation, and 5 shows a real gap. Israel/Palestine failing check 2 is acceptable and reportable.

---

## 9. Two bonus angles

These aren't needed for the PoC to succeed, but they're what make the eventual papers interesting. The PoC data lets us take a first look at both.

### 9.1 Said vs upvoted

Every subreddit has commenters and a much bigger silent audience that only votes. If commenters split 50/50 but the community only upvotes one side, that tells you who the audience is, or that someone is brigading.

**Naive version:** weight each comment's stance by its score. **Why that's misleading** ([research 03, §1.3](research/03-brigading-drift-causal-fairness.md)):

- Early comments get more votes just for being early.
- Votes snowball: in a randomized experiment, one early upvote raised a comment's eventual score by about 25% (Muchnik et al., Science 2013).
- Reddit fuzzes displayed vote counts.

**Better version: compare within the same thread.** In one thread, do pro-side comments score higher than anti-side comments *posted at a similar time, at a similar depth*? Averaging that across many threads gives an **endorsement premium** for the cell: how much more the community rewards side A than side B, beyond timing and position effects. Since Nov 2023 the archive measures every score at about the same age (~36 h), which makes this comparison much cleaner ([research 04](research/04-data-access.md)).

```
Thread: "Senate votes on assault weapons ban"
  comment (pro-rights, posted 5 min in)  → score 120
  comment (pro-control, posted 6 min in) → score  -8
  comment (pro-rights, posted 40 min in) → score  15
  comment (pro-control, posted 42 min in)→ score   2
→ at similar times, pro-rights out-scores pro-control → positive premium in this thread
```

**Gap = upvoted − said.** A big, consistent gap is *not* proof of brigading. There are three explanations: the voters are just different people from the commenters, ranking snowball effects, or actual coordinated voting. Only the third is brigading. To separate them, the full project checks whether gaps jump in threads that another community linked to, since fewer than 1% of subreddits start 74% of cross-community conflicts (Kumar et al. 2018, [research 03, §1.1](research/03-brigading-drift-causal-fairness.md)), and whether votes arrive in late bursts between the archive's two snapshots ([research 03, §5](research/03-brigading-drift-causal-fairness.md)).

### 9.2 Who vs what

There are two ways to say where a subreddit sits:

- **Who is there:** Waller & Anderson's community map places subs by overlapping commenters. If r/A and r/B share many commenters, they're close. Their left/right axis matches hand labels well ([RESEARCH.md](RESEARCH.md)).
- **What they say:** our text-based stance scores.

The question nobody has answered at scale ([research 01, §5, gap 1](research/01-stance-and-ideology-sota.md)): **does "who is there" predict "what they say", issue by issue?** Our guess is that it does for guns and abortion, but much less for Israel/Palestine and Ukraine. The PoC can make a first plot: 300 subs, x = Waller & Anderson partisan score, y = our net stance, one panel per issue. Subs far from the trend line are the interesting ones: debate subs, hate-watching subs, subs being brigaded.

This also answers the original "political compass" question with data. If all issues line up on one axis, a compass works. If they don't, it doesn't, and we can say how many dimensions you actually need.

---

## 10. Risks, ethics, limits

### Ethics: what we will and won't do

| ✅ We do | ❌ We don't |
|---|---|
| Score whole subreddits | Score, label or look up individual users, ever |
| Scramble usernames on read, never store them | Store or show raw usernames |
| Hide any cell with fewer than 50 distinct authors | Show scores for tiny communities where individuals could be identified |
| Release comment IDs + labels for research | Redistribute comment text |
| Let users analyze *their own* Reddit export, in their own browser | Upload or store anyone's data |
| Publish methods and accuracy openly | Publish a "ban list" format that plugs into moderation bots |

**Why so strict** ([research 03, §6](research/03-brigading-drift-causal-fairness.md)):

- Reddit's and X's developer terms both ban inferring individuals' political views.
- EU law treats guessing someone's politics from their activity as handling sensitive data, *even if the guess is wrong* (CJEU, Meta v Bundeskartellamt, 2023).
- Masstagger, a tool that tagged Reddit users by which subs they posted in, was pulled and shut down.
- In March 2026 Reddit itself banned "guilt by association" auto-ban bots.

**IRB (optional for now):** this is a personal project, not university research, so there's no ethics-board step up front. If it later becomes a paper, some venues ask about ethics review; the design (public data, aggregates only, scrambled usernames, no individual outputs) is built to pass one, and getting a determination can happen then. Labelers will see hateful and violent content, so the annotation guide has session limits and a skip button either way.

### Risks

| Risk | What we do about it |
|---|---|
| The archive disappears after March 2027 | Download the PoC slice now, and the full slice in December if the PoC looks good |
| LLM labels are biased on Israel/Palestine | That's measured, corrected and reported; it's part of the research |
| The transport assumption fails (LLM errors differ even between similar subs) | More human labels in failing clusters; publish it as a finding |
| 3 months is too short for stable scores in small subs | Wide error bars and "not enough data", which is honest |
| Scores get misread as "this sub is bad" | Neutral framing, a methods page, error bars always shown |
| Someone else publishes first | Novelty checks listed in [RESEARCH_PLAN §7](RESEARCH_PLAN.md); the who-vs-what and said-vs-upvoted angles are differentiated anyway |

### Limits (things this can't tell you)

- **Commenters aren't members.** Most people only lurk. "Said" reflects the people who comment; "upvoted" gets closer to the audience but isn't a poll.
- **English only** for now.
- **Stance isn't morality.** A score says which side the comments take, not whether the community is right or wrong.
- **Scores describe a period.** Communities shift, especially after big events (Oct 7, elections).
- **Sarcasm and in-jokes** remain hard; that's why every score has an error bar.

---

## 11. Costs and timeline

### Compute: what runs where

| Machine | Role |
|---|---|
| **Home PC** (RTX 2080, 8 GB VRAM; i7-8700K; 16 GB RAM) | **Main trainer and bulk labeler.** Fine-tunes the small model with CUDA in fp16 (DeBERTa-v3-base fits at batch ~8–16, 256 tokens; gradient accumulation makes the effective batch bigger) and runs it over every comment. Also the home for the data drive. |
| **M4 MacBook Pro** (24 GB) | Development, quick experiments, small training runs, the annotation tool, writing. |
| **OpenAI API (credits)** | All LLM labeling, via the Batch API. |
| **Cloud GPU (optional)** | Only if full-scale MVP inference is too slow at home; paid with AWS credits *if* the Activate application is approved. |

The 2080 is old but plenty for base-size encoders: the PoC's training is roughly an hour or two and labeling a few hundred thousand comments well under an hour (estimates; we'll measure). The MVP's tens of millions of comments would take on the order of a day or two of GPU time at home, run overnight.

### PoC costs: $0 out of pocket

| Item | Estimate | Paid by |
|---|---|---|
| LLM labels: 50k main + 50k cheap + 5k strong reference | **≈ $30–110** | Ethan's OpenAI credits ($2,500 granted, expire Aug 1, 2027). Range = with vs without prompt caching. Prices from OpenAI's pricing page, Dec 5 2026; the tool prints an estimate and waits for Ethan's OK |
| Bias tests | < $5 | OpenAI credits |
| GPU | $0 | home PC |
| Storage | tens of GB | home PC / laptop |
| Hosting (one profile page) | $0 | free tier |
| Human labeling | **~14 h** plus a blind re-label of 10–15% | Ethan alone: the real cost |
| **Cash** | **$0** | |

One catch: Ethan's OpenAI account is capped at **$120/month** of usage. That's fine for the PoC but slows the MVP. The fix (reply to OpenAI's startup contact with the org ID) and the full credit breakdown are in [CREDITS.md](CREDITS.md).

### PoC timeline (about 4 weeks part-time, fits winter break)

```
Week 1  │ Download 300 subs × 3 months · ingest + scramble usernames · relevance filter
        │ Pilot labeling (150) → fix the guide · write the annotation tool
Week 2  │ Dev labels (150) → write + freeze the LLM prompt · bias test
        │ 🛑 approve LLM run → label 50k · humans label test set (900)
Week 3  │ Train small model · label everything · implement naive + PPI + cascade
        │ Humans label audit cells (300) · simulation study
Week 4  │ Evaluation report vs the §8 success bar · first who-vs-what plot
        │ One profile page (static) · decide: go to full project or adjust
```

🛑 marks stop-and-ask points: any paid run, any big download, any human labeling, anything public.

---

## 12. From proof of concept to real paper

If the PoC passes, here's what changes to make it publishable ([RESEARCH_PLAN.md](RESEARCH_PLAN.md) has the full version):

| PoC | Paper version | Why reviewers need it |
|---|---|---|
| 6 issues | 18 issues (6 fully checked + 12 lighter-checked) | "Multi-issue" is part of the contribution; existing Reddit stance datasets each cover one issue ([research 01, §1.4](research/01-stance-and-ideology-sota.md)) |
| 300 subs × 3 months | 2,000 subs × monthly since Jan 2023 | Scale, and the ability to look at events like Oct 7 |
| ~1,650 human labels | ~6,000–8,000 (incl. ~10 full audit subreddits) | Enough to measure error-bar coverage on real data, not just simulation |
| 1 LLM family (+ cheap and strong variants) | 2+ model families (incl. an open-weights one run on the home PC) | Reproducibility; disagreement as an uncertainty signal |
| 1 student model | Compare architectures + ablations (soft vs hard labels, with/without context, with/without the subreddit name…) | Shows which design choices matter |
| PPI + cascade | Full comparison against every standard correction + a Bayesian model | To claim "ours is better" you have to beat the strongest alternatives |
| Quick who-vs-what plot | Proper analysis + "how many dimensions" test | Paper B |
| First look at said-vs-upvoted | Within-thread model validated against linking events | Paper B |
| — | Release the labeled dataset (IDs + labels) | A benchmark is a contribution on its own |

### Scaling later (not part of the PoC or MVP)

If the project outgrows the home PC, two university options exist without making it a university project up front: CAEN lab GPUs, which Ethan can already use, and UMich's Great Lakes cluster (A40 48 GB and Blackwell 96 GB GPUs, 10 TB Turbo storage), through his EECS 498 lecturer Marcus Darden, who is eligible for the UMRCP allocation and could add him. That would make DeBERTa-large, LLM-student experiments and full 2016–2026 coverage practical.

**Two papers** come out of it:

- **Paper A (ML methods + dataset):** "Valid community-level stance estimates from LLM-distilled labels", covering the cascade, the error-bar coverage results, the benchmark, and how LLM labeling bias varies by community. Venues: ACL/EMNLP (via ACL Rolling Review) or NeurIPS Datasets & Benchmarks.
- **Paper B (social science):** "Who's there vs what they say", covering issue-by-issue behavior vs text, whether a compass holds, and said vs upvoted. Venue: ICWSM.

**MVP budget:** about $310–1,060 of OpenAI credits for labels (out of $2,500), the home PC for training and most inference, and still $0 out of pocket, unless storage for ~2 TB of raw downloads needs a drive (the plan downloads only the 2,000 chosen subreddits, month by month, keeping filtered files, to avoid that). Details in [CREDITS.md](CREDITS.md).

The website launches alongside: profiles, issue pages, the map, and the opt-in "where do I sit" tool that runs entirely in the browser.

---

*Sources: everything cited above links to the literature dives in [docs/research/](research/), which give full references with URLs. Numbers marked as estimates will be replaced by measured values as the PoC runs.*
