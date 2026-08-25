import streamlit as st
import pandas as pd 
from pathlib import Path

from modules.rule_checker import check_network_issue
from modules.ai_diagnosis import generate_ai_diagnosis
from modules.review_logger import save_review


st.set_page_config(
    page_title="NetSage AI",
    page_icon="🌐",
    layout="wide"
)


if "diagnosis" not in st.session_state:
    st.session_state.diagnosis = None

if "result" not in st.session_state:
    st.session_state.result = None

if "show_edit_review" not in st.session_state:
    st.session_state.show_edit_review = False


st.title("🌐 NetSage AI")
st.subheader("AI Troubleshooting Assistant for Cisco Packet Tracer")

st.divider()


symptom = st.text_input(
    "Describe the network problem",
    placeholder="Example: PC has no network access"
)


show_output = st.text_area(
    "Paste Cisco Packet Tracer command output",
    placeholder="Example:\nshow interfaces: administratively down",
    height=200
)


if st.button("🔍 Analyze Network Issue", use_container_width=True):

    if not symptom or not show_output:

        st.warning(
            "Please enter both the network problem and command output."
        )

    else:

        # Rule-based analysis
        result = check_network_issue(
            symptom,
            show_output
        )

        # AI diagnosis
        diagnosis = generate_ai_diagnosis(
            result,
            symptom,
            show_output
        )

        # Save results in session state
        st.session_state.result = result
        st.session_state.diagnosis = diagnosis
        st.session_state.show_edit_review = False


diagnosis = st.session_state.get("diagnosis")
result = st.session_state.get("result")


if diagnosis is not None and result is not None:

    st.divider()


    st.header("🔎 Troubleshooting Results")


    st.write(
        "**Root Cause:**",
        diagnosis.get(
            "root_cause",
            "Unknown"
        )
    )


    st.write(
        "**Confidence:**",
        diagnosis.get(
            "confidence",
            "Unknown"
        )
    )


    st.write(
        "**Evidence:**",
        diagnosis.get(
            "evidence",
            "No evidence available"
        )
    )


    st.subheader("Diagnosis Reasoning")

    st.write(
        diagnosis.get(
            "reasoning",
            "No detailed reasoning available."
        )
    )


    st.subheader("Impact")

    st.write(
        diagnosis.get(
            "impact",
            "Impact information not available."
        )
    )


    st.subheader("Recommended Next Command")

    st.code(
        diagnosis.get(
            "next_command",
            "No command available"
        )
    )


    st.subheader("Fix Steps")

    st.write(
        diagnosis.get(
            "fix_steps",
            "No fix steps available."
        )
    )


    st.write(
        "**OSI Layer:**",
        diagnosis.get(
            "osi_layer",
            "Unknown"
        )
    )


    st.divider()

    st.subheader("⚙️ Rule-Based Analysis")


    st.error(
        f"🚨 Issue: {result.get('issue', 'Unknown issue')}"
    )


    col1, col2 = st.columns(2)


    with col1:

        st.write(
            f"### OSI Layer: "
            f"{result.get('osi_layer', 'Unknown')}"
        )

        st.write(
            f"### Severity: "
            f"{result.get('severity', 'Unknown')}"
        )


    with col2:

        st.write("### Evidence:")

        st.info(
            result.get(
                "evidence",
                "No evidence available"
            )
        )


    st.write("### Suggested Fix:")

    st.success(
        result.get(
            "suggested_fix",
            "No suggested fix available"
        )
    )


    st.divider()

    st.subheader("👤 Human Review")

    st.write(
        "Review the AI diagnosis and select a decision."
    )


    col1, col2, col3 = st.columns(3)


    # ACCEPT
    with col1:

        if st.button(
            "✅ Accept Diagnosis",
            use_container_width=True
        ):

            save_review(
                case_id="manual_review",
                ai_diagnosis=diagnosis.get(
                    "root_cause",
                    "Unknown"
                ),
                decision="Accepted"
            )

            st.success(
                "Diagnosis accepted and review saved."
            )


    # EDIT
    with col2:

        if st.button(
            "✏️ Edit Diagnosis",
            use_container_width=True
        ):

            st.session_state.show_edit_review = True


    # REJECT
    with col3:

        if st.button(
            "❌ Reject Diagnosis",
            use_container_width=True
        ):

            save_review(
                case_id="manual_review",
                ai_diagnosis=diagnosis.get(
                    "root_cause",
                    "Unknown"
                ),
                decision="Rejected"
            )

            st.error(
                "Diagnosis rejected and review saved."
            )



    if st.session_state.show_edit_review:

        st.subheader("✏️ Edit AI Diagnosis")


        corrected_diagnosis = st.text_area(
            "Correct Diagnosis",
            value=diagnosis.get(
                "root_cause",
                ""
            ),
            key="corrected_diagnosis"
        )


        correction_reason = st.text_area(
            "Reason for Correction",
            key="correction_reason"
        )


        if st.button(
            "💾 Save Edited Diagnosis",
            use_container_width=True
        ):

            if (
                corrected_diagnosis.strip()
                and correction_reason.strip()
            ):

                save_review(
                    case_id="manual_review",
                    ai_diagnosis=diagnosis.get(
                        "root_cause",
                        "Unknown"
                    ),
                    decision="Edited",
                    corrected_diagnosis=corrected_diagnosis,
                    correction_reason=correction_reason
                )


                st.success(
                    "Edited diagnosis and correction saved."
                )

                st.session_state.show_edit_review = False


            else:

                st.warning(
                    "Please enter both the corrected diagnosis and reason."
                )

           

st.divider()

st.header("📊 NetSage AI Dashboard")

CASES_FILE = Path("data/cases.csv")
REVIEW_FILE = Path("data/review_log.csv")


# Load datasets safely
if CASES_FILE.exists():
    cases_data = pd.read_csv(CASES_FILE)
else:
    cases_data = pd.DataFrame()


if REVIEW_FILE.exists():
    review_data = pd.read_csv(REVIEW_FILE)
else:
    review_data = pd.DataFrame()


total_cases = len(cases_data)

if not review_data.empty and "decision" in review_data.columns:

    total_reviews = len(review_data)

    accepted = len(
        review_data[
            review_data["decision"] == "Accepted"
        ]
    )

    edited = len(
        review_data[
            review_data["decision"] == "Edited"
        ]
    )

    rejected = len(
        review_data[
            review_data["decision"] == "Rejected"
        ]
    )

else:
    total_reviews = 0
    accepted = 0
    edited = 0
    rejected = 0


# AI-Human Agreement Rate
if total_reviews > 0:
    agreement_rate = (
        accepted / total_reviews
    ) * 100
else:
    agreement_rate = 0



col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        "Total Cases",
        total_cases
    )

with col2:
    st.metric(
        "Accepted",
        accepted
    )

with col3:
    st.metric(
        "Edited",
        edited
    )

with col4:
    st.metric(
        "Rejected",
        rejected
    )

with col5:
    st.metric(
        "AI-Human Agreement",
        f"{agreement_rate:.1f}%"
    )


st.subheader("👤 Human Review Decisions")

if total_reviews > 0:

    decision_counts = (
        review_data["decision"]
        .value_counts()
    )

    st.bar_chart(decision_counts)

else:
    st.info(
        "No human review data available yet."
    )


st.subheader("🌐 Network Issue Distribution")

if not cases_data.empty:

    # Try different possible column names
    issue_column = None

    possible_columns = [
        "concept",
        "category",
        "concept_tag",
        "issue_type",
        "root_cause"
    ]

    for column in possible_columns:
        if column in cases_data.columns:
            issue_column = column
            break

    if issue_column:

        issue_counts = (
            cases_data[issue_column]
            .value_counts()
        )

        st.bar_chart(issue_counts)

    else:
        st.warning(
            "No issue category column found in cases.csv."
        )

else:
    st.info(
        "Cases dataset not found."
    )


st.subheader("🚨 Severity Distribution")

if (
    not cases_data.empty
    and "severity" in cases_data.columns
):

    severity_counts = (
        cases_data["severity"]
        .value_counts()
    )

    st.bar_chart(severity_counts)

else:
    st.info(
        "No severity data available."
    )


st.subheader("📜 Recent Human Reviews")

if not review_data.empty:

    st.dataframe(
        review_data,
        use_container_width=True
    )

else:
    st.info(
        "No review history available yet."
    )   


st.divider()

st.header("🤖 AI Diagnosis Evaluation")

evaluation_file = "data/ai_diagnosis_results.csv"

try:
    evaluation_data = pd.read_csv(evaluation_file)

    # Convert match columns safely to boolean values
    diagnosis_match = (
        evaluation_data["diagnosis_match"]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin(["true", "1", "yes","correct"])
    )

    osi_match = (
        evaluation_data["osi_match"]
        .astype(str)
        .str.strip()
        .str.lower()
        .isin(["true", "1", "yes", "correct"])
    )

    total_tested = len(evaluation_data)
    correct_diagnoses = diagnosis_match.sum()
    correct_osi = osi_match.sum()

    diagnosis_accuracy = (
        correct_diagnoses / total_tested * 100
        if total_tested > 0 else 0
    )

    osi_accuracy = (
        correct_osi / total_tested * 100
        if total_tested > 0 else 0
    )

    # Metrics
    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Cases Tested", total_tested)
    col2.metric("Correct Diagnoses", correct_diagnoses)
    col3.metric("Diagnosis Accuracy", f"{diagnosis_accuracy:.2f}%")
    col4.metric("OSI Layer Accuracy", f"{osi_accuracy:.2f}%")

    # Diagnosis comparison chart
    st.subheader("📊 AI Diagnosis vs Expected Fault")

    comparison_counts = pd.DataFrame({
        "Result": ["Correct", "Incorrect"],
        "Cases": [
            int(correct_diagnoses),
            int(total_tested - correct_diagnoses)
        ]
    }).set_index("Result")

    st.bar_chart(comparison_counts)

    # OSI layer comparison
    st.subheader("🌐 OSI Layer Prediction Results")

    osi_counts = pd.DataFrame({
        "Result": ["Correct", "Incorrect"],
        "Cases": [
            int(correct_osi),
            int(total_tested - correct_osi)
        ]
    }).set_index("Result")

    st.bar_chart(osi_counts)

    # Confidence distribution
    if "confidence" in evaluation_data.columns:
        st.subheader("🎯 AI Confidence Distribution")

        confidence_counts = (
            evaluation_data["confidence"]
            .value_counts()
        )

        st.bar_chart(confidence_counts)

    # Full comparison table
    st.subheader("📋 Detailed AI Diagnosis Comparison")

    display_columns = [
        "case_id",
        "symptom",
        "expected_fault",
        "ai_diagnosis",
        "diagnosis_match",
        "expected_osi_layer",
        "ai_osi_layer",
        "osi_match",
        "confidence",
        "evidence",
        "next_command",
        "fix_steps"
    ]

    available_columns = [
        column for column in display_columns
        if column in evaluation_data.columns
    ]

    st.dataframe(
        evaluation_data[available_columns],
        use_container_width=True
    )

    # Incorrect cases
    incorrect_cases = evaluation_data[
        ~(diagnosis_match & osi_match)
    ]

    st.subheader("⚠️ Cases Requiring Review")

    if incorrect_cases.empty:
        st.success(
            "All evaluated cases matched the expected diagnosis "
            "and OSI layer."
        )
    else:
        st.warning(
            f"{len(incorrect_cases)} case(s) require review."
        )

        review_columns = [
            column for column in available_columns
            if column in incorrect_cases.columns
        ]

        st.dataframe(
            incorrect_cases[review_columns],
            use_container_width=True
        )

except FileNotFoundError:
    st.warning(
        "AI diagnosis evaluation results file not found. "
        "Run test_dataset.py first."
    )

except Exception as e:
    st.error(f"Unable to load AI evaluation results: {e}")
