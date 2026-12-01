# Blockchain project checklist

Deployed contracts cannot be patched, so the bar for testing and review is higher than for other projects. Use a local chain or a public testnet only. Never ask for, paste or store a private key or seed phrase.

## Contract correctness

| Check | Ask |
|---|---|
| The contract's states and allowed transitions are written down | "Draw the state machine. Which transitions must revert?" |
| Checks-effects-interactions: state is updated before any external call or transfer | "On the withdraw path, which line changes the balance and which line sends funds?" |
| Re-entrancy is prevented and tested with a malicious receiver contract | "Show me the test where the receiver calls back in." |
| Pull payments instead of pushing funds in a loop | "What happens if one of a thousand refund transfers fails or runs out of gas?" |
| Access control on every privileged function | "Who can call this, and where is that enforced?" |
| No unbounded loops over user-controlled data | "How much gas does this cost with ten thousand contributors?" |
| Arithmetic behaviour is understood (checked arithmetic by default in recent Solidity; explicit care for older versions and unchecked blocks) | "Can this subtraction underflow?" |
| Return values of external calls are checked | "What if the transfer returns false?" |
| Block timestamp used only for coarse deadlines; no on-chain randomness from block data | "Who can influence this value?" |

## Testing

| Check | Ask |
|---|---|
| A test for every state transition and every revert condition | "Which revert has no test?" |
| Edge cases: zero amount, exact goal, one second before and after the deadline, second withdrawal | "What happens at exactly the deadline?" |
| Events are asserted in tests | "How does the front end learn this happened?" |
| Tests run against a local chain in CI | "Show me the last run." |
| A static-analysis or linter pass is recorded, with findings addressed or explained | "What did the tool flag and why is it acceptable?" |

## Data and front end

| Check | Ask |
|---|---|
| Only what must be trustless is stored on-chain; everything on-chain is public | "Why is this field on-chain? Could anyone read it?" |
| Every state change emits an event | "Can the UI rebuild history from events alone?" |
| The front end handles a rejected transaction, a pending transaction and the wrong network | "Reject the transaction in the wallet. What does the page show?" |
| Contract addresses and network are configuration, not hard-coded | "How do you point this at a different deployment?" |

## Written security review

The README should include a short review by the author: the attacks considered (re-entrancy, access control, denial of service through gas, front-running where relevant), how each is prevented, and what is knowingly not handled.

## Common interview follow-ups

- What can the contract owner do that they should not be able to?
- How would you upgrade this contract, and what are the risks of upgradability?
- What does a transaction cost in gas and what dominates it?
- What happens if the same transaction is observed in the mempool and copied with a higher fee?
