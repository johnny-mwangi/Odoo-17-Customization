{
    "name": "User Portal",
    "version": "17.0.1.0.1",
    "license": "AGPL-3",
    "summary": "Creating Portal User to Have a Greate Experience",
    "description": "User will be accessing their records as portal users",
    "author": "John IT",
    "website": "",
    "depends": ["portal", "hr_payroll", 'sale'],
    "data": [
        "views/portal_user.xml",
        "views/payslip_view.xml",
        "views/gate_pass.xml",
        "views/notification.xml",
        "views/sale_portal_templates.xml",
    ],
    "installable": True,
}
