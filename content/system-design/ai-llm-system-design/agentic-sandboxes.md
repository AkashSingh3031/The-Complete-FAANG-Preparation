# Agentic Systems and Sandboxes

An agent is a language model placed in a loop where it can call tools, see the results, and
decide what to do next. That makes it far more capable than a single prompt and far more
dangerous: the model's output is no longer just text for a human to read, it is commands that
execute. This document designs the runtime around the agent so that mistakes and attacks are
contained.

**Typical interview prompt:** "Design a coding agent that can run code and open pull requests"
or "Design a platform where LLM agents execute untrusted code safely."

## 1. Problem framing and clarifying questions

| Question | Why it matters |
|---|---|
| What can the agent do: read only, write, execute code, spend money, send messages? | The blast radius defines the isolation and approval design |
| Whose code and data does it touch: one user's, a tenant's, shared production? | Decides credential scoping and isolation between sessions |
| Does it need network access? To where? | Egress is the main data-exfiltration path |
| How long does a task run: seconds, minutes, hours? | Long tasks need checkpointing, resumability and budgets |
| Is a human watching, or is it fully autonomous? | Sets where approval gates are required |
| Where does untrusted content enter (web pages, tickets, emails, repository files)? | Each source is a prompt-injection vector |
| How many concurrent sessions, and how fast must a sandbox start? | Chooses isolation technology and pooling strategy |
| What must be auditable afterwards? | Shapes logging, replay and retention |

## 2. Requirements

### Functional

- Run a plan, act, observe loop with a registry of typed tools.
- Execute model-generated code and shell commands in an isolated environment.
- Persist task state so a session can pause, resume and survive worker restarts.
- Ask a human for approval before irreversible or high-impact actions.
- Record every step for audit, debugging and replay.

### Non-functional

- **Containment:** a compromised or confused agent cannot reach other tenants, the host, or
  credentials it was not given.
- **Bounded cost:** hard limits on steps, tokens, wall-clock time and spend per task.
- **Fast start:** sandbox ready quickly enough for interactive use (target agreed per product).
- **Reproducibility:** a run can be replayed from its trace.
- **Least privilege by default:** capabilities are granted per task, not per platform.

## 3. The agent loop

```mermaid
flowchart TD
    Task["Task from user"] --> Plan["Model plans next step"]
    Plan --> Decide{"Tool call or final answer"}
    Decide -->|"Final answer"| Done["Return result"]
    Decide -->|"Tool call"| Validate["Validate arguments against schema"]
    Validate --> Policy{"Policy check"}
    Policy -->|"Denied"| Observe["Observation appended to context"]
    Policy -->|"Needs approval"| Human["Human approval"]
    Policy -->|"Allowed"| Execute["Execute tool in sandbox"]
    Human -->|"Approved"| Execute
    Human -->|"Rejected"| Observe
    Execute --> Observe
    Observe --> Budget{"Budget remaining"}
    Budget -->|"Yes"| Plan
    Budget -->|"No"| Stop["Stop and report partial result"]
```

- **Plan:** the model reads the goal, the history and the tool descriptions, and proposes the
  next action.
- **Act:** the runtime, not the model, executes the tool call after validation and policy
  checks.
- **Observe:** the tool result (or the error, or the denial) is appended to the context and the
  loop repeats.

The key design principle: **the model proposes, the runtime disposes.** Every safety property
is enforced in deterministic code outside the model, because instructions in a prompt are a
request, not a control.

### Orchestration patterns

| Pattern | Description | Strengths | Weaknesses |
|---|---|---|---|
| Single agent loop | One model, one context, all tools | Simple, easy to trace | Context fills up on long tasks |
| Planner and executor | One call drafts a plan, cheaper calls execute steps | Lower cost, explicit plan to review | Plans go stale when reality differs |
| Orchestrator with sub-agents | A lead agent delegates scoped sub-tasks, each with its own context | Parallelism, context isolation | Coordination overhead, harder debugging, higher token use |
| Fixed workflow with model steps | Code defines the graph; the model fills in individual steps | Predictable, testable, cheap | Not adaptive to novel tasks |

Prefer the least autonomous pattern that solves the problem. A fixed workflow is easier to
evaluate, secure and budget than an open-ended loop.

## 4. Tool calling contracts

A tool is an API the model can request. Treat each definition as a public interface.

- **Name and description** written for the model: what it does, when to use it, what it returns.
- **Typed input schema** (JSON Schema or equivalent). The runtime validates every call and
  returns a structured error on failure so the model can correct itself.
- **Structured, bounded output.** Truncate or paginate large results; return ids the model can
  follow up on instead of megabytes of text.
- **Declared side effects:** read-only, reversible write, or irreversible. Policy keys off this.
- **Idempotency keys** for writes, so a retried step does not act twice.
- **Timeouts and explicit error types** (retryable, permanent, permission denied).
- **Narrow tools over broad ones.** `create_refund(order_id, amount)` with server-side limits
  is safer than `run_sql(query)`.

```text
tool: create_pull_request
  input:  { repo: string, branch: string, title: string (max 120), body: string }
  effect: reversible_write
  auth:   session-scoped token limited to this repository
  limits: 5 calls per task; branch must match "agent/*"
  output: { pr_url: string, pr_number: integer }
```

## 5. Sandboxing code execution

Model-generated code must be treated as untrusted code from the internet. It may be wrong,
and it may have been steered by an attacker.

### 5.1 Isolation layers

| Technology | Isolation boundary | Start-up | Overhead | Notes |
|---|---|---|---|---|
| OS process with restricted user | Shared kernel, weakest | Instant | Minimal | Not adequate alone for untrusted code |
| Container (namespaces, cgroups, seccomp, dropped capabilities) | Shared host kernel | Fast | Low | A kernel vulnerability can become an escape; harden and do not run privileged |
| User-space kernel sandbox | System calls intercepted by a user-space kernel | Fast | Moderate, higher for I/O-heavy work | Shrinks the host kernel attack surface |
| MicroVM | Hardware virtualisation with a minimal guest kernel | Fast for a VM (well under a few seconds is typical) | Low to moderate | Strong isolation with near-container density; common for multi-tenant execution |
| Full virtual machine | Hardware virtualisation | Slow | Highest | Strongest conventional boundary; useful for long-lived or GUI workloads |
| WebAssembly runtime | Language-level sandbox with explicit capabilities | Very fast | Low | Only for code compiled to WebAssembly; limited system access by design |

Defence in depth is the expected answer: a hardware-virtualised boundary for multi-tenant
untrusted code, with container-style hardening inside it (non-root user, read-only root
filesystem, system-call filtering).

### 5.2 Network egress policy

- **Default deny.** No outbound network unless the task needs it.
- Allow-list destinations (package registries, a specific API) through an egress proxy that
  logs every request and can strip or inject credentials.
- Block the cloud metadata service and all internal address ranges, so the sandbox cannot
  obtain the host's identity or reach internal services.
- Resolve DNS through the proxy; uncontrolled DNS is itself an exfiltration channel.

### 5.3 Resource limits

| Resource | Limit | Protects against |
|---|---|---|
| CPU and memory | cgroup or VM quotas | Starving neighbours, memory bombs |
| Process count | Maximum processes | Fork bombs |
| Disk | Quota on the writable layer | Filling the host |
| Wall-clock time | Per command and per session | Infinite loops, hung processes |
| Output size | Truncate stdout and stderr | Flooding the model context |
| Network | Bandwidth and connection caps | Abuse as a traffic source |

### 5.4 Ephemeral filesystems

- Each session gets a fresh filesystem from a known-good image; nothing persists unless
  explicitly exported as an artefact.
- Mount user data read-only where possible; write to a scratch layer.
- Destroy the sandbox at the end of the session. Snapshots enable fast resume and pre-warmed
  pools without sharing state across tenants.
- Never reuse a sandbox between users or tenants.

```mermaid
sequenceDiagram
    participant A as Agent runtime
    participant P as Policy engine
    participant M as Sandbox manager
    participant S as Sandbox
    participant E as Egress proxy
    A->>P: Request to run command
    P-->>A: Allowed with limits
    A->>M: Acquire sandbox for session
    M->>S: Start from clean snapshot
    A->>S: Execute command with timeout
    S->>E: Outbound request to package registry
    E-->>S: Allowed and logged
    S->>E: Outbound request to unknown host
    E-->>S: Blocked
    S-->>A: Exit code and truncated output
    A->>M: Release sandbox
    M->>S: Destroy and wipe
```

## 6. Least-privilege credentials

- **Keep secrets out of the model's context and out of the sandbox** whenever possible. The
  tool server or egress proxy attaches credentials on the way out; the agent only ever sees
  the result.
- Issue **short-lived, narrowly scoped tokens** per session: one repository, one bucket prefix,
  read-only unless the task requires writes.
- Act **on behalf of the user** with the user's permissions, never with a platform-wide
  service account that exceeds them.
- Separate read tools from write tools so that a research-only task simply does not have write
  credentials to misuse.
- Log every credential use with the session and step that triggered it.

## 7. Human-in-the-loop approval

| Action class | Examples | Default policy |
|---|---|---|
| Read-only | Search, read a file, query a replica | Auto-allow within scope |
| Reversible write | Create a branch, draft a document, write to a scratch table | Auto-allow with logging; easy undo |
| Externally visible | Send an email, post a comment, open a pull request | Approval, or allow under strict templates and limits |
| Irreversible or high impact | Delete data, payments, production deploys, permission changes | Explicit human approval every time |

Approval requests should show the exact action and arguments (the diff, the recipient, the
amount), not the model's summary of them. The task state is persisted while waiting, so an
approval can arrive minutes or hours later. Watch for approval fatigue: if people click
"approve" on everything, tighten the auto-allow rules so that prompts are rare and meaningful.

## 8. Prompt-injection threat model for tool outputs

Anything the agent reads may contain text written by an attacker: a web page, an issue
comment, an email, a file in a repository, the output of another tool. The model cannot
reliably tell data from instructions, so **all tool output is untrusted input.**

The dangerous combination is an agent that has, in the same session:

1. access to private data,
2. exposure to untrusted content, and
3. a way to send data out (network, email, a public comment).

Remove any one of the three and data theft through injection becomes much harder.

| Defence | What it does | Limitation |
|---|---|---|
| Delimit and label tool output as data | Reduces accidental instruction-following | Not a guarantee; models can still be steered |
| Injection classifiers on tool output | Flags suspicious content | Misses novel phrasing; false positives |
| Capability separation | The context that reads untrusted content has no write or egress tools | Constrains what the agent can do in one pass |
| Egress allow-list and no secrets in context | Limits what can be stolen and where it can go | Allowed destinations can still be abused |
| Approval for sensitive actions | Human sees the real arguments | Depends on reviewer attention |
| Taint tracking | Mark data derived from untrusted sources; block it from flowing into sensitive tool arguments | Engineering effort; conservative policies block legitimate work |

Structural defences (the last four rows) are what actually hold. Detection and prompt wording
are useful layers, not the boundary.

## 9. State and memory management

| Kind | Contents | Storage | Issue to manage |
|---|---|---|---|
| Working context | Recent messages, tool calls, observations | Model context window | Fills up; summarise or drop old observations |
| Scratchpad or task state | Plan, task list, intermediate results | Session store or files in the sandbox | Must survive restarts; checkpoint each step |
| Artefacts | Files, diffs, reports | Object storage | Versioning and access control |
| Long-term memory | Facts and preferences across sessions | Database or vector store | Staleness, privacy, and **memory poisoning** by injected content |

- Checkpoint after every step (inputs, tool call, result) so a crashed worker can resume
  instead of restarting an expensive task.
- Compact context deliberately: keep the goal, the plan and key decisions; replace bulky tool
  output with a short summary plus a reference to the stored full result.
- Treat writes to long-term memory as a privileged action. Content from untrusted sources
  should not become a permanent instruction for future sessions.

## 10. Observability and replay

- **Trace per task, span per step:** model input and output, tool name and arguments, policy
  decision, sandbox id, exit code, latency, tokens, cost.
- **Immutable audit log** of every side-effecting action with the approving human, if any.
- **Replay:** with recorded model outputs and tool results, a run can be stepped through
  deterministically to debug, or re-run against a new model or prompt as a regression test.
- **Metrics:** task success rate, steps per task, tool error rate, approval rate and latency,
  budget-exhaustion rate, sandbox start time, blocked egress attempts.
- Redact secrets and personal data before traces are stored.

## 11. Loop and budget limits

- Maximum steps per task, maximum tool calls per tool, and maximum sub-agent depth.
- Token and spend budget per task and per tenant; stop cleanly with a partial result when hit.
- Wall-clock deadline for the whole task.
- **Loop detection:** identical tool call with identical arguments repeated, or no progress on
  the plan across several steps, triggers a forced re-plan or a stop.
- Bounded retries per failing tool, with backoff.
- A kill switch that halts a session, and a global one that halts a tool for everyone.

## 12. Failure modes and mitigations

| Failure mode | Symptom | Mitigation |
|---|---|---|
| Infinite or unproductive loop | Same action repeated, cost climbs | Step and spend budgets, repetition detection, forced re-plan |
| Hallucinated tool or arguments | Calls a tool that does not exist or passes invalid fields | Schema validation with structured errors; constrained tool-call decoding |
| Prompt injection through tool output | Agent follows instructions found in a page or file | Capability separation, egress allow-list, approval gates, taint tracking |
| Data exfiltration | Private data sent to an attacker-controlled destination | Default-deny egress, no secrets in context, block metadata endpoints |
| Sandbox escape | Code reaches the host or another tenant | Hardware-virtualised isolation, hardened guest, patched kernels, no shared sandboxes |
| Over-privileged credential | A confused agent damages resources outside the task | Per-session scoped short-lived tokens, read and write separation |
| Destructive action by mistake | Deleted data, bad deploy | Approval for irreversible actions, dry-run mode, backups and undo paths |
| Duplicate side effects on retry | Two emails, two charges | Idempotency keys, checkpointing before and after each action |
| Context overflow | Agent forgets the goal or earlier decisions | Compaction, external task state, sub-agents with scoped context |
| Memory poisoning | Bad instruction persists across sessions | Gate memory writes, record provenance, allow review and expiry |
| Resource exhaustion | Sandbox starves the host | Quotas on CPU, memory, disk, processes and time |
| Silent wrong result | Agent reports success but the task is not done | Verification steps (run tests, re-read state), outcome-based evaluation |

## 13. What interviewers probe at senior and staff level

- **Where is the trust boundary?** Expect to state plainly that the model is not a security
  boundary and that enforcement lives in the runtime.
- **Isolation choice:** containers versus microVMs for multi-tenant untrusted code, and what
  you would add inside either.
- **Egress design:** how the sandbox installs packages without being able to exfiltrate data
  or reach internal services.
- **Prompt injection:** a structural defence, not "we tell the model to ignore it".
- **Credential flow:** how a tool call is authorised on behalf of a user without the secret
  ever entering the context.
- **Approval design** that stays useful: what is auto-allowed, what is gated, and how to avoid
  approval fatigue.
- **Durability:** resuming a multi-hour task after a worker crash without repeating side
  effects.
- **Evaluating agents:** task-level success on a benchmark of realistic tasks, trajectory
  review, and regression tests built from replayed traces
  (see [evals-and-guardrails.md](evals-and-guardrails.md)).
- **Cost control:** budgets, cheaper models for sub-steps, and when a fixed workflow beats an
  autonomous loop.

## 14. Summary

- The model proposes actions; deterministic code validates, authorises and executes them.
- Run generated code in an ephemeral, strongly isolated sandbox with default-deny egress and
  hard resource limits.
- Give each session the smallest credential that completes the task, and keep secrets out of
  the context.
- Treat every tool output as untrusted; break the combination of private data, untrusted
  content and an outbound channel.
- Checkpoint, trace and budget every step.

Related reading: [llm-serving-and-inference.md](llm-serving-and-inference.md) for the cost of
each loop iteration, [production-rag.md](production-rag.md) for retrieval as a tool.
