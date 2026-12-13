import os
from pathlib import Path

from copilot.tools.verify_approval import verify

DATA = Path(os.environ.get("COHORT_DATA_DIR", "data"))


def test_finsight_approval_over_http():
    report = verify(DATA)
    assert report["grants"] == 1


def test_two_requests_compete_for_final_named_seat(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    from copilot.tools.runtime import Runtime

    runtime = Runtime(tmp_path / "approvals.sqlite3", DATA)
    rows = runtime.rows

    def constrained_rows(table):
        records = rows(table)
        if table != "software_catalogue":
            return records
        used = sum(row["app_id"] == "APP-020" for row in rows("entitlements"))
        return [
            dict(row, seats_total=str(used + 1)) if row["app_id"] == "APP-020" else row
            for row in records
        ]

    runtime.rows = constrained_rows
    ids = []
    for index, employee in enumerate(("E1237", "E1261")):
        request = runtime.request_access(employee, "APP-020", f"seat-{index}")
        for actor in {request["approver"], request["data_owner"]}:
            runtime.decide(actor, request["id"], "approve")
        ids.append(request["id"])
    start = Barrier(2)

    def claim(request_id):
        start.wait(timeout=5)
        try:
            return runtime.fulfil("E1203", request_id)["status"]
        except ValueError as exc:
            assert str(exc) == "no available licence; escalate"
            return "capacity conflict"

    with ThreadPoolExecutor(max_workers=2) as workers:
        assert sorted(workers.map(claim, ids)) == ["capacity conflict", "fulfilled"]
    with runtime.connect() as db:
        assert db.execute("SELECT count(*) FROM grants").fetchone()[0] == 1
        assert sorted(row[0] for row in db.execute("SELECT status FROM requests")) == [
            "approved",
            "fulfilled",
        ]
