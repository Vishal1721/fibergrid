
frappe.ui.form.on("Network Design", {
    setup(frm) {
    frm.set_query("designing_task", () => {
        return {
            filters: {
                project: frm.doc.project,
                subject: "Site Survey and Network Design"
            }
            };
        });
    },
    refresh(frm) {
        if (!frm.is_new() && frm.doc.docstatus === 0) {
            frm.add_custom_button("Generate Material Estimate", () => {
                if (frm.is_dirty()) {
                    frappe.msgprint("Please save the design first");
                    return;
                }
                frm.call("generate_material_estimate")
                .then((r)=> {
                    frappe.msgprint(r.message);
                    frm.reload_doc();
                });
            });
        }
    }
});
