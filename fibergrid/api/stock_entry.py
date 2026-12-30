import frappe
from fibergrid.utils.stock import best_fit_batch
from erpnext.stock.get_item_details import get_item_defaults

@frappe.whitelist(methods = ['POST'])
def issue_cable(network_link):
    link = frappe.get_doc('Network Link', network_link, for_update = True)
    project = frappe.get_doc('Project', link.project)
    existing = frappe.db.exists('Stock Entry', {
        'custom_custom_network_link': link.name,
        'docstatus' : ['in',[0,1]]
    },
    )
    if existing:
        frappe.throw('Stock Entry already exists for this Network Link')
    item = frappe.get_cached_doc('Item', link.cable_item)
    warehouse = get_item_defaults(item.name, project.company)
    warehouse = warehouse.get("default_warehouse")
    if not warehouse:
        frappe.throw("Default warehouse not configured")
    
    batch = best_fit_batch(item.name,warehouse,link.cable_length)
    if not batch:
        frappe.throw('No suitable drum available')
    frappe.db.get_value(
        'Batch',
        batch.batch_no,
        'name',
        for_update = True
    )
    reserved = frappe.db.get_value(
        'Stock Entry Detail',
        {
            'batch_no' : batch.batch_no,
            's_warehouse' : warehouse,
            'docstatus' : 0
        },
        'parent',
        for_update = True
    )
    if reserved:
        frappe.throw('Batch already allocated by another operator')
    
    doc = frappe.get_doc({
        'doctype' : 'Stock Entry',
        'stock_entry_type' : 'Material Issue',
        'company' : project.company,
        'project' : link.project,
        'custom_custom_network_link' : link.name,
        'items' : [{
            'item_code' : item.name,
            'qty' : link.cable_length,
            's_warehouse' : warehouse,
            'uom' : item.stock_uom,
            'conversion_factor' : 1,
            'stock_uom' : item.stock_uom,
            'project' : link.project,
            'use_serial_batch_fields' : 1,
            'batch_no' : batch.batch_no,
        }]
    })
    doc.insert()
    frappe.publish_realtime(
        "cable_allocated",
        {
            "network_link": link.name
        },
        doctype="Network Link",
        docname=link.name,
        after_commit=True
    )
    return doc.name