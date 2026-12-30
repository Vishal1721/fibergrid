frappe.ui.form.on("Network Link", {
    setup(frm) {
        frappe.realtime.on("cable_allocated", (data) => {
            if (frm.doc.name === data.network_link) {
                frm.remove_custom_button("Issue Cable");
                frappe.msgprint("Cable allocation has already been created");
            }
        });
        frm.set_query('source_node',()=> {
            return {
                filters: {
                    project: frm.doc.project
                }
            }
        })
        frm.set_query('destination_node',()=> {
            return {
                filters: {
                    project: frm.doc.project
                }
            }
        })
    },
    project(frm) {
        frm.set_value("source_node", "")
        frm.set_value("destination_node", "")
    },
    refresh(frm) {
            frm.add_custom_button('Issue Cable',()=> {
                if(frm.is_dirty()) {
                    frappe.throw("Please save the document first");
                }
                frappe.xcall('fibergrid.api.stock_entry.issue_cable',
                    { network_link: frm.doc.name }
                    ).then((r) => {
                        if(r) {
                        frappe.set_route('Form', 'Stock Entry', r)
                        }
                    })
            })
    }
});

