# IoT and desktop project checklist

Two related domains that share one theme: the program runs somewhere you do not control (a device on a flaky network, a user's machine).

## IoT: devices and telemetry

| Check | Ask |
|---|---|
| The whole system runs from a simulator; hardware is optional | "Can I run this with no board attached?" |
| Each reading carries a device id and a device-side timestamp | "The device was offline for an hour and then sent a backlog. What times are stored?" |
| The delivery guarantee is known and duplicates are handled | "The same reading arrives twice. What is in the database?" |
| Out-of-order and late data have a defined rule | "A reading from five minutes ago arrives now. What happens to the chart and the alert?" |
| The device buffers and retries when the network drops, with a bounded buffer | "What happens after a day offline?" |
| Per-device credentials; nothing hard-coded in firmware or the repository | "If one device is stolen, what can the thief do?" |
| Alerts fire once per incident, with a clear condition | "The sensor hovers around the threshold. How many alerts?" |
| Storage is designed for time-series queries; old data is downsampled or expired | "How big is this table in a year?" |
| Power and bandwidth are considered if the device is battery-powered | "How often does it transmit and why?" |

## Desktop: applications

| Check | Ask |
|---|---|
| Long work runs off the UI thread; the window never freezes | "Import a large file. Can I still move the window?" |
| Model and view are separate; logic is testable without the GUI | "Run the tests with no display." |
| User data lives in the platform's user-data directory, not next to the source | "Where is the database file after installation?" |
| Autosave or explicit save, and a defined behaviour on crash | "Kill the process mid-edit. What is lost?" |
| File operations handle missing files, permission errors and very large inputs | "Open a file you cannot read." |
| Keyboard shortcuts and focus order work | "Do the whole task without the mouse." |
| It can be packaged or run from source with documented steps | "How does a non-developer install this?" |

## Both

| Check | Ask |
|---|---|
| Tests for the core logic | "Which test covers the duplicate-reading rule / the save path?" |
| Logs that would let you diagnose a failure after the fact | "A user says it broke yesterday. What do you look at?" |
| Configuration through a file or environment variables, with sensible defaults | "How do I change the broker address / data folder?" |
| The README shows it running (screenshot, GIF or recorded demo) | "Show it working." |

## Common interview follow-ups

- How would this change with ten thousand devices?
- How would you update the software on devices already deployed?
- What happens when the disk is full?
- How do you keep the UI responsive while a background job runs, and how does the job report progress?
