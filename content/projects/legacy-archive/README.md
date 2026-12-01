# Legacy archive

Reference-only projects from 2021. They are kept for reading, not for running: their
dependencies are years out of date and are **not maintained**.

| Project | Stack | Dependency list |
|---|---|---|
| [`01-google-clone`](01-google-clone/README.md) | React 16, Material-UI 4, Firebase hosting | [`package.legacy.json`](01-google-clone/package.legacy.json) |
| [`02-netflix-clone`](02-netflix-clone/README.md) | React 16, axios, react-youtube, Firebase hosting | [`package.legacy.json`](02-netflix-clone/package.legacy.json) |
| [`008-real-time-face-mask-detection`](008-real-time-face-mask-detection/README.md) | TensorFlow / Keras, OpenCV | [`requirements.legacy.txt`](008-real-time-face-mask-detection/requirements.legacy.txt) |

## Why the manifests are renamed

Dependency scanners (Dependabot, `npm audit`, `pip-audit`) look for files named exactly
`package.json`, `package-lock.json` or `requirements.txt`. With those names present, the
repository received a steady stream of alerts and update pull requests for code nobody
deploys. The manifests are therefore stored as `package.legacy.json` and
`requirements.legacy.txt`: the dependency information is preserved, but tools no longer
treat these folders as live projects. The lockfiles were removed earlier (see
`AUDIT_REPORT.md`, Phase 2).

## Running one anyway

At your own risk, in an isolated environment, and never with real credentials:

```bash
# React apps
cd 01-google-clone
cp package.legacy.json package.json     # do not commit this copy
npm install && npm start

# Face-mask detection
cd 008-real-time-face-mask-detection
python3 -m venv .venv && .venv/bin/pip install -r requirements.legacy.txt
```

Expect known vulnerabilities in the installed versions and possible install failures on
current Node.js and Python releases. The React apps also need your own API keys; none are
included.

For maintained, verifiable project work use the
[project blueprints](../../../roadmaps/02-intermediate-sde/project-blueprints.md) instead.
