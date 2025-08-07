from odoo import models


class HrPayslip(models.Model):
    _inherit = 'hr.payslip'

    def _get_report_base_filename(self):
        return self.employee_id.name