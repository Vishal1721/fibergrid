import frappe
from erpnext.stock.doctype.batch.batch import get_batch_qty


def best_fit_batch(item_code, warehouse, required_qty):
    batches = get_batch_qty(
        item_code = item_code,
        warehouse = warehouse
    )
    best_batch = None
    for batch in batches:
        if batch.qty >= required_qty:
            if best_batch is None or batch.qty < best_batch.qty:
                best_batch = batch
    
    return best_batch