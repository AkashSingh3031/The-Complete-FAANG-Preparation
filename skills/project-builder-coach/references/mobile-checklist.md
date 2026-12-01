# Mobile project checklist

Raise an item when the current milestone touches it.

## Architecture and state

| Check | Ask |
|---|---|
| UI, state and data access are separate layers | "Can you test the logic without launching a screen?" |
| Screen state survives rotation and the app being backgrounded and killed | "Rotate the phone on the edit screen. What happened to the draft?" |
| A single source of truth for data (usually the local database) | "If the network and the cache disagree, which wins and where is that decided?" |
| Navigation handles the back button and deep links predictably | "Open the detail screen directly. What does back do?" |

## Offline and network

| Check | Ask |
|---|---|
| The app is usable with no connection; the network never blocks a screen | "Turn on airplane mode and use it." |
| Requests have timeouts and retry with backoff | "What happens on a train going through a tunnel?" |
| Sync is idempotent; records have client-generated ids | "The request succeeded but the response was lost. What happens on retry?" |
| Deletes and conflicts have a defined rule | "Edit the same item on two devices offline. Which edit survives, and is that written down?" |
| Loading, empty and error states on every screen that loads data | "Show me each one." |

## Platform behaviour

| Check | Ask |
|---|---|
| Permissions requested at the moment of need, with an explanation, and denial handled | "Deny the location permission. Does the app still work?" |
| No work on the main thread that can block the UI | "What runs when I tap save?" |
| Lists recycle views and paginate | "Scroll a list of 5,000 items." |
| Text scales with system font size; touch targets are large enough; screen-reader labels exist | "Turn on the largest font size." |
| Dark mode and different screen sizes do not break layouts | "Show it on a small phone and a tablet." |

## Data and security

| Check | Ask |
|---|---|
| Tokens stored in the platform's secure storage (Keychain / Keystore), not plain preferences | "Where is the auth token?" |
| No API secrets embedded in the app binary | "What could someone extract by unpacking the app?" |
| A local schema migration path exists | "You shipped version 1. How does version 2 change a table without losing data?" |

## Delivery

| Check | Ask |
|---|---|
| Unit tests for view models / repositories | "Which test covers the sync conflict rule?" |
| A build anyone can run: documented SDK versions and one command | "Follow your README on a clean machine." |
| Screenshots or a short screen recording in the README | "Show it working." |

## Common interview follow-ups

- How do you keep the app responsive while syncing a large backlog?
- How do you measure and reduce battery and data use?
- How would you roll out a risky change to a fraction of users?
- What crash and error reporting would you add first?
