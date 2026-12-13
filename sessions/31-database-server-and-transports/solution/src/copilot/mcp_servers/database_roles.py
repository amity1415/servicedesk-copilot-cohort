"""Provision an isolated SELECT-only identity on the seeded local teaching database."""

from contextlib import contextmanager
from secrets import token_hex


@contextmanager
def temporary_reader(admin_url: str):
    import psycopg
    from psycopg import sql
    from psycopg.conninfo import conninfo_to_dict, make_conninfo

    params = conninfo_to_dict(admin_url)
    if params.get("host") not in {"localhost", "127.0.0.1", "::1"} or params.get(
        "hostaddr", ""
    ) not in {"", "127.0.0.1", "::1"}:
        raise ValueError("Use a loopback PostgreSQL DSN for the local database lab")
    if "service" in params:
        raise ValueError("Use an explicit loopback connection rather than a service definition")

    role = "cohort_assets_" + token_hex(8)
    identifier = sql.Identifier(role)
    password = token_hex(24)
    with psycopg.connect(admin_url, connect_timeout=5, autocommit=True) as admin:
        with admin.transaction():
            admin.execute(
                sql.SQL(
                    "CREATE ROLE {} LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOINHERIT PASSWORD {}"
                ).format(identifier, sql.Literal(password))
            )
            admin.execute(sql.SQL("GRANT USAGE ON SCHEMA public TO {}").format(identifier))
            admin.execute(
                sql.SQL(
                    "GRANT SELECT ON public.employees, public.devices, public.software_catalogue, "
                    "public.entitlements, public.service_incidents TO {}"
                ).format(identifier)
            )
        try:
            yield make_conninfo(admin_url, user=role, password=password)
        finally:
            with admin.transaction():
                admin.execute(sql.SQL("DROP OWNED BY {}").format(identifier))
                admin.execute(sql.SQL("DROP ROLE {}").format(identifier))


def check_reader(reader_url: str) -> dict:
    import psycopg

    with psycopg.connect(reader_url, connect_timeout=5) as db:
        (employee_count,) = db.execute("SELECT count(*) FROM public.employees").fetchone()
        writable, superuser = db.execute(
            """SELECT has_table_privilege(current_user, 'public.employees', 'INSERT'),
                      rolsuper FROM pg_roles WHERE rolname = current_user"""
        ).fetchone()
        if writable or superuser:
            raise AssertionError("The reader has excessive PostgreSQL privileges")
        try:
            db.execute("INSERT INTO public.employees (employee_id) SELECT 'E0000' WHERE false")
        except psycopg.errors.InsufficientPrivilege as error:
            sqlstate = error.sqlstate
            db.rollback()
        else:
            # This zero-row probe still requires INSERT permission.
            raise AssertionError("PostgreSQL allowed the INSERT probe")
    return {
        "employees_visible": employee_count,
        "write_denied_sqlstate": sqlstate,
        "reader_superuser": superuser,
    }
