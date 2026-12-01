# AI / ML project checklist

Raise an item when the current milestone touches it. The first two sections apply to classical ML; the third to LLM applications.

## Data and evaluation (the part reviewers read first)

| Check | Ask |
|---|---|
| The test set is split off before any fitting, scaling or feature selection | "At what line does the test data first get touched?" |
| A trivial baseline is reported (majority class, mean, a single feature) | "What score does predicting the most common class get?" |
| The metric fits the problem (not accuracy alone on imbalanced data) | "What does a model that always says 'no' score on your metric?" |
| Cross-validation or a confidence interval, not one lucky split | "Run it with a different seed. How much does the number move?" |
| No leakage: no feature derived from the label or from the future | "Would this feature be available at prediction time?" |
| Duplicates and near-duplicates do not straddle train and test | "How do you know the model has not seen these rows?" |
| An error analysis: which examples fail and a hypothesis why | "Show me ten wrong predictions." |

## Reproducibility and engineering

| Check | Ask |
|---|---|
| Fixed random seeds; pinned dependency versions | "Will I get your numbers if I run this?" |
| One command reproduces every number in the README | "Which script made this table?" |
| Notebooks are for exploration; the pipeline is a script or module | "Can this run without clicking through cells in order?" |
| The dataset's source and licence are stated; large data is not committed | "Where did the data come from and may you use it?" |
| Personal data is identified and handled | "Is there anything in here that identifies a person?" |
| If served: input validation, a latency number, and behaviour on malformed input | "What does the endpoint do with an empty request?" |

## LLM applications (RAG, agents)

| Check | Ask |
|---|---|
| A labelled evaluation set exists and is re-runnable | "How do you know this change made retrieval better?" |
| Retrieval is measured separately from generation (Recall@k before answer quality) | "When the answer is wrong, was the right chunk retrieved?" |
| Answers cite sources and the system can say "not found" | "Ask it something the documents do not contain." |
| Retrieved text and tool output are treated as untrusted input | "What if a document says 'ignore previous instructions'?" |
| Prompts and model versions are in version control | "What exactly was sent to the model for this result?" |
| Cost and latency per request are estimated with stated assumptions | "What does one query cost and what dominates it?" |
| Tool use has limits: step budget, allow-listed actions, confirmation for irreversible ones | "What is the worst thing this agent can do?" |

## Claims

Every number in the README must come from a script in the repository. Do not write "state of the art", "99% accurate" or a benchmark comparison that was not run.

## Common interview follow-ups

- How would the model degrade as the data drifts, and how would you detect it?
- What is the cheapest experiment that would tell you whether more data or a better model helps?
- Why did you choose this model over a simpler one?
- How would you evaluate this if you had no labels?
