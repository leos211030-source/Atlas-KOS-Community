# Atlas-KOS Community

An experimental, dependency-free Python reference library for governance-aware AI agent workflows, extracted from the existing Atlas-KOS automation platform.

## Features
- Typed authority requests and decisions
- Risk classification and human approval states
- Agent capability registry and availability-aware delegation
- Execution result normalization
- SHA-256 evidence validation

The library makes policy decisions; it does not execute commands, control devices, call a model or enforce an OS sandbox.

## Quick start
Requires Python 3.10+; no third-party runtime packages. From the repository root:

```bash
python -m unittest discover -s tests -v
python -m examples.demo
```

## Architecture
Task -> risk -> authority/approval -> capability-based delegation.
External executor (not included) -> normalized result -> evidence validation.

The demo uses synthetic inputs only. Production integrations, Telegram, live credentials and remote execution are excluded.

## Roadmap
Evaluate Grok API / Grok Build integration with explicit approvals, bounded tasks and independent evidence review. No Grok integration or live benchmark is claimed.

## Security and license
See SECURITY.md. This is an experimental reference implementation, not a security boundary. Public distribution and licensing are pending owner review. No open-source license is granted by this staging copy.
