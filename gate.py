from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.http import request
from odoo import http
from datetime import datetime, timedelta


class MyGatePassRequests(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        rtn = super(MyGatePassRequests, self)._prepare_home_portal_values(counters)
        return rtn

    # Functon That Will Open My Payslip Tree View
    @http.route(['/my/gate_pass/requests'], type='http', website=True)
    def open_my_payslip(self, **kw):
        gate_pass_object = request.env['employee.gate_pass']
        user_name = request.env.user.name
        mr_requests = gate_pass_object.sudo().search([('employee_name.name', '=', user_name)])
        values = {
            'gate_pass_id': mr_requests or [],
            'page_name': 'mr_requests',
        }
        return request.render("User_portal.mr_requests_list_view", values)

    # Function Raise a Gate Pass Request
    @http.route(['/my/gate_pass'], type='http', methods=["POST", "GET"], auth="user", website=True)
    def raise_gate_pass_request(self, **kw):
        user_name = request.env.user.name
        employee_id = request.env['hr.employee'].sudo().search([('name', '=', user_name)])
        date_str = kw.get("from")
        values = {
            'employee_ids': employee_id or [],
            'page_name': 'gate_pass_req',
        }
        if date_str:
            time_leave = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
            time_leave -= timedelta(hours=3)
            time_leave_str = time_leave.strftime('%Y-%m-%d %H:%M:%S')
            if kw.get("hod_in") == 'yes':
                state = 'pending_hod_approval'
            else:
                state = 'pending_hr_approval'

            if request.httprequest.method == 'POST':
                item = request.env['employee.gate_pass'].create(
                    {
                        'employee_name': int(kw.get("employee_id")),
                        'time_leave': time_leave_str,
                        'is_hod_in': kw.get("hod_in"),
                        'coming_back': kw.get("coming_back"),
                        'reason_type': kw.get("purpose"),
                        'purpose': kw.get("reason"),
                        'status': state,
                    }
                )
                item.sudo().action_submit()
                success = 'Gate pass was submitted successfully'
                values['success_msg'] = success
                return request.redirect('/my/gate_pass/requests')
        return request.render("User_portal.raise_gate_pass", values)

