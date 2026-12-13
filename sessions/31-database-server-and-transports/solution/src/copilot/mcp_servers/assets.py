"""Fixed, bounded assets queries with actor-bound access in both adapters."""

from pathlib import Path

from copilot.tools.directory import Directory

ROW_LIMIT = 100


class FixtureAssets(Directory):
    def incidents(self, region):
        return [
            row for row in self.rows("service_incidents") if row["region"] in {region, "global"}
        ][:ROW_LIMIT]

    def catalogue(self):
        return self.rows("software_catalogue")[:ROW_LIMIT]

    def licences(self, app_id):
        software = next((row for row in self.catalogue() if row["app_id"] == app_id), None)
        if software is None:
            raise ValueError("Unknown software application")
        used = sum(row["app_id"] == app_id for row in self.rows("entitlements"))
        return {"app_id": app_id, "seats_total": software["seats_total"], "seed_used": used}


class PostgresAssets:
    def __init__(self, database_url: str):
        self.database_url = database_url

    def _read(self, query, parameters=()):
        import psycopg
        from psycopg.rows import dict_row

        with psycopg.connect(
            self.database_url,
            connect_timeout=5,
            options="-c statement_timeout=5000",
            row_factory=dict_row,
        ) as db:
            return db.execute(query, parameters).fetchall()

    def employee(self, employee_id):
        rows = self._read(
            """SELECT employee_id, full_name, department, job_title, role,
                      manager_id, office, region, status
                 FROM public.employees WHERE employee_id = %s LIMIT 1""",
            (employee_id,),
        )
        if not rows:
            raise PermissionError("Employee profile unavailable")
        return rows[0]

    def assets(self, actor, employee_id):
        if actor != employee_id and self.employee(actor)["role"] not in {"admin", "analyst"}:
            raise PermissionError("employees may only read their own assets")
        return self._read(
            """SELECT asset_tag, device_type, model, os, os_version, assigned_to, status,
                      ram_gb, storage_gb, encrypted, compliant, pending_updates
                 FROM public.devices WHERE assigned_to = %s ORDER BY asset_tag LIMIT %s""",
            (employee_id, ROW_LIMIT),
        )

    def incidents(self, region):
        return self._read(
            """SELECT incident_id, service, region, status, started_at::text,
                      resolved_at::text, message
                 FROM public.service_incidents WHERE lower(region) IN (lower(%s), 'global')
                 ORDER BY incident_id LIMIT %s""",
            (region, ROW_LIMIT),
        )

    def catalogue(self):
        return self._read(
            """SELECT app_id, name, vendor, category, licence_type, annual_charge_usd,
                      approval_rule, platforms, delivery, restricted, seats_total
                 FROM public.software_catalogue ORDER BY app_id LIMIT %s""",
            (ROW_LIMIT,),
        )

    def licences(self, app_id):
        rows = self._read(
            """SELECT c.app_id, c.seats_total, count(e.employee_id) AS seed_used
                 FROM public.software_catalogue c
                 LEFT JOIN public.entitlements e ON e.app_id = c.app_id
                 WHERE c.app_id = %s GROUP BY c.app_id, c.seats_total LIMIT 1""",
            (app_id,),
        )
        if not rows:
            raise ValueError("Unknown software application")
        return rows[0]


def register_assets(actor: str, data: Path, register_tool, database_url: str | None = None):
    directory = PostgresAssets(database_url) if database_url else FixtureAssets(data)
    employee = directory.employee(actor)

    @register_tool
    def get_assets(employee_id: str) -> dict:
        """Read authorized employee assets."""
        return {"rows": directory.assets(actor, employee_id)[:ROW_LIMIT]}

    @register_tool
    def get_employee() -> dict:
        """Read the authenticated employee's profile."""
        return directory.employee(actor)

    @register_tool
    def check_service_status() -> dict:
        """Read regional service incidents."""
        return {"rows": directory.incidents(employee["region"])}

    @register_tool
    def get_software_catalogue() -> dict:
        """Read the synthetic software catalogue and approval requirements."""
        return {"rows": directory.catalogue()}

    @register_tool
    def check_licences(app_id: str) -> dict:
        """Read aggregate licence capacity without exposing other employees."""
        return directory.licences(app_id)


def main():
    import os

    from mcp.server.fastmcp import FastMCP

    server = FastMCP("larkhaven-assets_db")
    register_assets(
        os.environ["COPILOT_ACTOR"],
        Path(os.environ["COPILOT_DATA_DIR"]),
        server.tool(),
        os.environ["COPILOT_ASSETS_DATABASE_URL"],
    )
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
