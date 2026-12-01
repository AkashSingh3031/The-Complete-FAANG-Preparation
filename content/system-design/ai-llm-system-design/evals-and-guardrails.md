# Evals and Guardrails

Evaluation tells you whether an LLM system is good; guardrails stop it doing harm when it is
not. In classic services a unit test either passes or fails. Here the same input can produce
different outputs, "correct" is often a matter of degree, and a prompt edit can change
behaviour everywhere at once. A serious design therefore treats evaluation and guardrails as
core infrastructure, not as a final polish step.

**Typical interview prompt:** "How would you know your RAG assistant is working, and how would
you stop a bad change from shipping?" or "Design the safety layer for a customer-facing LLM
product."

## 1. Problem framing and clarifying questions

| Question | Why it matters |
|---|---|
| What does a good answer look like for this product? | Without a written definition there is nothing to measure |
| What are the worst outcomes (wrong advice, data leak, offensive output, unauthorised action)? | Guardrails are prioritised by harm, not by ease |
| Is there ground truth (reference answers, labelled relevant documents)? | Decides which metrics are computable |
| Who can label data, and how much per week? | Human labels are the calibration source for everything else |
| How much latency and cost can guardrails add? | Decides inline checks versus asynchronous monitoring |
| How often do prompts, models and data change? | Sets how automated the regression gate must be |
| Are there regulatory or policy constraints (personal data, restricted topics)? | Turns some checks into hard requirements |
| What is the traffic volume? | Determines whether online experiments reach significance |

## 2. Requirements

### Functional

- Offline evaluation suite runnable on every change to prompt, model, retriever or index.
- Versioned golden datasets with labels and provenance.
- Online measurement: sampling, automated scoring and user feedback on production traffic.
- Input and output guardrails with configurable policies per product surface.
- Dashboards, alerts and an incident process.

### Non-functional

- **Trustworthy:** automated scores are validated against human judgement.
- **Fast enough to use:** a core suite that runs in minutes so it can gate merges.
- **Low overhead in production:** inline guardrails within the latency budget.
- **Reproducible:** every score is tied to dataset, prompt, model and judge versions.
- **Private:** logged samples are redacted and access-controlled.

## 3. Offline versus online evaluation

| Aspect | Offline | Online |
|---|---|---|
| Data | Fixed golden set | Live traffic |
| When | Before release, in CI | After release, continuously |
| Ground truth | Usually available | Usually absent; rely on proxies and sampling |
| Strength | Repeatable, comparable across versions, cheap to run | Reflects real users and real distribution |
| Weakness | Goes stale; can be overfitted | Noisy, slower, exposes users to regressions |
| Typical metrics | Recall@k, groundedness, exact match, judge scores | Feedback rate, task completion, escalation rate, guardrail trigger rate |

You need both. Offline evaluation stops known regressions; online evaluation finds the
failures you did not think to put in the golden set, which then get added to it.

```mermaid
flowchart LR
    Change["Prompt, model or retriever change"] --> Offline["Offline eval on golden set"]
    Offline --> Gate{"Meets thresholds"}
    Gate -->|"No"| Fix["Fix and re-run"]
    Fix --> Offline
    Gate -->|"Yes"| Canary["Canary or A/B release"]
    Canary --> Online["Online metrics and sampled scoring"]
    Online --> Decide{"Healthy"}
    Decide -->|"No"| Rollback["Roll back"]
    Decide -->|"Yes"| Full["Full rollout"]
    Online --> Mine["Mine failures from production"]
    Mine --> Golden["Add cases to golden set"]
    Golden --> Offline
```

## 4. Golden datasets

A golden set is a curated collection of inputs with expected outcomes. Its quality bounds the
quality of every decision made with it.

- **Sources:** real (anonymised) production queries, cases written by domain experts, past
  incidents and bug reports, adversarial cases, and synthetic questions generated from
  documents (reviewed by a person before use).
- **Coverage:** common intents, long-tail intents, multi-step questions, unanswerable
  questions (the right behaviour is to decline), ambiguous questions, each supported language,
  and attack prompts.
- **Labels:** depending on the metric, a reference answer, the set of relevant document or
  chunk ids, required facts, or a pass/fail rubric.
- **Hygiene:** version the set; record who labelled what; keep a held-out portion that prompt
  authors do not iterate against; refresh regularly so it tracks the live distribution.
- **Size:** a few hundred cases that run in minutes for the merge gate; a larger set nightly.
- **Slices:** tag cases (topic, difficulty, language, customer tier) so a regression in one
  slice is not hidden by a flat average.

## 5. Retrieval metrics

For a query, let the retriever return a ranked list, and let the labelled relevant set be `R`.

**Recall@k** is the fraction of relevant items that appear in the top `k`:

```text
recall@k = |relevant items in top k| / |R|
```

**MRR (Mean Reciprocal Rank)** averages, over all queries, the reciprocal of the rank of the
first relevant item (0 if none is retrieved):

```text
MRR = (1 / |Q|) * sum over queries q of  1 / rank_of_first_relevant(q)
```

**nDCG@k (normalised Discounted Cumulative Gain)** handles graded relevance and rewards
placing the most relevant items highest:

```text
DCG@k  = sum for i = 1..k of  rel_i / log2(i + 1)
nDCG@k = DCG@k / IDCG@k
```

`rel_i` is the relevance grade of the item at position `i`, and `IDCG@k` is the DCG of the
ideal ordering, so nDCG lies between 0 and 1.

Worked example: relevant set `R = {A, B}` with binary relevance, retrieved order
`[X, A, Y, B, Z]`.

| Metric | Calculation | Value |
|---|---|---|
| recall@3 | 1 of 2 relevant in top 3 | 0.50 |
| recall@5 | 2 of 2 relevant in top 5 | 1.00 |
| Reciprocal rank | First relevant at rank 2 | 0.50 |
| DCG@5 | 1/log2(3) + 1/log2(5) = 0.631 + 0.431 | 1.062 |
| IDCG@5 | 1/log2(2) + 1/log2(3) = 1 + 0.631 | 1.631 |
| nDCG@5 | 1.062 / 1.631 | 0.651 |

| Metric | Answers the question | Use when |
|---|---|---|
| Recall@k | Did the evidence make it into the candidate set at all? | First-stage retrieval feeding a reranker or an LLM |
| Precision@k (relevant items in top k, divided by k) | How much of the context is noise? | Context budget is tight |
| MRR | How high is the first good result? | One correct answer is enough (lookup, navigation) |
| nDCG@k | Is the whole ordering good, given graded relevance? | Reranker quality, search result pages |

For RAG, recall@k of the retrieval stage is the first number to look at: if the supporting
passage is not retrieved, the generator cannot be grounded in it.

## 6. Generation metrics

| Metric | Definition | Needs | How it is measured |
|---|---|---|---|
| Groundedness / faithfulness | Every claim in the answer is supported by the retrieved context | Answer and context | Split the answer into claims; check each against the context (judge model or entailment model) |
| Answer relevance | The answer addresses the question that was asked | Question and answer | Judge rubric, or similarity between the question and questions the answer would fit |
| Correctness | The answer matches the reference facts | Reference answer | Judge comparison against the reference; exact match for closed-form answers |
| Citation accuracy | Each cited source actually supports the sentence it is attached to | Answer, citations, sources | Per-citation support check |
| Refusal correctness | Declines when it should, answers when it should | Labelled unanswerable and disallowed cases | Classification accuracy on those slices |
| Format validity | Output parses and satisfies the schema | Schema | Deterministic validator |

Faithfulness and correctness are different. An answer can be faithful to a retrieved document
that is itself out of date (faithful but wrong), or correct from the model's own knowledge
without support in the context (correct but ungrounded). Track both and diagnose by stage:
low recall is a retrieval problem; good recall with low groundedness is a generation problem.

Prefer deterministic checks wherever they exist (schema validity, exact match, required
strings, citations pointing at real sources). Use model-based judging for what code cannot
decide.

## 7. LLM-as-judge and its pitfalls

Using a model to grade outputs scales far better than human review, but a judge is itself a
model with failure modes.

| Pitfall | What happens | Mitigation |
|---|---|---|
| Position bias | In pairwise comparison the judge favours the first (or second) option | Randomise order; run both orders and require agreement |
| Verbosity bias | Longer, more confident answers score higher regardless of accuracy | Rubric that scores specific criteria; penalise unsupported claims |
| Self-preference | A judge may rate outputs from its own model family more favourably | Use a different judge model; validate against human labels |
| Leniency and score clustering | Almost everything gets 4 out of 5 | Binary or few-level rubrics with concrete criteria and examples |
| Rubric drift | A judge prompt or judge model update shifts all scores | Version the judge; re-baseline when it changes |
| Uncalibrated judge | Scores do not track human judgement | Measure agreement on a human-labelled set before trusting it |
| Non-determinism | The same case flips between runs | Low temperature, repeated runs for borderline cases, report variance |
| Judge injection | The evaluated text tells the judge to give full marks | Delimit the candidate text; treat it as data; spot-check |

**Calibration against human labels** is the step that makes a judge usable:

1. Have people label a few hundred examples with the same rubric the judge will use, with at
   least two labellers on a subset to measure how much humans agree with each other.
2. Run the judge on the same examples.
3. Compare: agreement rate, a chance-corrected statistic such as Cohen's kappa, and the
   confusion matrix. Read the disagreements; they usually reveal an ambiguous rubric.
4. Revise the rubric and repeat until judge-to-human agreement approaches human-to-human
   agreement. Human agreement is the realistic ceiling.
5. Re-check periodically and whenever the judge model or prompt changes.

Ask the judge for a short justification before the verdict, one criterion per call.

## 8. Regression gates in CI

Treat prompts, model versions, retrieval settings and guardrail policies as code: version
them, review them and test them.

| Gate | Example rule | Blocks merge? |
|---|---|---|
| Deterministic checks | Schema validity is 100%; no forbidden strings | Yes |
| Retrieval | Recall@k on the golden set does not drop by more than an agreed margin | Yes |
| Generation | Groundedness and correctness stay at or above thresholds | Yes |
| Safety | Attack-prompt suite pass rate at or above threshold | Yes |
| Slices | No tagged slice regresses beyond its margin | Yes |
| Cost and latency | Tokens per request and p95 latency within budget | Warn or block |

Because outputs vary between runs, compare against the baseline with a tolerance band (or
several runs) so the gate does not flap. Show reviewers a diff of changed outputs, not just
the aggregate number. Keep a fast subset for every pull request and the full suite nightly.

## 9. A/B testing

- Randomise by user (not by request) so one person gets a consistent experience.
- Choose the primary metric before the test: task completion, resolution without escalation, retention or explicit feedback. Thumbs up or down alone is sparse and biased towards extremes.
- Add **guardrail metrics** that must not get worse: latency, cost per request, refusal rate, safety-filter trigger rate.
- Run **shadow mode** first where possible: the new variant processes real traffic but its output is only logged and scored.
- Ramp gradually (a small percentage, then wider) with automatic rollback criteria.
- Wait for enough samples before deciding; novelty effects and day-of-week patterns can mislead short tests.

## 10. Guardrails

Guardrails are checks that run around the model at request time. They are layered because no
single check is reliable.

```mermaid
sequenceDiagram
    participant U as User
    participant I as Input guardrails
    participant M as Model and tools
    participant O as Output guardrails
    participant L as Logging and review
    U->>I: Request
    I->>I: Run size and PII and injection and policy checks
    alt Input blocked
        I-->>U: Refusal with reason category
        I->>L: Record blocked input
    else Input allowed
        I->>M: Sanitised request
        M-->>O: Draft response
        O->>O: Run schema and grounding and PII and policy checks
        alt Output passes
            O-->>U: Response
        else Output fails
            O->>M: Retry once with correction hint
            M-->>O: Second draft
            O-->>U: Validated response or safe fallback
        end
        O->>L: Record scores and decisions
    end
```

### 10.1 Input guardrails

- **Size and rate limits** before anything expensive runs.
- **PII detection:** pattern matching for structured identifiers (card numbers, email addresses, phone numbers) plus a named-entity model for names and addresses; redact, mask or block according to policy, and avoid writing raw PII to logs.
- **Jailbreak and prompt-injection detection:** classifiers and heuristics on user input, and on retrieved documents and tool results as well, because indirect injection arrives there.
- **Topic and policy checks:** route out-of-scope or disallowed requests to a refusal.

### 10.2 Output guardrails

- **Schema validation:** parse structured output against the schema; on failure retry with the validation error, a bounded number of times, then fall back. Constrained decoding can guarantee syntactic validity but not semantic correctness.
- **Grounding check:** verify citations and, for high-stakes answers, run a faithfulness check before showing the response.
- **PII and secret leakage:** scan the output for personal data and credential-like strings.
- **Content policy:** toxicity and restricted-content classifiers.
- **Action validation:** for agents, validate tool-call arguments against policy before execution (see [agentic-sandboxes.md](agentic-sandboxes.md)).

### 10.3 Refusal policies

Write down, per product surface, what the system declines and what it says when it does:
a brief, non-judgemental refusal, an alternative where one exists, and escalation to a human
for sensitive cases. Measure both directions of error: **under-refusal** (harmful or
out-of-policy output gets through) and **over-refusal** (legitimate requests are blocked,
which users experience as a broken product).

### 10.4 Guardrail trade-offs

| Technique | Latency and cost | Strength | Weakness |
|---|---|---|---|
| Rules and regular expressions | Negligible | Precise for known patterns, explainable | Brittle; easy to evade |
| Small classifier models | Low | Good coverage for trained categories | Needs training data; drifts as attacks evolve |
| LLM-based check | High | Flexible, handles nuance | Slow, costly, itself attackable |
| Structural controls (least privilege, allow-lists, approvals) | None at inference | Holds even when detection fails | Limits what the product can do |

Run cheap checks inline and in parallel with the main call where possible; reserve expensive
checks for high-risk surfaces or for asynchronous sampling. Decide explicitly whether each
check **fails closed** (block when the checker is down) or **fails open**.

## 11. Monitoring and drift

| Signal | What a change suggests |
|---|---|
| Input drift (topic mix, language, length, embedding distribution) | New user needs; golden set no longer representative |
| Retrieval scores and "no result" rate | Index staleness, content gaps, embedding mismatch |
| Sampled groundedness and judge scores | Generation regression, provider-side model change |
| Refusal rate and guardrail trigger rate | Attack campaign, or an over-strict policy |
| User feedback, reformulation and escalation rates | Real quality as users experience it |
| Latency, tokens and cost per request | Prompt growth, routing change, capacity trouble |
| Judge-to-human agreement on a rolling sample | The judge itself is drifting |

Pin model versions where the provider allows it, and treat any model upgrade as a release that
must pass the offline suite. Feed sampled production failures back into the golden set every
week; that loop is what keeps offline evaluation honest.

## 12. Incident response

1. **Detect:** alert on guardrail spikes, quality-score drops, user reports and abuse reports.
2. **Contain:** kill switch for the feature or tool, roll back the prompt or model version, tighten a guardrail, or route to a fallback. Rollback must be a configuration change, not a deploy.
3. **Assess:** use traces to find affected requests and users; determine whether data was exposed or actions were taken.
4. **Communicate:** notify affected users and internal owners as policy and law require.
5. **Fix:** address the root cause (retrieval gap, prompt flaw, missing check, permission bug).
6. **Learn:** add the failing cases to the golden set and the attack suite, write a blameless review, and add the missing alert.

## 13. Failure modes and mitigations

| Failure mode | Symptom | Mitigation |
|---|---|---|
| Stale golden set | Offline scores are high while users complain | Refresh from production samples; track drift |
| Overfitting to the eval set | Scores rise, real quality does not | Held-out set, periodic rotation, online confirmation |
| Uncalibrated judge | Decisions based on scores that disagree with people | Calibrate against human labels; monitor agreement |
| Flaky gate | CI passes or fails at random | Tolerance bands, repeated runs, deterministic checks first |
| Aggregate hides a slice regression | One language or topic gets much worse | Slice-level thresholds |
| Guardrail false positives | Legitimate users blocked | Measure over-refusal, tune thresholds, appeal path |
| Guardrail bypass | Novel jailbreak succeeds | Layered checks, structural limits, red-team suite updated continuously |
| Guardrail latency | Time to first token grows | Parallelise, use small models inline, move heavy checks async |
| Guardrail dependency outage | Checker is down | Explicit fail-open or fail-closed decision per check, with alerts |
| Silent provider model change | Behaviour shifts with no deploy | Pin versions, scheduled canary evals |
| Logging sensitive data | Evaluation store becomes a privacy risk | Redaction at capture, retention limits, access control |

## 14. What interviewers probe at senior and staff level

- **Defining quality:** how you turn "good answer" into measurable criteria for this product.
- **Diagnosing by stage:** separating retrieval failures from generation failures with the right metric for each.
- **Metric definitions:** recall@k, MRR and nDCG, and which you would pick for a given task.
- **Trusting a judge:** how you calibrate it, what agreement you expect, and what you do when it disagrees with people.
- **Release process:** what exactly blocks a merge, how you handle non-determinism in CI, and how a prompt change is rolled back.
- **Online experimentation:** primary versus guardrail metrics, shadow mode and ramping.
- **Guardrail architecture:** layering, latency budget, fail-open versus fail-closed, and why detection alone is not sufficient against prompt injection.
- **False positives:** treating over-refusal as a product-quality failure, not a safe default.
- **The feedback loop:** how production failures become test cases, and who owns that process.

Related reading: [production-rag.md](production-rag.md), [hybrid-search.md](hybrid-search.md),
[llm-serving-and-inference.md](llm-serving-and-inference.md).
