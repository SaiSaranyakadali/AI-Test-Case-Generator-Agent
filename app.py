import streamlit as st
import pandas as pd

from agent import TestCaseAgent, AgentError
from database import init_db, save_test_run, get_history, get_test_run
from export_utils import dataframe_to_csv

st.set_page_config(
    page_title="AI Test Case Generator Agent",
    page_icon="🧪",
    layout="wide"
)

init_db()

st.title("🧪 AI Test Case Generator Agent")
st.caption(
    "Convert plain-language software requirements into structured, reviewable test cases."
)

# Sidebar - Previous Generations Only
with st.sidebar:
    st.header("🗂️ Previous Generations")

    history = get_history()

    if history:
        options = {
            f"#{row['id']} · {row['feature'][:45]} · {row['created_at']}": row["id"]
            for row in history
        }

        selected_label = st.selectbox(
            "Load saved result",
            ["Select a saved run"] + list(options.keys())
        )

        if selected_label != "Select a saved run":
            if st.button("Load selected run", use_container_width=True):
                st.session_state["loaded_run"] = options[selected_label]
                st.rerun()
    else:
        st.info("No saved generations yet.")


# Requirement Input
st.subheader("1. Enter Software Requirement")

requirement = st.text_area(
    "Describe the feature you want to test",
    height=150,
    placeholder="Example: A user should be able to register using name, email, and password. Email must be unique and password must contain at least 8 characters.",
    key="requirement_input"
)

col1, col2 = st.columns([1, 5])

with col1:
    generate = st.button(
        "✨ Generate Test Cases",
        type="primary",
        use_container_width=True
    )


# Generate Test Cases
if generate:

    if not requirement.strip():
        st.warning("Please enter a software requirement before generating test cases.")

    elif len(requirement.strip()) < 15:
        st.warning("The requirement is too short. Please provide more details.")

    else:
        try:
            with st.spinner(
                "Analyzing requirement and generating test cases with AI..."
            ):
                agent = TestCaseAgent(model_name="llama3.2")
                result = agent.run(requirement.strip())

            st.session_state["active_requirement"] = requirement.strip()
            st.session_state["active_analysis"] = result["analysis"]
            st.session_state["active_cases"] = pd.DataFrame(
                result["test_cases"]
            )

            st.session_state.pop("loaded_run", None)

            st.success(
                f"Successfully generated {len(result['test_cases'])} test cases!"
            )

        except AgentError as exc:
            st.error(str(exc))

        except Exception as exc:
            st.error(f"Unexpected error: {exc}")


# Load Previous Results
if "loaded_run" in st.session_state:

    saved = get_test_run(st.session_state["loaded_run"])

    if saved:
        st.session_state["active_requirement"] = saved["requirement"]
        st.session_state["active_analysis"] = saved["analysis"]
        st.session_state["active_cases"] = pd.DataFrame(
            saved["test_cases"]
        )

        del st.session_state["loaded_run"]


# Display Generated Test Cases
if "active_cases" in st.session_state:

    st.divider()

    # Requirement Analysis
    st.subheader("2. Requirement Analysis")

    analysis = st.session_state.get("active_analysis", {})

    st.write(
        "**Feature identified:**",
        analysis.get("feature", "Not specified")
    )

    st.write(
        "**Testing purpose:**",
        analysis.get("testing_purpose", "Not specified")
    )

    categories = analysis.get("scenario_categories", [])

    st.write(
        "**Scenario categories:**",
        ", ".join(categories) if categories else "Not specified"
    )

    assumptions = analysis.get("assumptions", [])

    if assumptions:
        st.warning(
            "Assumptions to review: " + "; ".join(assumptions)
        )

    clarifications = analysis.get("clarification_needed", [])

    if clarifications:
        st.info(
            "Clarification needed: " + "; ".join(clarifications)
        )

    # Test Case Editor
    st.subheader("3. Review and Edit Test Cases")

    st.caption(
        "Edit test cases directly in the table. Select test-case IDs to delete them."
    )

    df = st.session_state["active_cases"].copy()

    edited = st.data_editor(
        df,
        use_container_width=True,
        hide_index=True,
        num_rows="dynamic",
        key="test_case_editor",
        column_config={
            "priority": st.column_config.SelectboxColumn(
                "Priority",
                options=["High", "Medium", "Low"]
            ),
            "scenario_type": st.column_config.SelectboxColumn(
                "Scenario Type",
                options=["Positive", "Negative", "Edge"]
            )
        }
    )

    st.session_state["active_cases"] = edited

    # Delete Test Cases
    id_values = (
        edited["test_case_id"].astype(str).tolist()
        if "test_case_id" in edited.columns
        else []
    )

    delete_ids = st.multiselect(
        "Choose test cases to delete",
        options=id_values
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        if st.button("🗑️ Delete Selected", use_container_width=True):

            st.session_state["active_cases"] = edited[
                ~edited["test_case_id"].astype(str).isin(delete_ids)
            ].reset_index(drop=True)

            st.rerun()

    # Save Test Cases
    with c2:

        if st.button(
            "💾 Save to History",
            type="primary",
            use_container_width=True
        ):

            try:
                records = (
                    st.session_state["active_cases"]
                    .fillna("")
                    .to_dict(orient="records")
                )

                run_id = save_test_run(
                    st.session_state["active_requirement"],
                    st.session_state.get("active_analysis", {}),
                    records
                )

                st.success(
                    f"Saved successfully! Run ID: {run_id}"
                )

            except Exception as exc:
                st.error(f"Could not save results: {exc}")

    # Export CSV
    with c3:

        csv_data = dataframe_to_csv(
            st.session_state["active_cases"]
        )

        st.download_button(
            "⬇️ Download CSV",
            data=csv_data,
            file_name="generated_test_cases.csv",
            mime="text/csv",
            use_container_width=True
        )


st.divider()

st.caption(
    "AI-generated test cases are suggestions. "
    "A human tester should review them before actual software testing."
)