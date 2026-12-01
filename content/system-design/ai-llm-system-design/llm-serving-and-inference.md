# LLM Serving and Inference

Serving a large language model is a scheduling problem on scarce, expensive accelerators. The
unit of work is the token, requests have wildly different sizes, output is streamed, and one
GPU serves many requests at once. This document covers the request path, the mechanisms that
make inference fast, and how to reason about capacity and cost.

**Typical interview prompt:** "Design an inference platform that serves an LLM to many product
teams" or "Design the backend for a chat assistant handling millions of requests per day."

## 1. Problem framing and clarifying questions

| Question | Why it matters |
|---|---|
| Self-hosted open-weight models, a provider API, or both? | Self-hosting means GPU scheduling; an API means rate limits and vendor fallbacks |
| Interactive (chat) or offline (batch summarisation) traffic? | Interactive optimises latency; batch optimises throughput and cost |
| Typical and maximum input and output token counts? | Tokens, not requests, determine load and memory |
| Latency targets: time to first token, total time? | Sets batching limits and model size |
| How many tenants, and do they need isolation or guaranteed capacity? | Drives quotas, priority classes and fairness |
| How spiky is traffic? | GPU cold starts are slow, so headroom strategy matters |
| Is quality allowed to vary by request (cheaper model for easy tasks)? | Enables routing and cascades |
| Any data-residency or retention constraints? | Constrains regions, logging and caching |

## 2. Requirements

### Functional

- Chat/completion API with streaming responses and cancellation.
- Multiple models and versions behind one interface, with routing rules.
- Per-tenant authentication, quotas and usage metering in tokens.
- Structured output and tool-call support passed through to the model.

### Non-functional

| Property | Target (illustrative; agree real values with the interviewer) |
|---|---|
| Time to first token (TTFT) | Low hundreds of milliseconds to about a second at p95 for chat |
| Output speed | Fast enough to read comfortably while streaming |
| Availability | Fallback path when a model pool or provider is down |
| Fairness | One tenant's burst must not starve the others |
| Cost efficiency | High GPU utilisation without breaking latency targets |
| Observability | Tokens, latency per phase, queue depth and errors per tenant and model |

## 3. Request path

```mermaid
flowchart LR
    Client["Client"] --> Gateway["API gateway"]
    Gateway --> Auth["Auth and token rate limiter"]
    Auth --> InputGuard["Input guardrails"]
    InputGuard --> Cache{"Cache hit"}
    Cache -->|"Yes"| Respond["Stream cached response"]
    Cache -->|"No"| Router["Model router"]
    Router --> Queue["Per-model request queue"]
    Queue --> Scheduler["Batch scheduler"]
    Scheduler --> Workers["GPU inference workers"]
    Workers --> OutputGuard["Output guardrails"]
    OutputGuard --> Respond
    Workers --> Meter["Usage metering and traces"]
```

## 4. How inference works

### 4.1 Tokenisation

Text is split into sub-word tokens by a model-specific tokeniser. Limits, pricing and latency
are all measured in tokens. A rough rule for English prose is that a token is a bit shorter
than a word, but the ratio varies by language and content (code and non-Latin scripts usually
use more tokens per character), so count with the real tokeniser rather than estimating from
characters. Tokenisation runs on CPU and is cheap relative to the model.

### 4.2 Autoregressive decoding

A decoder-only model generates one token at a time: each new token is sampled from a
distribution conditioned on all previous tokens, appended, and the process repeats until a
stop token or the output limit. Two phases follow from this:

- **Prefill (prompt processing):** all input tokens are processed in one parallel pass. Cost
  grows with input length; this phase dominates time to first token.
- **Decode (generation):** one forward pass per output token, sequential by nature. This phase
  determines tokens per second.

Sampling settings (temperature, top-p) change which token is picked, not how much compute a
step costs. Output is non-deterministic unless sampling is made greedy, and even then small
numerical differences across hardware and batch composition can change results.

### 4.3 KV cache

Without caching, generating token `n` would recompute attention over all `n - 1` earlier
tokens at every layer. The **KV cache** stores each layer's attention keys and values for the
tokens already processed, so a decode step only computes the new token and attends to cached
entries. Per-step compute drops sharply, in exchange for memory:

```text
KV cache bytes per sequence ~= 2 * layers * hidden_size * sequence_length * bytes_per_value
```

Illustrative example with ASSUMED model dimensions (32 layers, hidden size 4096, 16-bit
values, full multi-head attention): 2 x 32 x 4096 x 2 bytes is about 0.5 MB per token, so a
4,000-token sequence holds about 2 GB of KV cache. Architectures that share keys and values
across heads need less. The point for design: **GPU memory, not compute, often caps how many
sequences can be batched**, and long contexts shrink the batch size.

### 4.4 Batching

GPUs are most efficient when one forward pass serves many sequences.

| Strategy | How it works | Pros | Cons |
|---|---|---|---|
| No batching | One request per forward pass | Lowest latency at low load | Very poor GPU utilisation |
| Static batching | Wait until N requests arrive | Simple, high throughput | Long waits at low load; batch blocked until the longest sequence finishes |
| Dynamic batching | Batch whatever arrives within a short window or up to a size limit | Bounded queueing delay | Still request-level: short requests wait for long ones in the batch |
| Continuous (iteration-level) batching | Re-form the batch at every decode step; finished sequences leave and waiting ones join | High utilisation and low queueing; the standard for LLM serving | More complex scheduler; prefill of a new long prompt can stall other streams unless chunked |

Continuous batching exists because LLM requests finish at different times. With request-level
batching, a 20-token answer sits idle while its batch-mate generates 2,000 tokens.

## 5. Latency metrics

| Metric | Definition | Dominated by | Matters most for |
|---|---|---|---|
| Time to first token (TTFT) | Request arrival to first streamed token | Queueing, input length (prefill), cache misses | Interactive chat, voice |
| Tokens per second (per stream) | Output tokens divided by generation time for one request | Model size, hardware, batch size | Perceived speed of long answers |
| Inter-token latency | Gap between consecutive tokens | Batch size, prefill interference | Smooth streaming |
| End-to-end latency | TTFT plus output tokens divided by tokens per second | Output length | Non-streamed and tool-calling flows |
| Throughput | Total tokens per second across all streams on a replica | Batching efficiency | Cost per token, batch workloads |

The central tension: **larger batches raise throughput and lower cost per token, but slow each
individual stream**. Interactive pools run smaller batches with headroom; offline pools run as
full as memory allows.

## 6. Streaming

Tokens are pushed to the client as they are generated, typically over server-sent events or
another long-lived HTTP stream. Design consequences:

- Connections stay open for seconds to minutes: load balancers, proxies and timeouts must allow
  it, and idle-connection limits must not cut active streams.
- **Cancellation must propagate.** If the client disconnects, stop generation and free the
  batch slot, or you pay for tokens nobody reads.
- Output guardrails must work on a stream: either buffer a short window before releasing
  tokens, or accept that a violation is detected mid-stream and the response is cut off.
- Errors can arrive after a successful status code, so the stream protocol needs an explicit
  error and completion event.
- Meter usage from the server side at completion or cancellation, not from the client.

```mermaid
sequenceDiagram
    participant C as Client
    participant G as Gateway
    participant S as Scheduler
    participant W as GPU worker
    C->>G: Chat request with stream enabled
    G->>G: Authenticate and reserve token budget
    G->>S: Enqueue with priority and deadline
    S->>W: Admit into running batch
    W->>W: Prefill prompt and build KV cache
    W-->>G: First token
    G-->>C: First token event
    loop Each decode step
        W-->>G: Next token
        G-->>C: Token event
    end
    W-->>G: Finish reason and usage
    G->>G: Reconcile token budget and record usage
    G-->>C: Completion event
```

## 7. Making it cheaper and faster

### 7.1 Quantisation

Storing weights at lower numerical precision reduces memory and often increases speed.

| Precision | Memory versus 16-bit | Quality impact | Notes |
|---|---|---|---|
| 16-bit float | Baseline | Reference | Common default for GPU serving |
| 8-bit integer | About half | Usually small | Good general trade-off |
| 4-bit | About a quarter | Noticeable on harder tasks; depends on method | Fits larger models on smaller GPUs |
| Below 4-bit | Smaller still | Often significant | Niche; validate carefully |

Always re-run the evaluation suite on the quantised model; average-case quality can hold while
specific capabilities (long reasoning chains, strict formats) degrade.

### 7.2 Model routing and cascades

Not every request needs the largest model.

- **Routing:** a classifier or rule picks a model per request (by task type, tenant tier,
  input length or predicted difficulty).
- **Cascade:** try a small model first; escalate to a larger one if a confidence signal or a
  validator says the answer is not good enough.

| Approach | Saves | Risk |
|---|---|---|
| Static routing by endpoint or tenant | Predictable cost | Over-serves easy requests |
| Learned router | Cost on easy requests | Misroutes hard requests to a weak model; needs evaluation data |
| Cascade with validation | Cost while protecting quality | Escalated requests pay twice and are slower |

### 7.3 Caching

| Cache | What is reused | Hit condition | Caveat |
|---|---|---|---|
| Exact response cache | Whole answer | Identical model, parameters and prompt | Only useful for repeated prompts; respect per-user data boundaries |
| Semantic cache | Whole answer | Embedding similarity above a threshold | False hits return wrong answers; use high thresholds, scope by tenant |
| Prompt-prefix (KV) cache | Prefill computation for a shared prefix | Byte-identical prefix such as a long system prompt | Order the prompt so stable content comes first; entries expire |

Prefix caching is the one most often overlooked: a long, fixed system prompt or document reused
across requests can skip most of the prefill work, cutting both TTFT and input cost.

## 8. Capacity: autoscaling, multi-tenancy, resilience

### 8.1 Autoscaling on GPU

- **Scale on the right signal.** CPU utilisation is meaningless here. Use queue depth, queue
  wait time, running-batch occupancy, or tokens per second against measured capacity.
- **Cold starts are slow.** Provisioning a node, pulling a large image and loading tens of
  gigabytes of weights takes minutes. Mitigate with warm spare replicas, pre-pulled images,
  weights on fast local storage, and predictive scaling for daily patterns.
- **Scale-down carefully.** Drain in-flight streams before terminating a replica.
- **Separate pools** for interactive and batch traffic, so batch work can use cheaper
  interruptible capacity and absorb preemption.

### 8.2 Multi-tenancy and rate limiting by tokens

A request-count limit is unfair when one request can be 100 tokens and another 100,000.

- Limit **tokens per minute** (input plus maximum requested output) as well as requests per
  minute, and cap **concurrent streams**.
- Reserve the estimated tokens at admission; reconcile with actual usage at completion.
- Use priority classes (interactive above batch) and weighted fair queuing between tenants.
- Offer reserved capacity for tenants that need guarantees; everyone else shares a pool.
- Reject early with a clear retry-after signal instead of letting queues grow without bound.

### 8.3 Fallbacks and timeouts

- Set separate timeouts for queue wait, time to first token and total generation.
- Retry only failures that occurred **before** any token was streamed; retrying mid-stream
  duplicates output.
- Fallback chain: another replica, then another region, then a different model or provider.
  Record which model actually served the request, because behaviour differs.
- Circuit-break an unhealthy pool, and shed low-priority load first under overload.
- Make non-streaming calls idempotent with a request id so client retries are not billed twice.

## 9. Cost model with a worked example

All figures in this section are **ASSUMED for illustration only**. They are not real prices or
benchmarks; substitute current values for your hardware, model and provider.

### 9.1 Self-hosted: cost per million output tokens

Assumptions (ASSUMED):

- One GPU instance costs 2.00 currency units per hour.
- With continuous batching it sustains 2,500 output tokens per second in aggregate.
- Average utilisation over the day is 50% (headroom for peaks and idle nights).

```text
Tokens per hour at full load   = 2,500 * 3,600        = 9,000,000
Effective tokens per hour      = 9,000,000 * 0.50     = 4,500,000
Cost per 1M output tokens      = 2.00 / 4.5           = about 0.44
```

Doubling utilisation to 100% would halve the cost to about 0.22, which is why batching
efficiency and autoscaling quality dominate self-hosted economics. Engineering, storage,
networking and idle spare capacity are extra and are not included above.

### 9.2 API-priced: cost per request and per day

Assumptions (ASSUMED):

- Price is 3.00 per million input tokens and 15.00 per million output tokens.
- An average request has 2,000 input tokens and 400 output tokens.
- Traffic is 1,000,000 requests per day.

```text
Input cost per request   = 2,000 / 1,000,000 * 3.00   = 0.006
Output cost per request  =   400 / 1,000,000 * 15.00  = 0.006
Cost per request                                        = 0.012
Cost per day             = 0.012 * 1,000,000           = 12,000
```

Levers, applied to the same ASSUMED numbers:

| Lever | Effect on the example |
|---|---|
| Exact or semantic cache with a 30% hit rate | 12,000 x 0.70 = 8,400 per day |
| Trim the prompt from 2,000 to 1,200 input tokens | Input cost falls to 0.0036; request cost 0.0096 |
| Route 60% of requests to a model costing one fifth as much | 0.4 x 0.012 + 0.6 x 0.0024 = 0.00624 per request |
| Cap output at 300 tokens where the product allows | Output cost falls to 0.0045 per request |

Observations that hold regardless of the exact prices: output tokens usually cost more than
input tokens, long prompts repeated on every call are the easiest saving (trim or prefix-cache
them), and cost must be attributed per tenant and per feature to be controllable.

## 10. Failure modes and mitigations

| Failure mode | Symptom | Mitigation |
|---|---|---|
| GPU out of memory | Worker crashes under long contexts or large batches | Admission control on total tokens in batch, per-request context cap, KV memory accounting |
| Queue build-up | TTFT climbs, timeouts cascade | Token-based rate limits, load shedding, autoscale on queue wait, deadline-aware scheduling |
| Noisy neighbour | One tenant's burst slows everyone | Per-tenant quotas, fair queuing, reserved pools |
| Cold-start lag | Scale-up arrives minutes after the spike | Warm spares, predictive scaling, fast weight loading |
| Runaway generation | Very long or repetitive output | Max output tokens, stop sequences, repetition detection |
| Client disconnect ignored | GPU spends time on abandoned streams | Propagate cancellation to the scheduler |
| Retry storm | Load multiplies during an incident | Retry budgets, backoff with jitter, circuit breakers |
| Provider or region outage | Elevated errors | Multi-region, multi-provider fallback, degraded smaller model |
| Silent quality regression | New model version or quantisation changes answers | Pin versions, canary with evaluation gates, shadow traffic |
| Cache serving wrong or private content | Incorrect or leaked answer | Scope keys by tenant and user, conservative semantic thresholds, TTLs |
| Malformed structured output | Downstream parser fails | Constrained decoding or schema validation with bounded retries |

## 11. What interviewers probe at senior and staff level

- **TTFT versus throughput:** explain the batching trade-off and how you would run separate
  interactive and batch pools.
- **Why continuous batching** beats request-level batching for variable-length generation.
- **Memory reasoning:** weights plus KV cache, and how context length limits concurrency.
- **Fairness:** why limits must be token-based and how admission control estimates cost before
  the output length is known.
- **Autoscaling signals and cold starts:** what you scale on and how you survive a sudden spike.
- **Cost attribution and reduction:** a per-request cost formula and the order in which you
  would pull levers (prompt trimming, caching, routing, quantisation).
- **Resilience:** what is safe to retry, how fallbacks interact with streaming, and how you
  keep behaviour consistent when a fallback model answers.
- **Rollouts:** canarying a new model version with evaluation gates, since a model change is a
  behaviour change even when the API is identical.
- **Build versus buy:** when self-hosting is justified (volume, control, data constraints) and
  when a provider API is the better engineering decision.

## 12. Summary

- Prefill sets time to first token; decode sets tokens per second; batching trades the two
  against throughput.
- The KV cache makes decoding fast and makes memory the binding constraint.
- Meter, limit and bill in tokens.
- Scale on queue and token signals, keep warm capacity, and drain streams on scale-down.
- Know your cost per request as a formula and which lever moves which term.

Related reading: [production-rag.md](production-rag.md) for what fills the prompt,
[evals-and-guardrails.md](evals-and-guardrails.md) for the gates around a model rollout.
