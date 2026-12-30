import frappe
def validate_design_completion(doc, method=None):
    if (doc.subject != "Site Survey and Network Design"
        or not doc.project
        or doc.status != "Completed"):
        return
    approved_design = frappe.db.exists(
        "Network Design",
        {
            "project": doc.project,
            "designing_task": doc.name,
            "docstatus": 1
        }
    )
    if not approved_design:
        frappe.throw("Network Design must be approved before completing this task")