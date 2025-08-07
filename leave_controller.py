from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.http import request
from odoo import http
from odoo.tools.safe_eval import datetime

class MyLeaveRequests(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        rtn = super(MyLeaveRequests, self)._prepare_home_portal_values(counters)
        return rtn

    # Function That Will Open Leave Request Tree View
    @http.route(['/my/leaves'], type='http', website=True)
    def open_my_leaves_items(self, **kw):
        leave_object = request.env['hr.leave'].sudo()
        user_name = request.env.user.name

        # Search for the employee record by name, using sudo() to bypass access restrictions
        employee_id = request.env['hr.employee'].sudo().search([('name', '=', user_name)], limit=1)

        if not employee_id:
            return request.render('http_routing.403')  # Return a 403 error if employee not found

        # Search for the leaves associated with the employee
        leaves = leave_object.search([('employee_id', '=', employee_id.id)])

        # Search for leaves pending approval
        pending_approval = request.env['hr.leave'].sudo().search([
            ('employee_id', '=', employee_id.id),
            ('state', 'not in', ['draft', 'validate'])
        ])
        image = f'/web/image/hr.employee/{employee_id.id}/image_1920' if employee_id else None
        languages = request.env['res.lang'].sudo().search([])
        allocated_employees = request.env['hr.leave.allocation'].sudo().search([
            ('employee_id', '=', employee_id.id),
            ('state', '=', 'validate')], limit=1)
        allocated_days_total = sum(allocation.number_of_days_display for allocation in allocated_employees)
        used_leaves = request.env['hr.leave'].sudo().search([
            ('employee_id', '=', employee_id.id),
            ('state', '=', 'validate')
        ])
        used_days_total = sum(used_leave.number_of_days_display for used_leave in used_leaves)
        leave_balance_value = float(allocated_days_total) - float(used_days_total)
        values = {
            'leaves': leaves or [],
            'languages': languages or [],
            'page_name': 'leave_views',
            'leave_balance_value': leave_balance_value,
            'image': image,
            'pending_approval': len(pending_approval),
        }
        return request.render("User_portal.leave_requests_list", values)

    # Function That Will Open Leave Request Form View
    @http.route(['/my/leave/<model("hr.leave"):serial_number>'], type='http', website=True)
    def open_form_view(self, serial_number, **kw):
        employee_id = serial_number.employee_id
        image = f'/web/image/hr.employee/{employee_id.id}/image_1920' if employee_id else None
        values = {
            'leave_no': serial_number,
            'page_name': 'leave_form',
            'image': image,
        }
        return request.render("User_portal.leave_requests_form", values)

    # Function to Raise a Leave Request
    @http.route(['/my/request'], type='http', methods=["POST", "GET"], auth="user", website=True)
    def raise_leave_request(self, **kw):
        user_name = request.env.user.name
        employee_id = request.env['hr.employee'].sudo().search([('name', '=', user_name)], limit=1)
        raiser = request.env['res.users'].sudo().search([('name', '=', 'Mitchell Admin')])
        employee_taking_over = request.env['hr.employee'].sudo().search([])
        leave_types = request.env['hr.leave.type'].sudo().search([])
        values = {
            'employee_ids': employee_id or [],
            'takings': employee_taking_over or [],
            'types': leave_types or [],
            'page_name': 'request_form',
        }
        allocated_employees = request.env['hr.leave.allocation'].sudo().search([
            ('employee_id', '=', employee_id.id),
            ('state', '=', 'validate')], limit=1)
        allocated_days_total = sum(allocation.number_of_days_display for allocation in allocated_employees)
        used_leaves = request.env['hr.leave'].sudo().search([
            ('employee_id', '=', employee_id.id),
            ('state', '=', 'validate')
        ])
        used_days_total = sum(used_leave.number_of_days_display for used_leave in used_leaves)
        leave_balance_value = float(allocated_days_total) - float(used_days_total)
        from_date_str = kw.get("from")
        to_date_str = kw.get("to")
        if request.httprequest.method == 'POST':
            if from_date_str and to_date_str:
                from_date = datetime.datetime.strptime(from_date_str, '%Y-%m-%d')
                to_date = datetime.datetime.strptime(to_date_str, '%Y-%m-%d')
                leave_days = (to_date - from_date).days + 1
                error_list = []
                if leave_balance_value < leave_days and allocated_employees.holiday_status_id.id == int(kw.get("leave_type")):
                    error_list.append("Sorry something wrong happened. "
                                      "Looks like you want to go for a honeymoon leave or something!!! Why are your "
                                      "days "
                                      "more than allowed??")
                if not error_list:
                    item = request.env['hr.leave'].sudo().create(
                        {
                            'state': 'confirm',
                            'holiday_status_id': int(kw.get("leave_type")),
                            'employee_id': int(kw.get("employee_id")),
                            'request_date_from': kw.get("from"),
                            'request_date_to': kw.get("to"),
                            'name': kw.get("purpose"),
                            'employee_taking_over': int(kw.get("taking_over")),
                            'serial_number': request.env['ir.sequence'].sudo().next_by_code('leave.main'),
                        }
                    )
                    item.sudo().action_confirm()
                    success = 'Leave successfully submitted, Enjoy your time off once it is fully approved'
                    values['success_msg'] = success


                    return request.redirect('/my/leaves')
                else:
                    values['error_list'] = error_list
        return request.render("User_portal.raise_leave_requests_form", values)

    @http.route(['/my/payslips'], type='http', website=True)
    def my_pay(self, **kw):
        payslip_object = request.env['hr.payslip'].sudo()
        user_name = request.env.user.name
        my_payslip = payslip_object.search([('employee_id.name', '=', user_name)])
        values = {
            'payslips': my_payslip or [],
            'page_name': 'payslip_ids',
        }
        return request.render("User_portal.payslip_list_view", values)

    # Function That Will Open Payslip Form View
    @http.route(['/my/payslip/document/<model("hr.payslip"):slip_number>'], type='http', website=True)
    def open_my_slip(self, slip_number, **kw):
        values = {
            'slip_number': slip_number,
            'page_name': 'slip_form',
        }
        return request.render("User_portal.payslip_to_print", values)

    def _get_report_base_filename(self):
        return self.id

    # Function That Will Print Payslip
    @http.route(['/my/payslip/print/<model("hr.payslip"):slip_number>'], type='http', auth="user", website=True)
    def print_my_slip(self, slip_number, **kw):
        report_ref = 'hr_payroll.report_payslip_lang'
        return self._show_report(model=slip_number, report_type='pdf', report_ref=report_ref, download=True)
