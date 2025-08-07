from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.http import request
from odoo import http


class MyPayslip(CustomerPortal):
    # Functon That Will Open My Payslip Tree View
    @http.route(['/my/payslips'], type='http', website=True)
    def open_my_payslip(self, **kw):
        print('Calling the function')
        payslip_object = request.env['hr.payslip']
        user_name = request.env.user.name
        my_payslip = payslip_object.sudo().search([('employee_id.name', '=', user_name)])
        values = {
            'payslips': my_payslip or [],
            'page_name': 'payslip_ids',
        }
        print('so far so good')
        return request.render("User_portal.slips_view", values)
