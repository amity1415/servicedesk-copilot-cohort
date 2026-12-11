"""Controls for explicitly saved presentation preferences."""

import httpx
import streamlit as st

from copilot.agents.employee_memory import TOPICS


def show_memory(base, headers):
    def request(method, payload=None):
        try:
            response = httpx.request(
                method, base + "/memory", headers=headers, json=payload, timeout=10
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as error:
            st.error(str(error))
            return None

    with st.expander("Personal memory"):
        detail = st.selectbox("Detail", ["concise", "guided"])
        answer_format = st.selectbox("Answer format preference", ["steps", "summary"])
        prior_issue = st.selectbox("Last issue to remember", ["None", *TOPICS])
        values = {"detail": detail, "format": answer_format}
        if prior_issue != "None":
            values["last_issue"] = prior_issue
        consent = st.checkbox("Remember these details across conversations")
        if st.button("Save preferences", disabled=not consent) and request(
            "PUT",
            {
                "consent": consent,
                "values": values,
            },
        ):
            st.success("Preferences saved.")
        if st.button("View saved preferences"):
            result = request("GET")
            if result is not None:
                st.json(result["preferences"])
        if st.button("Clear my memory") and request("DELETE"):
            st.success("Presentation preferences and topic summaries cleared.")
        st.caption(
            "Approvals, operational audit records and workflow checkpoints retain their own state."
        )
