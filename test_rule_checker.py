from modules.rule_checker import check_network_issue

# Test Case 10
# PC has no network access because the interface is administratively down.

symptom = "PC has no network access"

show_output = """
show interfaces: administratively down
"""

result = check_network_issue(symptom, show_output)

print("Issue:", result["issue"])
print("OSI Layer:", result["osi_layer"])
print("Severity:", result["severity"])
print("Evidence:", result["evidence"])
print("Suggested Fix:", result["suggested_fix"])