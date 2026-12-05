# Operations Approval Gateway

A natural language request can suggest an operational change. This gateway checks the requester's access, then gives an authorized reviewer the exact action to approve.

## Quick start

Use Python 3.14. Create a virtual environment and run the synthetic demonstration.

```
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements-dev.txt
python -m demo
```

On macOS or Linux use `source .venv/bin/activate` to activate the environment.

## Example

A request proposes placing order `maple-001` on hold. The order stays open until a reviewer approves the action and it is executed. A proposal targeting another customer's order is rejected.

## Tests

```
python -m pytest -q
python -m ruff check .
```

## Limits

Only fictional records and bounded actions are included. Approval and execution are exercised locally. A fixture supplies the default proposal.

Run `python -m demo --ollama` for an optional proposal produced by a local text processor. Set `OLLAMA_URL` and `OLLAMA_MODEL` to use a different local configuration.
