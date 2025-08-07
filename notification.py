from odoo.addons.portal.controllers.portal import CustomerPortal
from odoo.http import request
from odoo import http
from odoo.tools.safe_eval import datetime


class MyNotifications(CustomerPortal):

    def _prepare_home_portal_values(self, counters):
        rtn = super(MyNotifications, self)._prepare_home_portal_values(counters)
        user_name = request.env.user.name
        # rtn['new_notification'] = request.env['employee.notifications'].search_count(
        #     [('employee_id.name', '=', user_name),
        #      ('state', '=', 'active')])
        return rtn

    @http.route(['/my/notification'], type='http', auth="user", website=True)
    def my_notification(self, **kw):
        notification_object = request.env['employee.notifications']
        print('This a good')
        user_name = request.env.user.name
        my_notification = notification_object.sudo().search([('employee_id.name', '=', user_name),
                                                      ('state', '=', 'active')])
        # ('employee_id.name', '=', user_name)
        values = {
            'my_notification': my_notification or [],
            'page_name': 'notification',
            'user': user_name,

        }
        return request.render("User_portal.my_notification", values)

    # @http.route(['/my'], type='json', auth="user", website=True)
    # def my_notification(self, **kw):
    #     print('I was called')
    #     notification_object = request.env['employee.notifications']
    #     user_name = request.env.user.name
    #     my_notification = notification_object.search([])
    #     # ('employee_id.name', '=', user_name)
    #     values = {
    #         'my_notification': my_notification or [],
    #         'page_name': 'notification',
    #     }
    #     return request.env['ir.ui.view']._render_template("User_portal.my_notification", values)
