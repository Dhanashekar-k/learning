# Behavioral Story Bank — Amazon SDE I (L4)

**Shekar · Loop: Wed 2 Sep 2026, 11:00–15:00 MST, Amazon Denver**
Built 2026-08-29. Single source of truth — supersedes parts 1/2/3.
Companion: the searchable **Bar Raiser Question Bank** artifact (question → story lookup).

---

## Contents

1. [How to use this](#how-to-use-this)
2. [Fix these first](#fix-these-first)
3. [Two judgments of yours I disagree with](#two-judgments-of-yours-i-disagree-with)
4. [The fifteen stories](#the-fifteen-stories)
5. [The three openers](#the-three-openers)
6. ["We" versus "I"](#we-versus-i)
7. [Round assignment](#round-assignment)
8. [Questions you ask them](#questions-you-ask-them)
9. [Tuesday cheat sheet](#tuesday-cheat-sheet)
10. [Still open](#still-open)

---

## How to use this

Each story has four parts:

1. **Cue** — the line that tells you which story to reach for. Memorize these, not the answers.
2. **Spoken answer** — 2½–3½ minutes out loud. Memorize the *shape*, never the wording.
3. **Ammunition** — the three layers of depth under the story. This is where the round is won; the spoken answer only buys you the right to be asked these.
4. **Traps** — what will get you hurt in this specific story.

### The rules that apply to every answer

- **Situation = 2–3 sentences. Task = 1. Action = 60–70% of your airtime. Result = numbers.**
- **"I", never "we."** Where the work was genuinely shared, name the split out loud: *"I designed the scoring function; the CEO supplied the domain thresholds."* That's stronger than "we", not weaker.
- **2–4 minutes, then stop.** Under two gives them nothing to probe. Over four and they cut you off, which means *they* choose what to dig into instead of you.
- **If you don't remember a number, say so.** "I'd have to check" scores as honest. A reconstructed number that contradicts your resume scores as invented.
- **Every story needs a "what I'd do differently"** ready, even when they don't ask.
- **Never go silent unannounced.** *"Let me think about that for a second"* — then take it.

### Why this matters more than it looks

Each interviewer is assigned specific LPs and takes near-verbatim notes. They don't score narrative quality — they score *evidence*. In the debrief they read each other's write-ups and vote, and the bar raiser has veto. A vague answer produces no data, and no data defaults toward no.

---

## Fix these first

### Say these correctly

| You've said | It is | Why it matters |
|---|---|---|
| "the **NVIDIA** database" | **the NVD** — National Vulnerability Database (NIST) | You've said it three times. It's the canonical CVE corpus; getting its name wrong tells a security-adjacent interviewer you don't know the domain you're claiming. **The single most dangerous thing in your prep.** |
| "the **Koala** architecture" | **CoALA** — *Cognitive Architectures for Language Agents* | Lower stakes, but it's inside your failure story, so you'll say it under pressure. |
| "**2 lakh** CVEs" | "**roughly 200,000**" | Won't parse for a US interviewer. You'll get a confused pause on a strong number. |
| Naming code-scanning products | Describe the **class** | If you name specific products and get one detail wrong you've handed them a reason to doubt the rest. Say: *"automated code-scanning agents — effectively sophisticated fuzzing: they work on the implementation and may or may not surface a flaw."* Stronger argument, zero risk. |

### Settle these

- **Observation window is one year.** Not six months. You've said both.
- **"They didn't have another choice"** — cut. Reads as cornering your stakeholders. They agreed with the diagnosis and still had a launch window.
- **"I was adamant"** — cut. Adamant + intern + non-technical stakeholders reads as inflexible. The LP is *Disagree and **Commit***, and your commit half is what scores.
- **"I think I supported the launch"** — hedging on your own contribution is an Ownership hit. Say what you did.

---

## Two judgments of yours I disagree with

### 1. "That review was wrong."

**I disagree because the circular-validation objection was fair, and your defense is only half an answer.** The reviewer's point: you derive a blueprint from the data, engineer features against it, then score users by conformance. "There are no labels, so nothing can leak" explains why you *had* to bootstrap — not why the bootstrap is valid. A sharp interviewer will land where the reviewer did, and "they were wrong" is a claim about persuasion.

**Here's what I'd do instead.** Concede the fair part, then defeat it with the thing that actually defeats it — the backtest:

> "That was a fair challenge, and I'd raise it too. The internal validation *is* self-referential — I built the blueprint and then scored against it, so on its own it proves nothing. That's why it isn't what we relied on. The evidence is the temporal backtest: I scored wallets using only pre-airdrop information, committed to a prediction, and checked it against what those wallets actually did over the following year. The blueprint never sees that outcome. Circular validation can't produce an out-of-sample result."

**The risk in your version** is that yours is a claim about persuasion and mine is a claim about evidence. Amazon scores the second. Keep the credit-card analogy — behavior is broadly similar across India and the US, differing mainly in currency and economic conditions, whereas crypto pools differ in token, size and valuation, which is why the blueprint has to *transfer* rather than generalize. It's a good analogy; it just isn't the proof.

### 2. "Research had no hard either/or, so I'll reuse the Zeru sufficiency story."

**I disagree because you described three clean either/or decisions and then said you didn't have one:** 675B versus 80B, simple graph versus concept-level knowledge graph, one-shot generation versus incremental build-and-verify. In the first you took the wrong option and corrected.

**The risk in your approach is worse than a weak answer.** Reusing one situation for two different questions is exactly the exposure you already have. Four interviewers compare notes; two of them hearing "sufficiency versus completeness at Zeru" for different prompts is what a debrief calls *narrow*.

---

## The fifteen stories

| # | Story | Source | Primary LP |
|---|---|---|---|
| 1 | The model that looked fine on paper | Zeru | Dive Deep |
| 2 | Weighted math before machine learning | Zeru | Invent and Simplify |
| 3 | One protocol, or all of them | Zeru | Think Big |
| 4 | Rules instead of credits | Zeru | Frugality |
| 5 | One hand behind my back | Zeru | Learn and Be Curious |
| 6 | No AI words | Zeru | Earn Trust |
| 7 | ⭐ Ground truth from the future | Zeru | Deliver Results / Dive Deep |
| 8 | Sufficiency versus completeness | Zeru | Have Backbone; Disagree and Commit |
| 9 | "You've built a score. So then what?" | Zeru | Customer Obsession |
| 10 | Why do you think it works? | Zeru | Hire and Develop the Best |
| 11 | ⭐ Two months on a technique I loved | OSU | Failure / Learn and Be Curious |
| 12 | Open weights wasn't a preference | OSU | Frugality / Are Right A Lot |
| 13 | ⭐ How faithful is the model? | OSU | **GenAI — they told you this is coming** |
| 14 | Reuse the vulnerabilities that exist | OSU | Think Big / Invent and Simplify |
| 15 | Is this circular validation? | Zeru | Earn Trust / Are Right A Lot |

---

### Story 1 — "The model that looked fine on paper"

**Serves:** Dive Deep (primary), Insist on the Highest Standards, Earn Trust
**Cue:** *A time you dug into a problem others had accepted / found a problem nobody else saw / disagreed with the status quo.*

#### Spoken answer

I joined Zeru as an AI engineering intern and inherited a wallet-credibility scoring system from the previous intern. It had real credibility behind it — there was a published paper on the approach, and the company had raised $200K with it as part of the story. So the assumption in the room was that it worked.

My task was to take it into production for a lending protocol. Before extending anything, I wanted to understand it, so I read the paper and then traced the actual code path.

What I found was that the pipeline — dimensionality reduction, then clustering — was doing real computation, but it wasn't driving the decision. The scores in production came out of hardcoded if-else thresholds. And when I worked backwards, that wasn't sloppiness, it was forced: the data is completely unsupervised. On-chain transactions have no labels. So there's no principled way to decide where a cluster boundary means "this wallet is risky." Someone had to pick those numbers by hand.

The thing that convinced me was the clustering itself. The approach swept k from 1 to 15 and compared the results — but with no ground truth, there's nothing to compare *against*. You're choosing between fifteen unfalsifiable answers.

I took that to my manager directly, with that reasoning, not as an opinion. He agreed. His next question was what the proper solution looked like, and I asked for time to explore before committing to one.

We also made a deliberate call not to make it about the person who built it. There was nothing to gain from that. We documented the technical defect and moved forward.

#### Ammunition

- **How did you find it?** Read the paper first, then traced the production code path rather than trusting the write-up. The gap between the two was the finding.
- **What exactly was wrong?** Not that clustering is invalid — that clustering was being used as a *decision* mechanism on data that couldn't validate a decision boundary.
- **Why is sweeping k a red flag?** Model selection needs an objective. With no labels there's no objective, so k gets chosen by whichever result looks reasonable to a human. That's the hardcoding, one level up.
- **Why not just fix the thresholds?** They'd need re-picking for every new protocol, and each protocol has a different configuration. It doesn't generalize — which was the actual business requirement.
- **Did you tell anyone above your manager?** → **[Open]**

#### Traps

- **Never say "bullshit," "worthless," or "wrong" about the person.** Say the defect. The risk is that it slips out under pressure because it's how you think about it privately.
- **Do not editorialize about the $200K.** Mention the paper and the funding *only* as context for why disagreeing was hard. If asked directly whether the company misled investors: you don't know what was represented to investors, you weren't in those conversations, and your concern was production behavior.
- "Were you being arrogant as an intern?" → you brought a falsifiable technical argument to your manager privately first, and he was the one who agreed.

---

### Story 2 — "Weighted math before machine learning"

**Serves:** Invent and Simplify (primary), Frugality, Are Right A Lot
**Cue:** *A time you simplified something / made a decision with incomplete information / chose the unpopular technical approach.*

#### Spoken answer

Once we agreed the inherited scoring approach wasn't going to hold, I had to propose a replacement. The obvious move — and the one people expected from an AI engineer — was a better model. I proposed the opposite: no machine learning at all to start.

My reasoning was that I knew what shape the output had to be. Ranking wallets on credibility should produce something close to a bell curve, with most users in the middle and the tails meaning something. That's a distribution I can construct directly with a weighted average and a simple linear function over engineered features. I didn't need a model to learn a shape I could already describe.

The argument I made to the team was that a deep network is multiplying weights by values, adding biases, and pushing that through a final function. That's not a different kind of machine — it's the same arithmetic with the weights learned instead of chosen. And on unlabeled data, "learned" doesn't mean much. So the question isn't whether we *can* add a network, it's what it buys us.

I committed to a narrow claim: I'd build a proof of concept that handled about 70% of cases well, and we'd look at the results before deciding anything else. That was deliberate — I didn't want to promise edge cases I couldn't cover.

It hit that. The scoring worked across different pools and protocols even though each one has a different configuration, because the weights were parameterized rather than hardcoded.

Where it did fall down was the edge cases — the boundary behavior wasn't smooth. So *that's* where I added a small multilayer model: not to produce the score, but to smooth and handle the cases the linear function got wrong. I held it to a 5% deviation from the weighted-math baseline, so the model could explore interlinked relationships without drifting away from behavior we'd already validated.

#### Ammunition

- **Why 70% and not more?** A number you could commit to and defend. Promising full coverage on a system you'd just diagnosed as unvalidatable would repeat the previous mistake.
- **Why is 5% the right slack?** Enough freedom to smooth the boundaries, tight enough that the model can't quietly invent a different scoring function than the one that was validated. A guardrail, not a tuned hyperparameter.
- **"You said no labels — where did 5% error come from?"** It's **deviation from the blueprint, not error against ground truth**. Distillation with a guardrail: the weighted-math blueprint produces the scores, the network trains on those with bounded deviation.
- **Isn't this just distillation?** Yes, in shape. Naming it that way is a strong move if a technical interviewer probes.
- **Where did the weights come from?** Feature engineering and thresholds worked out jointly with the CEO — **your ML judgment, his domain judgment.** Say the split explicitly.
- **What if the simple version had failed?** You'd have learned it in weeks instead of shipping another unvalidatable system, and you'd have the feature engineering either way.
- → **[Open: did you verify the 5%-deviation model was *better* than the blueprint, or only within tolerance? The backtest is the natural answer.]**

#### Traps

- Don't let this become "AI is overrated." It's *this data had no labels, so learned weights had nothing to learn from* — a claim about the problem, not a general opinion.
- Have the ML layer ready in the same breath. Tell only the simple half and you may read as an ML engineer who avoids ML.

---

### Story 3 — "One protocol, or all of them"

**Serves:** Think Big (primary), Ownership, Learn and Be Curious
**Cue:** *A time you expanded the scope of your work / thought bigger than your assignment / took on something nobody asked you to do.*

#### Spoken answer

My assignment was scoring users on one lending protocol. In my first week I asked a different question: instead of one model per protocol, could we build one algorithm that generalizes across all of them?

Two things pushed me there. First, one-model-per-protocol doesn't scale — every new protocol means new hand-tuned thresholds, which is the same failure mode I'd just diagnosed. Second, a score that only says "this user is good or bad" is throwing away most of what the data can tell you.

The design idea came from outside the domain. I was using a Chase credit card at the time, and two things about credit scores stood out. One is that the score is explained — you can see which factors moved it. The other is that early on, with thin history, the score swings a lot, and it stabilizes as history accumulates. Both are properties I wanted, and neither needs machine learning to produce.

So the structure I built was a blueprint per protocol: for a given protocol and configuration, establish what stable behavior looks like, then rank users against that. Because the blueprint is derived rather than hardcoded, it transfers to a pool it's never seen.

That let the score carry more than one signal — whether someone behaves like a reliable borrower or a lender, and separately whether the wallet is behaving like a bot, which I approached with graph traversal over transaction structure. Then the question became whether all of that could aggregate into one universal score without losing the underlying factors.

The scope I pushed hardest for was airdrops — that was my proposal. That turned out to be the use case with the clearest business value, and it's the one that got validated on real data.

#### Ammunition

- **Why does the blueprint transfer?** It encodes *behavior relative to a protocol's own stable configuration*, not absolute thresholds. Different pool, different configuration, same relative ranking logic.
- **Why credit scores as the analogy?** Same problem shape: rank entities on trustworthiness from behavior alone, with explainability and history-length sensitivity as requirements.
- **How do you detect a bot?** Graph traversal over transaction structure — the relationships between wallets rather than the properties of one wallet.
- **What did you drop?** The agent-based per-transaction deep analysis was a proof of concept when your internship ended. Naming an unfinished thing is a strength.
- **Was the scope expansion welcome?** They got visibly excited once the airdrop numbers came in. Before that it was a harder sell.

#### Traps

- Don't tell this as "I decided to do more." Tell it as "the narrow version had a specific failure mode and here it is." Scope expansion without a stated reason reads as an engineer who won't finish the assignment.

---

### Story 4 — "Rules instead of credits"

**Serves:** Frugality (primary), Invent and Simplify, Bias for Action
**Cue:** *A time you did more with less / worked under a resource constraint / found a cheaper way.*

#### Spoken answer

A dependency in this system was that on-chain transactions come in essentially untagged — you get a transaction ID and the addresses, but not what kind of operation it was. Credit-card data comes classified; this doesn't. And scoring behavior requires knowing whether something was a deposit, a loan, a swap.

The company had a partner doing that classification, largely by hand, and we were metered on it — a fixed pool of credits. At the volume I needed for backtesting across protocols, that budget was going to run out well before the analysis was done.

Rather than ask for more budget, I looked at what was actually distinguishing the classes. The transaction signatures had enough structure to separate the common operation types, so I wrote a rule-based classifier — a small set of rules per category for deposits, lending, swaps — and validated it against the already-classified data we'd paid for.

That turned a metered dependency into something I could run at whatever volume the analysis needed, and it kept the credits available for the cases the rules genuinely couldn't resolve.

#### Ammunition

- **Why not train a classifier?** Same reason as everywhere else — no labels at the volume needed, and the rules were falsifiable against data already paid for.
- **How did you validate it?** Against the partner's existing classified set. That set *was* labeled, which made it the one place supervised evaluation was actually available.
- **What did it miss?** Rules handle common operations; exotic contract interactions are where they break. → **[Open: roughly what fraction did the rules cover?]**
- **What did it unblock?** The backtest volume in Story 7. Without this, the airdrop analysis doesn't happen at scale.

#### Traps

- This story is short and that's fine. It's your cleanest Frugality answer and you almost didn't mention it. Don't pad — let them probe.

---

### Story 5 — "One hand behind my back"

**Serves:** Learn and Be Curious (primary), Earn Trust, Ownership
**Cue:** *A time you had to learn something quickly / worked outside your expertise / got up to speed in an unfamiliar domain.*

#### Spoken answer

I came into Zeru with no crypto background at all. My instinct was to treat it as a pure data problem — here are transactions, here are features, build a model.

I caught myself fairly early, and the reason I caught it is uncomfortable: that was exactly what the previous intern had done. Treating it as data alone is how you end up with a technically valid pipeline that means nothing in the domain. I was about to repeat the mistake I'd just spent two weeks diagnosing.

Working from data alone was like fighting with one hand behind my back — I could build a clustering mechanism, but I couldn't tell whether the thing I built was relevant to what the business actually needed.

So I changed approach. I did self-study first so I wasn't burning expert time on fundamentals, and then set up sessions with the CEO, who is genuinely deep in the crypto and DeFi domain even though he isn't an ML person.

The thing I'd point to as the actual skill is *how* I used those sessions. I didn't bring a list of questions. I'd walk through the whole picture as I understood it — here's the problem, here's my approach, here's what I think this means — and let him correct the frame. That surfaces the wrong assumptions, which a question list never does, because you don't know which assumptions to ask about.

That's where the feature engineering and the thresholds actually came from: my judgment on the modeling side, his on what the behavior means in the domain. And when he told me the simple weighted approach was realistic and a good way to start, that was what got the rest of the stakeholders comfortable.

#### Ammunition

- **Name something you got wrong early.** → **[Open — still needed. This is the question that separates a real learning story from a narrated one.]**
- **Why not just ask questions?** A question list only covers assumptions you know you have. Presenting your whole frame exposes the ones you don't.
- **How did you avoid wasting his time?** Self-study on fundamentals first; expert sessions only for domain judgment you can't get from reading.

#### Traps

- The "I was repeating the previous intern's mistake" line is the strongest sentence in your entire bank. Say it plainly and don't soften it. Self-diagnosis before consequences is exactly what Amazon is trying to detect.

---

### Story 6 — "No AI words"

**Serves:** Earn Trust (primary), Are Right A Lot
**Cue:** *Explaining something technical to a non-technical audience / getting buy-in / building trust with a skeptical stakeholder.*

#### Spoken answer

The people I had to convince at Zeru were the CEO, CFO, and CTO. They're extremely strong in crypto and on the financial side, but they're not machine-learning people. And I was proposing to throw out an approach that had a published paper behind it and had helped raise money — proposed by an intern, six weeks in.

The failure mode I wanted to avoid was winning on vocabulary. If I said "the previous approach lacks a validatable objective under unsupervised conditions," they'd have to either take my word for it or defer to the paper. Neither builds trust.

So I explained mechanisms in terms they could evaluate themselves. A deep learning model, I said, is multiplying weights by values, adding biases, and running that through a function at the end. Once that's on the table, the real question becomes obvious without any jargon: where do the weights come from? And on data with no labels, there's no honest answer. That's a claim they could check against their own understanding of their data rather than against my credentials.

I also brought numbers rather than argument wherever I could — a comparative study of what the two approaches produced.

The thing that actually moved the room, though, wasn't me. It was that the domain expert independently said the simple approach was realistic and a sensible place to start. I'd spent enough time with him that he could evaluate it on his own terms. That was worth more than any explanation I could have given.

And on the previous intern's work — my manager and I made an explicit decision not to make any of it about him. The defect was documented technically and we moved on.

#### Ammunition

- **What was the comparative study?** → **[Open — high priority. What did you compare against what, and what were the numbers?]**
- **Did anyone stay unconvinced?** Answer honestly. "Everyone agreed" is weaker than a named holdout and how you handled them.
- **Why does the DL explanation work?** It moves the argument from *whose authority do you trust* to *does this data have labels* — a question they can answer themselves.

#### Traps

- Don't claim you convinced everyone by force of explanation. You didn't — the domain expert's endorsement did it, and saying so is a *stronger* Earn Trust answer.

---

### Story 7 — ⭐ "Ground truth from the future"

**Serves:** Dive Deep, Deliver Results, Insist on the Highest Standards, Customer Obsession (partial)
**Cue:** *How do you know your work is correct? / Your most significant technical accomplishment / a time you used data to make a decision.*

#### Spoken answer

The hardest problem in this project wasn't building the score. It was proving the score was right, on data with no labels. There's nothing to check against — so most of what I built could have been elaborate and meaningless, which is exactly what happened to the version I inherited.

I attacked it in two layers.

The first was behavioral invariants — properties that must hold if the score means anything, whether or not I know the true answer for any individual wallet. Tiers had to separate: high-scoring wallets should show visibly better profiles than low-scoring ones. Bad actions had to move the score down, every time. And the effect of past behavior had to decay over time, the way credit history does. Those are falsifiable without labels, and I tested them directly.

The second layer is the one I'd actually defend. Instead of finding ground truth, I created it out of time. I scored every user as of the day before an airdrop — using only information available at that point — and turned the score into a specific prediction: these wallets will dump the tokens. Then I carried it forward and observed what those wallets actually did after distribution. The future is the label. Nothing about the outcome is available to the model at scoring time.

I ran that across four airdrops, observing a year of post-distribution activity. The results: up to 87% lower fraud exposure, 20% to 112% higher token retention depending on the airdrop, and $7.3 million in value identified as having been misallocated — tokens that went to wallets farming the drop rather than to the people the distribution was actually meant for.

Zeru published the results publicly. And the algorithm is still in production — the company uses it for their own token launches now.

#### Ammunition

- **Isn't a backtest just overfitting to history?** No — scoring uses only pre-airdrop information and evaluation is strictly post-distribution. A temporal holdout, the strongest available design when prospective testing isn't possible.
- **Why four airdrops?** Independent events, different protocols and configurations. One would be an anecdote; the 20–112% spread is itself evidence it generalizes rather than fitting one case.
- **Why the wide range?** Different airdrops have different baseline abuse levels. Quote the range, never only the 112%.
- **How did you define "dumped"?** → **[Open: what was the behavioral criterion?]**
- **Who is the customer?** Your Customer Obsession bridge: the real participants whose allocation is diluted by wallets farming the drop. The $7.3M is *their* money.

#### Traps

- Use exact figures. Never "around a hundred percent or something."
- Lead with the *problem* (no labels), not the result. The result is impressive; why you can trust it is what's being tested.

---

### Story 8 — "Sufficiency versus completeness"

**Serves:** Have Backbone; Disagree and Commit (primary), Bias for Action, Deliver Results, Insist on the Highest Standards
**Cue:** *A disagreement with your manager or leadership / a tradeoff you didn't like / a time you were overruled.*

#### Spoken answer — the order of these paragraphs is the whole story

I disagreed with leadership about what "done" meant before a launch, and I lost the first round of that argument.

I'd told them the inherited scoring approach was not something we should put into production, and I'd given the technical reason. My manager agreed with the diagnosis. But agreeing on the diagnosis didn't change the calendar — there was a launch window, and they needed something running by it. What they wanted was minimal and sufficient. What I wanted was complete, because I'd just spent weeks on what happens when you ship a scoring system you can't validate.

So I committed to their timeline. I shipped the weighted-math version by the date, and I was explicit about what it did and didn't do: it handled about 70% of cases well, and the edge cases weren't covered. That mattered more than shipping something that looked finished — the last version failed precisely because nobody had stated its limits.

Then I made my case again, with evidence instead of opinion. I built the proof of concept for the extension and ran the comparative study so the difference between sufficient and complete stopped being my judgment against theirs and became a number they could look at. And I picked the strongest possible ground to argue on: airdrops, where the gap had direct financial consequences.

That's what turned it. Once the airdrop backtest produced real numbers, the appetite for the fuller version showed up on its own. I never had to win the original argument — I just had to make it cheap for them to change their mind.

What I'd do differently: I absorbed the cost of that disagreement by working extra hours instead of putting the tradeoff on the table as a scheduling decision. It worked, but it doesn't scale, and it meant nobody else could weigh in on whether the extra scope was worth the time.

#### Ammunition

- **What exactly did you say to them?** That the model was wrong and shouldn't go to production, with the unsupervised-data reasoning. Manager agreed and asked what the right solution was; you asked for time to explore before committing.
- **How did you commit?** You shipped their version, on their date, and stated its limits honestly instead of overselling it.
- **Were you right?** *"Right about the direction, wrong about the urgency. Their launch window was a real constraint I was discounting."* Saying that out loud is what makes the story land.
- **Was the extra work sustainable?** No, and say so first — that's your "what I'd do differently."
- **What if they'd never come around?** The sufficient version was in production and working. You'd have escalated with the backtest numbers rather than kept building on your own time.
- **What was the comparative study?** → **[Open — high priority]**

#### Traps

- **Never open with "I worked on it in my free time."** That is not the story. The story is *I shipped their version on their date, then I brought data.* If free time comes up at all, it comes up in the "what I'd do differently," framed as a mistake.
- Don't say you were "adamant." Don't say they "had no other choice."

---

### Story 9 — "You've built a score. So then what?"

**Serves:** Customer Obsession (primary), Think Big
**Cue:** *Working backwards from a customer / a time your first deliverable wasn't what was needed.*

#### Spoken answer

I delivered the first working version of the scoring system, and the response I got was a question I didn't have an answer to: *you've built a score — so what? What is it telling me?*

That landed hard, because it was right. I had a number with good properties and no idea who it was for. I'd optimized the artifact instead of the outcome.

So I stopped building and worked backwards from what the score would let someone *do*. Two things came out of that. One was behavioral: the score can characterize whether a wallet behaves like a reliable borrower or a lender, or like a bot. The other was the one with real money attached — airdrops.

An airdrop distributes tokens to a protocol's participants. The abuse pattern is that one person farms it across many wallets, collects a disproportionate share, and dumps. Every token that goes to a farmed wallet is a token that doesn't go to a real participant. Those people never asked for my score and never knew about it, but they're who the work is actually for — the diluted honest user.

Once I framed it that way, the requirements changed. It wasn't enough to rank wallets; the score had to be defensible before the distribution, because that's when the decision gets made. That's what drove the whole backtest design — scoring only on pre-airdrop information and checking it against a year of what actually happened.

The number I'd point to is $7.3 million in misallocated value identified across four airdrops. That's not the company's money. That's the participants'.

#### Ammunition

- **Who's the customer, precisely?** The honest protocol participant. Zeru is the buyer; the participant is the beneficiary. Say both, and say you know the difference.
- **How did the customer change the design?** The decision happens *before* distribution, which forced the temporal design of the evaluation.
- **What did you stop doing?** Adding features to the score. It was already good enough for a use case that didn't exist yet.

#### Traps

- **Never say "I had to satisfy the stakeholders."** Those are executives. Amazon draws that line hard, and answering with stakeholders shows you don't know where it is.
- Own the miss. "My first version was an artifact with no customer" is the reason this story scores.

---

### Story 10 — "Why do you think it works?"

**Serves:** Hire and Develop the Best (primary), Earn Trust, GenAI usage (partial)
**Cue:** *Mentoring / developing someone / giving difficult feedback / raising the bar on your team.*

#### Spoken answer

Once the scoring work started showing results, the company hired a junior engineer and I was responsible for bringing him up to speed.

He was fast. He'd come back with hundreds of lines of working code very quickly, using an LLM. The problem showed up the first time I asked him why he'd structured something a particular way — he couldn't tell me. Not because he was careless, but because he'd handed the model the decision, not just the typing. And code you can't explain is code you can't debug, which meant every problem would come back to me.

I didn't tell him to stop using the tools — that would have been both unrealistic and wrong. Instead I borrowed something from my research advisor. When I went down a bad path, he never said "don't do that." He'd ask *why do you think your solution works?* — and I'd usually find the hole myself. It's slower, and it's the only version that sticks.

So that's what I did. I made the rule that he had to be able to defend the approach before the code mattered — walk me through why this structure and not another one. If he couldn't, we'd back up to the problem and reason it out, and *then* he could generate the implementation.

I also picked something we could learn together rather than only correcting him — agent memory, which was new to both of us. Working through it side by side changed the relationship from review to collaboration, which made the feedback land better.

The change I saw was that he started arriving with the reasoning already done. Same speed, defensible output.

#### Ammunition

- **Isn't this anti-AI?** No — the distinction is delegating the *implementation* versus delegating the *decision*. You use these tools heavily yourself; see Story 13.
- **How did he take it?** → **[Open: any friction?]**
- **What if he hadn't changed?** You'd have escalated to your manager rather than absorbing his review load, which is what you were doing.
- **Why the joint agent-memory work?** Correcting someone repeatedly makes you an auditor. Learning something alongside them makes you a colleague, and the corrections cost less.

#### Traps

- Do not make him look stupid. "He was moving fast and the code worked, but he couldn't defend the choices" is fair and generous. "He had no answer" said flatly is an Earn Trust hit.
- Name the professor's method explicitly as something you copied. Adopting a mentor's method deliberately is a stronger signal than being good at it by instinct.

---

### Story 11 — ⭐ "Two months on a technique I was in love with"

**Serves:** Learn and Be Curious, Earn Trust, Are Right A Lot (inverted), Dive Deep
**Cue:** *A failure / a time you were wrong / the hardest feedback you've received / your greatest weakness.*

#### Spoken answer

The clearest failure I have is from my research assistantship, and it cost about two months.

I was building a pipeline to find logical flaws in a protocol specification. While I was designing it, I came across CoALA — cognitive architectures for language agents — and agent memory generally. I found it genuinely elegant, and I convinced myself it belonged in my solution.

It didn't. My pipeline processes a specification document into a formal model. It's not a long-horizon interactive agent; there was no state across sessions that needed remembering. I was solving a problem I didn't have.

My advisor saw it before I did, and he said so — repeatedly. I was stubborn about it. I kept trying to find the place where it would fit, for something like one to two months, on a project where the actual bottleneck was elsewhere entirely.

What eventually broke it was that I couldn't answer his question. He never told me to drop it; he kept asking *why do you think your solution works* — and every time I tried to write down what agent memory was buying me, the answer came out as "it's the right architecture," which isn't a reason.

The honest diagnosis is that I'd become attached to a technique and then went looking for a justification, rather than starting from the requirement. And I discounted a warning from the person with the most context on the project, for weeks, because I wanted to be right.

What I changed: before I adopt any component now, I write down what breaks without it. If I can't complete that sentence, it isn't a requirement, it's an interest. That's what caught the next one — I'd assumed I needed a much larger model, and writing down what specifically failed at 80B showed me nothing did.

#### Ammunition

- **What did the two months cost?** The pipeline schedule. Be specific about what didn't get built.
- **Why didn't you listen?** Don't dress this up. You were attached to the idea and you wanted it to be right.
- **How do you know the discipline works?** Story 12 is the test case, and it went the other way.
- **What would you tell your advisor now?** That he was right and it took you too long — say it plainly.

#### Traps

- **Do not end with "and then I understood his point."** That's the passive version and it puts the agency on him. End with the rule you now apply and the case where it fired.
- Don't pick a failure with no cost. Two months is real. Say the number.

---

### Story 12 — "Open weights wasn't a preference, it was a requirement"

**Serves:** Frugality (primary), Are Right A Lot, Dive Deep, Ownership
**Cue:** *A decision you made with incomplete information / a tradeoff you had to commit to / a time you were wrong.*

#### Spoken answer

Early in the research pipeline I had a resource decision that was hard to reverse. Ask for the large model and I'd wait on an allocation. Commit to the small one and I was committed — going back later would mean waiting and justifying it again.

Three constraints shaped it. I needed a strong reasoning model. I needed a long context, because the input is a 600-page protocol specification. And it had to be open weights and run on our own hardware — that one wasn't negotiable. The work generates security attacks against a protocol. Sending vulnerability research through a third-party API is not something I was willing to do, regardless of the terms.

The cost pointed the same way. At the context sizes I was working with, ten API calls near a million tokens is on the order of a hundred dollars — for ten calls, on a pipeline whose whole point is running many iterations. Self-hosting turns that into a fixed cost.

So I'd asked for the largest option — a 675-billion-parameter model, on eight GPUs. And that assumption was wrong. Before committing I ran the real task on an 80-billion-parameter instruct model with a 256K context, and it was sufficient for both the specification modeling and the attack generation.

I'd misdiagnosed the bottleneck. The task isn't reasoning-limited, it's grounding-limited — the model needs the right slice of the specification in front of it, not more parameters. And a bigger context window isn't the answer either; long contexts degrade in the middle, so I deliberately don't fill it. Retrieving the right twenty pages beats stuffing in two hundred and fifty.

Running on the smaller model freed the compute and made every iteration faster, which is what actually governs progress on a research pipeline — how many times you can run it in a day.

#### Ammunition

- **Why open weights specifically?** Two independent reasons — **lead with the security one**: you're producing attack material against a live protocol. Cost is second. Most candidates only have the cost argument; data governance is the more senior instinct.
- **Why was the decision hard to reverse?** Allocation. Committing small meant re-justifying if you were wrong.
- **How did you test sufficiency?** → **[Open: what did you compare, against what standard? Weakest link in this story.]**
- **What is "lost in the middle"?** Retrieval accuracy degrades for content in the middle of a long context. Consequence: build retrieval, don't lean on window size.

#### Traps

- Frame it as *I tested the assumption before committing*, not *the small one happened to work*. What's scored is that you checked.
- Don't skip the part where you were wrong. "I asked for the 675B and I didn't need it" is what makes this credible.

---

### Story 13 — ⭐ "How faithful is the model?" — your GenAI answer

**Serves:** the invitation's explicit GenAI question, Insist on the Highest Standards, Dive Deep
**Cue:** *Your experience with GenAI tools — what went well, what you'd do differently, and the effect on your outcome or efficiency.* **Amazon's invitation named this. Have it loaded.**

#### Spoken answer

The place I leaned on GenAI hardest was also where it was riskiest, so it's the honest example.

My pipeline takes a protocol specification — about 600 pages — and produces a formal model of it, roughly 6,000 lines of formal specification language. An LLM does the translation. The obvious question came back immediately: **how faithful is that model to the specification?** And unlike Python, I can't just read it and tell. It's an abstraction of 600 pages of prose, and if the abstraction is wrong, every result downstream is meaningless — I'd be verifying a protocol that doesn't exist.

I got stuck there for a while, because one-shot generation gives you nothing to check against.

What I did was rebuild it as an incremental construction with verification at every step, driven through Claude Code. I started from the smallest environment that's still a real scenario — two electric vehicles, one public charging station and one private one — verified that, then added one element of the specification at a time and checked correctness after each addition. Instead of one unverifiable 6,000-line artifact, it becomes a sequence of small changes each of which either holds or doesn't.

That worked. Two things went well: faithfulness became something I could actually argue for rather than assert, and it avoided pushing enormous contexts through every request, which is both expensive and less reliable.

**What I'd do differently, and I'd do it first next time:** the checking at each step was done by an LLM acting as reviewer, because I was under time pressure and didn't build a proper evaluation harness. That burned a very large number of tokens and it's the weakest link in the whole pipeline — an LLM judging LLM output. The right answer is a real evaluation stage built into the pipeline, with checks specific to formal modeling. And I want to be clear that it isn't trivial — you can't hand a model a chunk of text and ask for correct formal specification the way you might with Python. That's exactly why it deserved a proper harness instead of a shortcut.

The net effect: the approach got me a defensible model and one concrete security attack on the protocol, at a token cost I'd call indefensible.

#### Ammunition

- **What is the tool doing versus what are you doing?** It does the translation. You designed the decomposition, the verification order, and the checks. That distinction is the whole answer.
- **Why not one-shot with a big context?** No verification surface, and long-context degradation. Incremental construction gives you a bisectable failure.
- **How much did it cost?** → **[Open: scale, if you know it]**
- **What did it produce?** One security attack on ISO 15118, derived from the specification rather than the implementation.
- **What's next?** Extending across the NVD corpus — roughly 200,000 CVEs — which is why the token economics have to be fixed before it scales.

#### Traps

- **Don't skip the "differently" half.** The invitation names it explicitly. "It went great" fails this question outright.
- You used the tool aggressively, you know exactly where it was unsound, and you can name the fix. Most candidates offer "it made me faster."

---

### Story 14 — "Reuse the vulnerabilities that already exist"

**Serves:** Think Big, Invent and Simplify, Frugality, Dive Deep
**Cue:** *The most innovative thing you've done / your most significant technical contribution.*

#### Spoken answer

The research question was whether you can find logical flaws in a communication protocol *before* it's implemented — from the specification itself, not the code.

That's a deliberate departure from where the field is going. Automated code-scanning agents are getting good, but they operate on the implementation and they're effectively a sophisticated form of fuzzing: they may surface a flaw and they may not, and they can't find a flaw that's in the design rather than the code. A protocol specification is written before anything is built. If the logic is wrong there, every correct implementation of it is wrong.

The problem is coverage. What attacks do you even test for? Enumerating them from scratch for every protocol doesn't scale, and it's expensive in compute.

My contribution was to stop generating and start transferring. There's a public corpus of known vulnerabilities — the NVD, roughly 200,000 CVEs. A vulnerability found in one protocol is often structurally the same as one that applies to another; the entities differ, the logical shape doesn't. So I built a mapping from a source protocol's known vulnerability to the target protocol's specification, and used that to drive attack generation. Prior work becomes the search space instead of the model's imagination.

We did a literature survey before committing, and as far as we could establish, this hadn't been done.

Underneath it, I'd assumed a hybrid search with a straightforward graph over the specification would be enough for retrieval. It wasn't — protocol specifications are heavily interlinked, so a document-level graph loses exactly the connections that matter. I rebuilt it as a concept-level knowledge graph, with an LLM judging traversal.

It's produced one concrete attack on ISO 15118 so far. It's not finished — the full CVE corpus is the next stage, and implementing the attack is with a teammate now. Being early is the honest description.

#### Ammunition

- **Why not just scan the code?** Design flaws survive correct implementation. Also, at specification stage there is no code.
- **Why does CVE transfer work?** The logical structure of a vulnerability generalizes even when the entities don't.
- **How do you know it's novel?** A literature survey — cite it as due diligence and don't overstate. "As far as we could establish" is the right hedge.
- **Why did the simple graph fail?** Specifications cross-reference heavily; a document-level graph preserves structure but not concepts, and the flaws live in the concept relationships.
- **What's the LLM-as-judge doing?** Deciding which concept edges to traverse during retrieval. Same weakness as Story 13 — the piece that needs a real evaluation harness.

#### Traps

- **Say NVD.** Not "the NVIDIA database."
- Describe scanning agents as a *class*, not by product name.
- Say "one attack so far, and it's incomplete." Overclaiming an unfinished research pipeline is the easiest way to lose this story.

---

### Story 15 — "Is this circular validation?"

**Serves:** Earn Trust, Are Right A Lot, Dive Deep, Insist on the Highest Standards
**Cue:** *Receiving criticism you disagreed with / defending your work / convincing a skeptic.*

**Read "Two judgments of yours I disagree with" above before rehearsing this. The framing change is the whole story.**

#### Spoken answer

After the scoring work, the company wanted to publish it. In review, someone technical raised the sharpest objection the work has received: *isn't this circular validation?* You derive a blueprint of normal behavior from the data, engineer features against that blueprint, then score users by how well they match it — so you're confirming your own assumptions.

My first instinct was that they'd misunderstood. They hadn't. It's a fair challenge, and I'd raise it myself now.

Where I landed is that the objection is correct about the internal validation and doesn't touch the actual evidence. Deriving the blueprint from the data isn't a choice — the data is unsupervised, there are no labels, so any starting point has to be bootstrapped from behavior. And I agree that validating the score against the blueprint proves nothing on its own.

But that isn't what the claim rests on. The evidence is out-of-sample and out-of-time: wallets scored using only pre-airdrop information, a committed prediction about who would dump, checked against a year of actual post-distribution behavior across four airdrops. The blueprint never sees that outcome. Circular validation cannot produce an out-of-sample result — that's the property that distinguishes them.

The part that took the longest was explaining why the blueprint has to transfer rather than generalize. My analogy was credit scoring: credit behavior looks broadly similar in India and the US, differing mainly in currency and economic conditions. Crypto pools aren't like that — token, size, valuation and incentives all differ, so there's no single population to generalize over. The blueprint carries the context of a specific pool.

It took a long conversation rather than a good slide. I was the intern in that room — normally my manager handles those meetings — but I'd built it, so I was the one who could answer.

#### Ammunition

- **Was the reviewer wrong?** No. Say that clearly. They were right about the internal validation and it made the paper better.
- **What's the crisp distinction?** Circular validation can't produce an out-of-sample result. The backtest is out-of-sample in time.
- **Did the paper change?** → **[Open: did you change anything in the work, or only the explanation?]**
- **Why were you in that meeting?** You'd built it. Your manager normally handles stakeholders; the responsibility followed the knowledge.

#### Traps

- **Never say "the review was wrong."** A sharp interviewer may agree with the reviewer, and then you're defending a position you don't need.

---

## The three openers

### Opener 1 — "Tell me about yourself"

**The belief you're carrying is wrong.** You said calling yourself an AI engineer would be a red flag in an SDE loop. **It isn't. Concealing it would be.** They have your resume — it says AI/ML on every line. If you open with something that dodges it, the interviewer's first thought is *why is he avoiding the obvious thing*. Own it in the first ten seconds and then say where you're going. That converts your biggest liability into evidence of self-awareness, before anyone has to ask.

**Say your name.** Whoever told you that's a waste of time was wrong. And cut *"systems that work, systems that can think"* — it could be said by anyone about anything.

> "I'm Shekar. I just finished my master's in computer science at Ohio State, where I was a graduate research assistant working on protocol security — building a pipeline that finds logical flaws in a communication specification before anybody implements it.
>
> Before that I spent a summer at Zeru building a credibility scoring system for on-chain wallets. That's the work I'd point to. I inherited a model that looked strong on paper and turned out to be hardcoded thresholds underneath, and I rebuilt it starting from simple weighted math rather than a model, because the data had no labels and there was nothing for a model to learn from. The hard part was proving it was right with no ground truth — so I scored wallets using only the information available before an airdrop, committed to a prediction, and checked it against a year of what those wallets actually did. Across four airdrops it identified about $7.3 million in tokens that went to wallets farming the drop instead of real participants. It's still running; the company uses it for their own launches now.
>
> The thread through both is that I keep ending up on the same question — not does this work once, but does it hold up. Which is why I'm interviewing for SDE rather than a research role. My research works for the handful of people who run it. I want to build things that work for millions, and that's a software engineering problem."

**Notes.** The last paragraph pre-empts "why SDE" before it's asked; drop it if the interviewer looks impatient. This is a **trailhead, not a summary** — three things are deliberately half-explained so they choose what to pull. Do not exceed two minutes.

---

### Opener 2 — "Why Amazon?"

**Your current answer will be scored as low-effort.** "It's been a dream since my bachelor's," "the workplace and the opportunities," "learning from expert SDEs," "building my foundation" — every one is about **what Amazon gives you**, and interviewers hear it from most candidates. Two are actively harmful: **"to build my foundation"** frames Amazon as a training program you'll leave once trained, and **"childhood dream"** is unverifiable and reads as juvenile in a professional room.

You said you don't have a real answer. You do — you gave me two while talking about something else.

> "Two reasons, and I'll be concrete rather than complimentary.
>
> The first is scale, and I mean it as a technical statement. Everything I've built works for a small number of users. My research runs for the people in my lab. The models I've served, I served on my own hardware for a handful of users. The problems I actually find interesting only appear past that point — behaviour under load, and whether the thing keeps working when nobody's watching it. Amazon is one of a very small number of places where that's the ordinary condition of the work rather than something you're aiming at.
>
> The second is more specific: I'm already a customer. I have the AWS Solutions Architect certification, and my own projects run on it — Kubernetes workers, message queues, caching layers. I've been on the using end of this infrastructure enough to want to be on the building end.
>
> And one thing I'd add that most people wouldn't consider a draw: I've spent two years writing papers and defending them in review, and a summer arguing a technical case to executives who weren't engineers. Amazon runs on written narratives rather than slide decks. That's a place where the thing I've spent two years getting good at is actually load-bearing."

**Notes.** The third paragraph is the differentiator — almost no L4 candidate connects Amazon's writing culture to their own record, and yours supports it. Only say it if you're comfortable being asked *tell me about a time your writing changed a decision* — Story 15 is that answer.

---

### Opener 3 — "Why SDE, not applied science?" and "Would you take an applied science role?"

**It isn't a trap.** It's a plain question about whether you'll be satisfied in the job they're filling. It only becomes a trap if you answer evasively, because evasion is what tells them the honest answer is yes.

> "Not right now, and for a specific reason rather than a modest one. I've been on both sides of the gap between research that works and a system that serves, and the second one is where I'm weakest. I'd rather build that depth properly than skip past it. If I move toward research later, I'd want real engineering underneath it — I've seen what research looks like when it doesn't have that, because I've been the person it fell over on."

**Never say:** "the scope of ML is reducing" (contestable, and you may be saying it to someone whose team is ML), "infrastructure is the gold mine" (reads as following the money), "research is very competitive out there" (this is the exact suspicion the question tests — never volunteer it), or that you'd be a better fit for a different role entirely.

**Your proof, when they ask what you've done to prepare:** stateless Kubernetes workers, RabbitMQ queues, Redis semantic caching, 35% latency reduction, 60% cache hit rate; serving at 882 tok/sec with 1.0s p95. **That's systems work, not modelling work.** Cite that, not the interview prep.

**On the PhD.** Don't volunteer it — it answers a departure question nobody asked, and in a 60-minute round every sentence should be working for you. **If asked directly, answer honestly:** *"I'm interested in going deeper technically over time and I haven't ruled out a research degree, but it isn't a near-term plan."* Part-time study alongside industry work is common and holds nothing against you. An evasive answer to a direct question is the actual risk.

---

## "We" versus "I"

Your instinct — "we" for collective work, "I" for your own contribution — is right, and better than most candidates'. One refinement: **don't rely on the pronoun to carry it.** Under pressure, a listener taking notes hears "we" and records *team*.

Name the split as a fact instead:

> ❌ "We did a literature survey and then we built the mapping."
> ✅ "The literature survey was joint. **The CVE-transfer idea was mine** — that's the part I'd defend as my contribution."

> ❌ "We did the feature engineering."
> ✅ "**I designed the scoring function; the CEO supplied the domain thresholds.** The split was ML judgment versus domain judgment."

This is also your answer to *"what was your contribution versus the team's?"* — a guaranteed follow-up.

### "How did an intern get that much responsibility?"

You flagged this yourself. It's coming. Keep it short and don't sound defensive:

> "Two things. The scoring work had a credible result behind it, so my manager trusted me with the algorithm. And I was given real freedom to explore and to fail — both there and with my research advisor. Neither of them said 'don't do that.' They asked me why I thought my approach would work, and made me answer it."

Then stop.

---

## Round assignment

Fifteen stories across three situations. Assign them so no interviewer hears the same situation twice, and so the Zeru-heavy rounds land on different *aspects* of Zeru.

| Round | Likely LPs | Lead with | Backup |
|---|---|---|---|
| **Coding round 1** (10–15 min LP) | Deliver Results, Bias for Action | 8 — sufficiency vs completeness | 12 — open weights |
| **Coding round 2** (10–15 min LP) | Learn and Be Curious, Dive Deep | 11 — the two-month failure | 5 — one hand behind my back |
| **OOD round** (10–15 min LP) | Invent and Simplify, Think Big | 14 — CVE transfer | 2 — weighted math first |
| **Bar raiser** (full hour, 3–4 stories) | Customer Obsession, Ownership, Earn Trust, Have Backbone | 9 → 7 → 15 → 10 | 1 — the inherited model |
| **Anywhere** | GenAI (they told you it's coming) | 13 — how faithful is the model? | — |

**Rule:** if an interviewer's question fits a story you've already used *in that same room*, use the backup. Across rooms, reuse is fine — they compare notes on *situations*, not on questions.

---

## Questions you ask them

Every interviewer leaves 5–10 minutes. "No questions" or a generic question is a scored negative. Have **three per round**.

- "What does the path from working to production look like on your team — who owns something after it ships?"
- "What's a system on your team that's harder to operate than it was to build?"
- "How much of the work is new development versus keeping existing systems healthy? I'd rather know the real ratio."
- "What separates an engineer who's doing fine here from one who's doing well?"
- *(Bar raiser)* "You've seen a lot of candidates across teams. What do the ones who struggle in their first year have in common?"

**Avoid:** anything answerable from the careers page, compensation, "what's the culture like," and **"do you have any concerns about me"** — that last one invites them to say the doubt out loud and then defend it.

---

## Tuesday cheat sheet

### Before you open your mouth

1. **"I", not "we."** When shared, name the split: *"I designed the scoring function; the CEO supplied the domain thresholds."*
2. **2–4 minutes, then stop.** The initial answer buys the right to be probed. The probing is the round.
3. **Situation 2–3 sentences. Action is 60% of your airtime. Result has a number.**
4. **If you don't remember a number, say so.**
5. **Every story needs a "what I'd do differently."**

### Say it right

**NVD** · **CoALA** · **"roughly 200,000 CVEs"** · **one year** of post-airdrop observation
**$7.3M** · **87%** lower fraud exposure · **20–112%** higher retention · **four** airdrops · 600 pages → ~6,000 lines

### Never say

- "bullshit" / "worthless" about the previous intern's work
- "the review was wrong" → *"it was a fair challenge, and here's the evidence that answers it"*
- "I was adamant" / "they had no other choice"
- "I worked on it in my free time" as the *opening* of the disagreement story
- "the scope of ML is reducing" / "infrastructure is the gold mine" / "research is competitive"
- "to build my foundation" / "it's been my dream"
- "I had to satisfy the stakeholders" as a Customer Obsession answer
- "I think I supported the launch"
- "the NVIDIA database"

### Retrieval cues

| They say… | You reach for |
|---|---|
| dug into / found a problem others missed | 1 |
| simplified / unpopular technical call | 2 |
| bigger than your assignment / innovative | 3 · 14 |
| constraint / did more with less | 4 · 12 |
| learned fast / outside your expertise | 5 |
| explained to non-technical / built trust | 6 |
| proudest / how do you know it's right | 7 |
| disagreed with manager / overruled | 8 |
| customer / first version wasn't right | 9 |
| mentored / difficult feedback | 10 |
| **failed / were wrong / hardest feedback** | **11** |
| decision with incomplete information | 12 |
| **GenAI tools** *(they told you this is coming)* | **13** |
| criticism you disagreed with | 15 |

### Three lines worth memorizing verbatim

> "I was about to make the same mistake as the previous intern — treating it as a pure data problem."

> "Circular validation can't produce an out-of-sample result."

> "My research works for the handful of people who run it. I want to build things that work for millions."

### Day-of

- Eat before 11am. Four rounds, one uncertain lunch slot.
- Write down every question you were asked, that evening, while it's fresh.
- If you blank: *"Let me think about that for a second"* — then take it. Announced silence is fine; unannounced silence is scored as stuck.

---

## Still open

Priority order — all three sit under stories an interviewer will probe:

1. **The comparative study** — what did it compare against what, and what did leadership say when they saw it? The hinge of Story 8, currently a black box.
2. **One concrete thing you got wrong about crypto** that an expert corrected. Without it, Story 5 is a claim about learning rather than evidence of it.
3. **What you concretely did to support the launch.** Replaces "I think I supported it."

Lower priority:

4. The behavioral criterion for "this wallet dumped" (Story 7)
5. Whether the 5%-deviation model was verified *better*, not just within tolerance (Story 2)
6. Roughly what fraction the rule-based classifier covered (Story 4)
7. How you tested model sufficiency at 80B (Story 12)
8. How the junior reacted (Story 10)
9. Whether the paper changed after the review, or only the explanation (Story 15)
10. Did you raise the inherited model's defect above your manager? (Story 1)

**Remaining task: the cold mock bar-raiser hour.**
