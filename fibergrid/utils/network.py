import frappe
from frappe.utils import flt

def get_project_links(project, fields, network_design=None):
    filters = {
        "project" : project,
        "docstatus" : ["!=", 2],
        "status" : ["!=", "Superseded"]
    }
    if network_design:
        filters["network_design"] = network_design
    value = frappe.get_all(
        "Network Link",
        filters = filters,
        fields = fields
    )
    return value

def calculate_materials(network_design):
    links = get_project_links(
        network_design.project,
        ["name", "cable_item", "cable_length"],
        network_design=network_design.name)
    if not links:
        frappe.throw("No Network Links found")
    materials = {}
    for link in links:
        item = link.cable_item
        length = flt(link.cable_length)
        if not item or length <= 0:
            frappe.throw(f"Invalid Network Link details: {link.name}")
        materials[item] = materials.get(item, 0) + length
    
    return materials , len(links)

def validate_material_estimate(network_design):
    materials, total_links = calculate_materials(network_design)
    estimate = {}
    for row in network_design.material_estimate:
        estimate[row.item_code] = row.required_qty
    if materials != estimate:
        frappe.throw("Material Estimate does not match with calculated materials")
    if network_design.total_cable_length != sum(materials.values()):
        frappe.throw("Material Estimate total does not match with calculated materials")
    if network_design.total_network_links != total_links:
        frappe.throw("Material Estimate link count does not match with calculated links")
    if len(materials) != len(network_design.material_estimate):
        frappe.throw("Duplicate items found in Material Estimate")
    
def update_project_summary(project):
    links = get_project_links(project, ["cable_length"])
    frappe.db.set_value("Project", project, {
        "custom_total_network_nodes": frappe.db.count(
            "Network Node", {"project": project}),
        "custom_total_network_links": len(links),
        "custom_total_cable_length": sum(
            link.cable_length for link in links)
    })