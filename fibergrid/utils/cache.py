import frappe

def refresh_doc_cache(doc,method=None):
    frappe.enqueue(
        "fibergrid.utils.cache.set_item_cache",
        doctype = doc.doctype,
        name = doc.name,
        enqueue_after_commit = True
    )

def set_item_cache(doctype, name):
    frappe.get_cached_doc(doctype, name)