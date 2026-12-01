# Web project checklist

Raise an item when the current milestone touches it. "Ask" is the question to put to the learner.

## Correctness and data

| Check | Ask |
|---|---|
| Server-side validation of every input (the client can be bypassed) | "What happens if I send this request with curl and a negative quantity?" |
| Database constraints back up the application rules (unique, not null, foreign keys) | "Which rule is enforced only in code?" |
| Queries are parameterised; no string-built SQL | "Show me the query that takes user input." |
| Indexes exist for the main lookups | "Which query runs on every page load, and what index serves it?" |
| Pagination on list endpoints | "What does this return with a million rows?" |
| Money and counters use integers or decimals, not floats | "How do you store a price?" |

## Security

| Check | Ask |
|---|---|
| Passwords stored as salted hashes (bcrypt, scrypt, argon2) | "What is in the password column?" |
| Authorisation checked on the server for every resource, not just authentication | "Can user A fetch user B's record by changing the id in the URL?" |
| Output is escaped; user content is not inserted as raw HTML | "What happens if a username is `<script>alert(1)</script>`?" |
| State-changing requests are protected against CSRF when cookies carry the session | "How does the server know this POST came from your page?" |
| Secrets come from environment variables; `.env` is ignored by Git | "Search the history for the API key." |
| Rate limiting on login and other expensive endpoints | "What stops a script trying a million passwords?" |

## Behaviour and experience

| Check | Ask |
|---|---|
| Correct HTTP status codes and a consistent error shape | "What does a validation failure return?" |
| Loading, empty and error states exist in the UI | "Show me the page with no data and with the API down." |
| Works at phone width; controls reachable by keyboard; images have alt text | "Tab through the form for me." |
| No blocking work in the request path that could be queued | "What makes this endpoint slow?" |

## Delivery

| Check | Ask |
|---|---|
| Tests for the core logic and at least one API-level test | "Which test would fail if the main feature broke?" |
| CI runs tests on every push | "Show me the last green run." |
| One command starts it locally; the README says how | "Clone it into a new folder and follow your README." |
| Deployed, or a recorded walkthrough exists | "Where can I try it?" |

## Common interview follow-ups

- How would you cache this, and how do you invalidate the cache?
- What happens to in-flight requests during a deploy?
- Where is the single point of failure?
- How would you add a second server, and what breaks when you do (sessions, uploads, scheduled jobs)?
