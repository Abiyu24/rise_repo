from odoo import models, fields,api,_
from datetime import datetime, timedelta

class letterOfCredit(models.Model):
    _name = 'letter.of.credit'
    _description = 'Letter of Credit Details'

    name = fields.Char(string="Title")
    sale_order_id = fields.Many2one('sale.order', string="Sale Order")

    reference = fields.Char(string='Reference', required=True, copy=False, readonly=True,
                                  default=lambda self: _("New"))
    employee_id = fields.Many2one('hr.employee', string='LC Created by')
    lc_number = fields.Char(string="LC Number", required="True", default="lc sample")
    bank_reference = fields.Char(string="Germany Bank Reference")
    lc_opening_company = fields.Many2one('res.partner', string="LC Opening Company/Customer")
    lc_opening_bank = fields.Char(string="LC Opening Bank with Location")
    date_of_issue = fields.Date(string="Latest Date Of Shipment")
    date_expiry = fields.Date(string="Date and Place of Expiry")
    beneficiary = fields.Many2one('res.partner', string="Beneficiary")
    currency_code = fields.Many2one('res.currency', string="Currency Code")
    amount = fields.Float(string="Amount")
    port_of_loading = fields.Char(string="Port of Loading")
    port_of_discharge = fields.Char(string="Port of Discharge/Destination")
    latest_shipment_date = fields.Date(string="Latest Date of Shipment")
    sale_order_count = fields.Integer(string="Sale Order Count")

    # Document Attachments and Flags
    commercial_invoice_attachement = fields.Many2many(
        'ir.attachment', 
        'letter_of_credit_commercial_invoice_rel',  # Custom relation table for commercial invoice
        'letter_of_credit_id', 
        'attachment_id', 
        string='Original Commercial Invoice'
    )
    show_original_commercial = fields.Boolean(string="Included", default=False)

    packing_list_attachement = fields.Many2many(
        'ir.attachment', 
        'letter_of_credit_packing_list_rel',  # Custom relation table for packing list
        'letter_of_credit_id', 
        'attachment_id', 
        string='Packing List'
    )
    show_packing_list = fields.Boolean(string="Included", default=False)

    certificate_of_origin_attachement = fields.Many2many(
        'ir.attachment', 
        'letter_of_credit_certificate_of_origin_rel',  # Custom relation table for certificate of origin
        'letter_of_credit_id', 
        'attachment_id', 
        string='Certificate of Origin'
    )
    show_certificate_of_origin = fields.Boolean(string="Included", default=False)

    airway_bill_attachement = fields.Many2many(
        'ir.attachment', 
        'letter_of_credit_airway_bill_rel',  # Custom relation table for airway bill
        'letter_of_credit_id', 
        'attachment_id', 
        string='Airway Bill'
    )
    show_airway_bill = fields.Boolean(string="Included", default=False)

    beneficiary_ofconfirmation_attachement = fields.Many2many(
        'ir.attachment',
        'letter_of_credit_beneficiary_confirmation_rel',
        'letter_of_credit_id',
        'attachment_id',
        string='Beneficiary Confirmation'
    )
    show_beneficiary_confirmation = fields.Boolean(string="Included", default=False)

    # States
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('done', 'Done'),
    ], string='Status', readonly=True, default='draft')


    @api.onchange('commercial_invoice_attachement')
    def _onchange_commercial_invoice(self):
        if self.commercial_invoice_attachement:
            self.show_original_commercial = True

    @api.onchange('packing_list_attachement')
    def _onchange_packing_list(self):
        if self.packing_list_attachement:
            self.show_packing_list = True

    @api.onchange('certificate_of_origin_attachement')
    def _onchange_certificate_of_origin(self):
        if self.certificate_of_origin_attachement:
            self.show_certificate_of_origin = True

    @api.onchange('airway_bill_attachement')
    def _onchange_airway_bill(self):
        if self.airway_bill_attachement:
            self.show_airway_bill = True

    @api.onchange('beneficiary_ofconfirmation_attachement')
    def _onchange_beneficiary_confirmation(self):
        if self.beneficiary_ofconfirmation_attachement:
            self.show_beneficiary_confirmation = True

    def action_submit(self):
        self.write({'state': 'submitted'})

    def action_done(self):
        self.write({'state': 'done'})
        
        
    @api.model
    def create(self, vals):
        if vals.get('reference', _('New')) == _('New'):
            vals['reference'] = self.env['ir.sequence'].next_by_code('letter.of.credit') or _('New')
        return super(letterOfCredit, self).create(vals)


    def action_view_sale_order(self):
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': _('Sale Order'),
            'res_model': 'sale.order',
            'view_mode': 'form',
            'res_id': self.sale_order_id.id,
            'target': 'current',
        }
        
        
        
    @api.model
    def _send_lc_expiry_date_email(self):
        today = fields.Date.today()

        deadline_date = today + timedelta(days=14)

        evaluations = self.search([
            ('date_expiry', '<=', deadline_date),
            ('date_expiry', '>=', today)
        ])

        template = self.env.ref('custom_sales.email_template_lc_expire_date_end')
        for evaluation in evaluations:
            
            email_to = 'tammetena123@gmail.com'            
            template.send_mail(evaluation.id, force_send=True, email_values={'email_to': email_to})
                
    @api.model
    def _send_lc_issue_date_email(self):
        today = fields.Date.today()

        deadline_date = today + timedelta(days=14)

        evaluations = self.search([
            ('latest_shipment_date', '<=', deadline_date),
            ('latest_shipment_date', '>=', today)
        ])

        template = self.env.ref('custom_sales.email_template_lc_issue_date_end')
        for evaluation in evaluations:
            
            email_to = 'tammetena123@gmail.com'            
            template.send_mail(evaluation.id, force_send=True, email_values={'email_to': email_to})
