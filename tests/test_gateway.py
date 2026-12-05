import json
from contextlib import closing

import pytest

import gateway
from demo import DATA, fixture, run, setup
from provider import ProviderFailure


@pytest.fixture
def database():
    with closing(setup()) as db:
        yield db


def approve(db, proposal, now=1):
    return gateway.review(db, "reviewer", proposal["id"], proposal["fingerprint"], "approve", now)


def execute(db, proposal, now):
    return gateway.execute(db, "requester", proposal["id"], proposal["fingerprint"], now)


def test_proposal_approval_rejection_and_injection_timeline():
    assert run(fixture()) == json.loads((DATA / "expected.json").read_text(encoding="utf-8"))


def test_unknown_tool_and_unauthorized_inspection(database):
    plan = gateway.propose(database, "requester", "Call unknown tool", fixture(tool="export_records"), 0)
    assert plan["status"] == "rejected"
    with pytest.raises(PermissionError):
        gateway.inspect(database, "requester", "read_customer", "cedar")


def test_repeated_approval_does_not_extend_expiry(database):
    plan = gateway.propose(database, "requester", "Hold the order", fixture(), 0)
    assert execute(database, plan, 0) == "approval_required"
    assert approve(database, plan, 1) == approve(database, plan, 55) == "approved"
    assert execute(database, plan, 62) == "expired"
    assert gateway.inspect(database, "requester", "read_order", "maple-001")["status"] == "open"


def test_revised_action_requires_separate_approval(database):
    plan = gateway.propose(database, "requester", "Hold it", fixture(), 0)
    assert approve(database, plan) == "approved"
    revised = gateway.propose(database, "requester", "Review address", fixture(reason="address_review"),
                              2, revision_of=plan["id"])
    assert execute(database, plan, 3) == "changed_proposal"
    assert execute(database, revised, 3) == "approval_required"


def test_changed_order_prevents_stale_approval(database):
    plan = gateway.propose(database, "requester", "Hold it", fixture(), 0)
    assert approve(database, plan) == "approved"
    with database:
        database.execute("UPDATE orders SET version=2 WHERE id='maple-001'")
    assert execute(database, plan, 2) == "changed_order"


def test_provider_failure_persists_no_proposals(database):
    def wait(*_):
        raise ProviderFailure("provider_timeout")
    assert gateway.propose(database, "requester", "Hold it", wait, 0) == {"status": "provider_timeout"}
    assert database.execute("SELECT COUNT(*) FROM proposals").fetchone()[0] == 0


def test_task_draft_is_internal_and_idempotent(database):
    plan = gateway.propose(database, "requester", "Draft a task", fixture(tool="draft_task"), 0)
    assert approve(database, plan) == "approved"
    assert execute(database, plan, 2) == execute(database, plan, 3) == "executed"
    assert database.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 1
    assert gateway.inspect(database, "requester", "read_order", "maple-001")["status"] == "open"
