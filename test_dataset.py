import pandas as pd

from modules.rule_checker import check_network_issue
from modules.ai_diagnosis import generate_ai_diagnosis


# ==========================================
# LOAD DATASET
# ==========================================

cases = pd.read_csv("data/cases.csv")

print("Dataset loaded successfully!")
print("Total number of cases:", len(cases))


# ==========================================
# STORE EVALUATION RESULTS
# ==========================================

results = []


# ==========================================
# TEST EVERY CASE
# ==========================================

for _, row in cases.iterrows():

    case_id = row["case_id"]
    symptom = str(row["symptom"])
    show_output = str(row["show_output"])

    expected_fault = str(row["expected_fault"])
    expected_osi_layer = str(row["osi_layer"])


    # Step 1: Rule-based analysis
    rule_result = check_network_issue(
        symptom,
        show_output
    )


    # Step 2: Generate diagnosis
    diagnosis = generate_ai_diagnosis(
        rule_result,
        symptom,
        show_output
    )


    # ==========================================
    # COMPARE WITH EXPECTED FAULT
    # ==========================================

    ai_diagnosis = str(
        diagnosis.get("root_cause", "Unknown")
    )

    ai_osi_layer = str(
        diagnosis.get("osi_layer", "Unknown")
    )


    # Exact comparison after converting to lowercase
    if ai_diagnosis.strip().lower() == expected_fault.strip().lower():
        diagnosis_match = "Correct"
    else:
        diagnosis_match = "Incorrect"


    # Compare OSI layer
    if ai_osi_layer.strip().lower() == expected_osi_layer.strip().lower():
        osi_match = "Correct"
    else:
        osi_match = "Incorrect"


    # ==========================================
    # SAVE RESULT FOR THIS CASE
    # ==========================================

    results.append({

        "case_id": case_id,

        "symptom": symptom,

        "expected_fault": expected_fault,

        "ai_diagnosis": ai_diagnosis,

        "diagnosis_match": diagnosis_match,

        "expected_osi_layer": expected_osi_layer,

        "ai_osi_layer": ai_osi_layer,

        "osi_match": osi_match,

        "confidence": diagnosis.get(
            "confidence",
            "Unknown"
        ),

        "evidence": diagnosis.get(
            "evidence",
            "No evidence"
        ),

        "next_command": diagnosis.get(
            "next_command",
            "No command"
        ),

        "fix_steps": diagnosis.get(
            "fix_steps",
            "No fix steps"
        )
    })


# ==========================================
# CREATE RESULTS DATAFRAME
# ==========================================

results_df = pd.DataFrame(results)


# ==========================================
# SAVE RESULTS
# ==========================================

results_df.to_csv(
    "data/ai_diagnosis_results.csv",
    index=False
)


# ==========================================
# CALCULATE ACCURACY
# ==========================================

correct_diagnoses = len(
    results_df[
        results_df["diagnosis_match"] == "Correct"
    ]
)

total_cases = len(results_df)

accuracy = (
    correct_diagnoses / total_cases
) * 100


correct_osi = len(
    results_df[
        results_df["osi_match"] == "Correct"
    ]
)

osi_accuracy = (
    correct_osi / total_cases
) * 100


# ==========================================
# PRINT FINAL RESULTS
# ==========================================

print("\n==============================")
print("NETSAGE AI EVALUATION RESULTS")
print("==============================")

print("Total Cases Tested:", total_cases)

print(
    "Correct Diagnoses:",
    correct_diagnoses
)

print(
    "Diagnosis Accuracy:",
    f"{accuracy:.2f}%"
)

print(
    "Correct OSI Layer Predictions:",
    correct_osi
)

print(
    "OSI Layer Accuracy:",
    f"{osi_accuracy:.2f}%"
)

print(
    "\nResults saved successfully to:"
)

print(
    "data/ai_diagnosis_results.csv"
)