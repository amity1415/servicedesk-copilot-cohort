import pytest


def test_postgres_assets_bind_request_parameters_and_check_ownership(monkeypatch):
    from copilot.mcp_servers.assets import ROW_LIMIT, PostgresAssets

    directory = PostgresAssets("unused://fixture")
    statements = []

    def read(query, values):
        statements.append((query, values))
        if "public.employees" in query:
            return [{"role": "employee"}]
        return [{"asset_tag": "LH-L-00001", "assigned_to": "E1261"}]

    monkeypatch.setattr(directory, "_read", read)
    with pytest.raises(PermissionError):
        directory.assets("E1261", "E1166")
    assert len(statements) == 1
    assert directory.assets("E1261", "E1261")[0]["assigned_to"] == "E1261"
    query, parameters = statements[-1]
    assert "E1261" not in query
    assert parameters == ("E1261", ROW_LIMIT)
