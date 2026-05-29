import streamlit as st
import pandas as pd
import streamlit.components.v1 as components

from services.jira_service import get_jira_issue
from services.llm_service import generate_test_cases
from services.parser_service import parse_llm_response

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="AI Jira Test Case Generator",
    layout="wide"
)

# =====================================================
# CSS
# =====================================================

st.markdown("""
<style>

/* Background */
.stApp {
    background: linear-gradient(
        135deg,
        #f5f7ff 0%,
        #eef4ff 50%,
        #f8f5ff 100%
    );
}

/* Main Container */
.block-container {
    padding-top: 2rem;
    padding-left: 3rem;
    padding-right: 3rem;
}

/* Title */
h1 {
    font-size: 52px !important;
    font-weight: 800 !important;
    color: #111827;
    margin-bottom: 25px;
}

/* Input */
.stTextInput input {
    border-radius: 14px !important;
    border: 1px solid #c7d2fe !important;
    padding: 12px !important;
    background: white !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(
        90deg,
        #2563eb,
        #7c3aed
    ) !important;

    color: white !important;

    border: none !important;

    border-radius: 12px !important;

    font-weight: 700 !important;

    padding: 10px 18px !important;

    box-shadow: 0 6px 18px rgba(124,58,237,0.25);
}

/* Tabs */
.stTabs [data-baseweb="tab"] {
    font-weight: 700;
    font-size: 15px;
    border-radius: 10px;
}

/* Active Tab */
.stTabs [aria-selected="true"] {
    background: linear-gradient(
        90deg,
        #2563eb,
        #7c3aed
    ) !important;

    color: white !important;
}

/* Success Box */
.stAlert {
    border-radius: 14px;
}

/* Table */
.stDataFrame {
    border-radius: 16px;
    overflow: hidden;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# TITLE
# =====================================================

st.title("AI Jira Test Case Generator")

# =====================================================
# INPUT
# =====================================================

jira_id = st.text_input(
    "Enter Jira Ticket ID",
    placeholder="Example: XSM-45372"
)

if st.button("Fetch Jira Ticket"):

    with st.spinner("Fetching Jira Ticket..."):

        issue = get_jira_issue(jira_id)

        st.session_state["issue"] = issue

        if "testcases" in st.session_state:
            del st.session_state["testcases"]

# =====================================================
# SHOW ISSUE
# =====================================================

if "issue" in st.session_state:

    issue = st.session_state["issue"]

    if "error" in issue:

        st.error(issue["error"])

    else:

        st.success("Jira Ticket Loaded Successfully")

        # =====================================================
        # SUMMARY + BUTTON
        # =====================================================

        left, right = st.columns([9, 1])

        with left:

            st.subheader("Summary")

            st.write(issue["summary"])

        with right:

            st.write("")
            st.write("")

            generate = st.button(
                "Generate Test Cases",
                use_container_width=True
            )
        # =====================================================
        # GENERATE TEST CASES
        # =====================================================

        if generate:

            with st.spinner("Generating AI Test Cases..."):

                response = generate_test_cases(
                    issue["summary"],
                    issue["description"]
                )

                parsed = parse_llm_response(response)

                st.session_state["testcases"] = parsed.get(
                    "test_cases",
                    []
                )

                # Programmatically switch to the "Generated Test Cases" tab
                # by finding and clicking the tab element in the parent document.
                components.html(
                    """
                    <script>
                    try {
                      const tabs = window.parent.document.querySelectorAll('[data-baseweb="tab"]');
                      for (const t of tabs) {
                        if (t.innerText && t.innerText.trim() === "Generated Test Cases") {
                          t.click();
                          break;
                        }
                      }
                    } catch (e) {
                      console.log(e);
                    }
                    </script>
                    """,
                    height=0,
                )

        # =====================================================
        # TABS
        # =====================================================

        tab1, tab2 = st.tabs([
            "Jira Description",
            "Generated Test Cases"
        ])

        # =====================================================
        # DESCRIPTION TAB
        # =====================================================

        with tab1:

            st.markdown(
                f"""
                <div style="
                    background: white;
                    padding: 25px;
                    border-radius: 18px;
                    min-height: 350px;
                    box-shadow: 0 4px 14px rgba(0,0,0,0.06);
                    color: #111827;
                    line-height: 1.7;
                    overflow-y: auto;
                ">
                {issue["description"].replace("\\n", "<br>")}
                </div>
                """,
                unsafe_allow_html=True
            )

        # =====================================================
        # TEST CASE TAB
        # =====================================================

        with tab2:

            if "testcases" in st.session_state:

                test_cases = st.session_state["testcases"]

                rows = []

                for index, tc in enumerate(
                    test_cases,
                    start=1
                ):

                    rows.append({

                        "TC ID": f"TC_{index}",

                        "Title": tc.get(
                            "title",
                            ""
                        ),

                        "Description": tc.get(
                            "description",
                            ""
                        ),

                        "Preconditions": tc.get(
                            "preconditions",
                            ""
                        ),

                        "Steps": "\n".join(
                            tc.get("steps", [])
                        ),

                        "Expected Result": tc.get(
                            "expected_result",
                            ""
                        ),

                        "Priority": tc.get(
                            "priority",
                            ""
                        )
                    })

                df = pd.DataFrame(rows)

                st.dataframe(
                    df,
                    use_container_width=True,
                    height=450
                )

                # =====================================================
                # DOWNLOAD EXCEL
                # =====================================================

                excel_file = "generated_test_cases.xlsx"

                df.to_excel(
                    excel_file,
                    index=False
                )

                with open(excel_file, "rb") as file:

                    st.download_button(
                        label="Download Excel",
                        data=file,
                        file_name="generated_test_cases.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )

            else:

                st.info(
                    "Click on 'Generate Test Cases' to generate AI-powered test cases."
                )