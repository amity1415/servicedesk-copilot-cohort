"""Display and operate an authenticated onboarding plan."""

import httpx
import streamlit as st


def show_onboarding(base, headers):
    def request(method, path, **kwargs):
        try:
            response = httpx.request(method, base + path, headers=headers, timeout=10, **kwargs)
            response.raise_for_status()
            return response.json()
        except (httpx.HTTPError, ValueError) as error:
            st.error(str(error))
            return None

    with st.expander("Onboarding plan"):
        candidate = st.text_input("Candidate ID")
        start_date = st.text_input("Start date (YYYY-MM-DD)")
        if st.button("Create or reopen plan"):
            result = request(
                "POST",
                "/onboarding/plans",
                json={
                    "candidate_id": candidate.strip(),
                    "start_date": start_date.strip(),
                },
            )
            st.session_state.onboarding_plan_id = result["id"] if result else None
        plan_id = st.session_state.get("onboarding_plan_id")
        if not plan_id:
            return
        endpoint = f"/onboarding/plans/{plan_id}"
        plan = request("GET", endpoint)
        if not plan:
            return
        advance = st.button("Run ready steps", disabled=plan["status"] != "pending")
        account = plan["steps"]["account"]
        retry = st.button(
            "Retry account step",
            disabled=not (
                account["status"] == "failed"
                and account["attempts"] == 1
                and account["evidence"].get("retryable", False)
            ),
        )
        if advance or retry:
            plan = request("POST", endpoint + "/advance", json={"retry": retry}) or plan
        st.write(f"Plan status: {plan['status']}")
        st.table(
            [
                {
                    "Step": step,
                    "Prerequisites": ", ".join(row["depends_on"]),
                    "Status": row["status"],
                    "Attempts": row["attempts"],
                }
                for step, row in plan["steps"].items()
            ]
        )
        st.json(plan["trace"])
