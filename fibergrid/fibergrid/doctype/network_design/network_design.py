import frappe
from frappe.model.document import Document
from frappe.utils import flt
from fibergrid.utils.network import calculate_materials
from fibergrid.utils.network import validate_material_estimate
from fibergrid.utils.network import update_project_summary

class NetworkDesign(Document):
    @frappe.whitelist()
    def generate_material_estimate(self):
        self.reload()
        if self.docstatus != 0:
            frappe.throw("Material estimation is allowed only in draft")
        materials, total_links = calculate_materials(self)
        self.set("material_estimate",[])
        for item, qty in materials.items():
            self.append("material_estimate",{
                "item_code" : item,
                "required_qty" :qty,
                "uom" : frappe.get_cached_doc("Item", item).stock_uom
            })
        self.total_network_links = total_links
        self.total_cable_length = sum(materials.values())
        self.save()
        return "Material Estimate Generated Successfully"
    
    def before_submit(self):
        validate_material_estimate(self)
    def on_submit(self):
        task = frappe.get_doc("Task",self.designing_task)
        if task.project != self.project or task.subject != "Site Survey and Network Design":
            frappe.throw("Invalid designing task")
        task.status = "Completed"
        update_project_summary(self.project)
        task.save()