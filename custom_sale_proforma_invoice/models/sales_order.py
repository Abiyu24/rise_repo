from odoo import models, fields, api, _ 
from odoo.exceptions import UserError

try:
    from num2words import num2words
except ImportError:
    _logger.warning("The num2words python library is not installed, amount-to-text features won't be fully available.")
    num2words = None

class SaleOrder(models.Model):
    _inherit = 'sale.order'


    country_origin_id = fields.Many2one('res.country', string="Country of Origin")
    country_destination_id = fields.Many2one('res.country', string="Country of Destination")
    supplier_id = fields.Many2one('res.partner', string="Supplier")
    
    incoterm_id = fields.Many2one('sale.incoterm', string="Incoterm")
    transport_type = fields.Selection(related='incoterm_id.transport_type', string="Transport Type", readonly=True)
    shipping_instruction = fields.Char(string="Shipping Instruction")
    location_destination = fields.Char(string="Port of Destination")
    
    location_loading = fields.Char(string="Port of Loading")
    delivery_date_range  = fields.Many2one('delivery.range', string="Delivery")
    manufacturer = fields.Char( string="Manufacturer")
    
    purchase_order_number_of_customer = fields.Char(string="Po. No.", copy=False,index='trigram',)
    lc_requiers = fields.Boolean(string="Sales Order requiers Letter of Credit", default=True)

    applicant_tin_no = fields.Char(string="Applicant TIN No.")
    lc_no = fields.Char(string="L/C No.")
    import_permit_no = fields.Char(string="Import Permit No.")
    port_of_discharge = fields.Char(string="Port of Discharge", compute="_compute_port_of_discharge", store=True)
    lc_requiers = fields.Boolean(string="LC Requires", default=False)
    lc_created = fields.Boolean(string="LC Created", default=False)
    lc_details_id = fields.Many2one('letter.of.credit', string="LC Details")
    customer_date_order = fields.Date(string="Customer Date order")
    packing_list = fields.Html(string="Paste here your packing list Table")
    po_box_id = fields.Char(related='partner_id.po_box', string='PO Box', readonly=True)
    supplier_po_box = fields.Char(related='supplier_id.po_box', string='Supplier PO Box', readonly=True)
    payment_term = fields.Selection([
        ('cad', 'CAD'),
        ('lc', 'LC'),
        ('tt', 'TT'),
        ('franco', 'FRANCO'),
    ], string='Payment Term', tracking=True, default="lc")

    order_date_only = fields.Date(string="Order Date (Only)", compute='_compute_order_date_only', store=True)

    show_uom_on_invoice = fields.Boolean(
        string="Show UOM on Invoice",
        compute='_compute_show_uom_on_invoice',
        help="Determine whether to show unit of measure on invoice reports"
    )

    def _compute_show_uom_on_invoice(self):
        for order in self:
            # Set your logic here - example: always show UOM
            order.show_uom_on_invoice = True

    def _compute_order_date_only(self):
        for order in self:
            order.order_date_only = order.date_order.date() if order.date_order else False
            
    
    
    
    
    

    @api.depends('amount_total')
    def _compute_amount_in_words(self):
        for order in self:
            order.amount_in_words = num2words(order.amount_total, lang='en').capitalize()

    amount_in_words = fields.Char(string="Amount in Words", compute="_compute_amount_in_words")



    state = fields.Selection(selection_add=[
        ('draft', 'Proforma Invoice'),
        ('sent', 'Proforma Invoice Sent'),
    ], ondelete={
        'draft': 'set default',
        'sent': 'set default',})
    name = fields.Char(string="Sales Order Reference",required=True, copy=False, readonly=True,index='trigram',default=lambda self: _('New'),
    )
 
    proforma_invoice_name = fields.Char(
        string="Proforma Invoice Reference",
        required=True, copy=False,
        index='trigram',
        default=lambda self: _('New'),
    )

   
    bank_id = fields.Many2one('res.bank', string="Bank Name")
    bic = fields.Char(string="SWIFT Code", related='bank_id.bic', readonly=True)
    bank_account_ids = fields.Many2many('res.partner.bank', string="Bank Accounts",domain="[('bank_id', '=', bank_id)]")  
    
    custom_count = fields.Float(string="Count")
    lc_created = fields.Boolean(string="LC Created", default=False)
    lc_details_id = fields.Many2one('letter.of.credit', string="LC Details")
    hs_code = fields.Char(string="HS Code", compute="_compute_hs_code", store=True)
    manufacturer_id = fields.Many2one('res.partner', string="Manufacturer", compute="_compute_manufacturer", store=True)

    @api.depends('order_line.product_id')
    def _compute_hs_code(self):
        """Fetch HS code from the first product in the order lines"""
        for order in self:
            first_product = order.order_line[0].product_id if order.order_line else None
            if first_product and first_product.hs_code:
                order.hs_code = first_product.hs_code
            else:
                order.hs_code = ''

    @api.depends('order_line.product_id')
    def _compute_manufacturer(self):
        """Fetch Manufacturer from the first product in the order lines"""
        for order in self:
            first_product = order.order_line[0].product_id if order.order_line else None
            if first_product and first_product.manufacturer_id:
                order.manufacturer_id = first_product.manufacturer_id
            else:
                order.manufacturer_id = None


    def return_list(self):
        if self.lc_details_id:
            return {
                'type': 'ir.actions.act_window',
                'name': 'LC Details',
                'view_mode': 'form',
                'res_model': 'letter.of.credit',
                'res_id': self.lc_details_id.id,
                'view_id': self.env.ref('custom_sale_proforma_invoice.view_lc_details_forms').id,
                'target': 'current',  # Open in the current tab/window
            }
        return {}

    def custom_create_function(self):
        for rec in self:
            if not rec.lc_created:
                lc_details = self.env['letter.of.credit'].create({
                    'name': 'LC for Order %s' % rec.name,
                    'sale_order_id': rec.id,
                    # 'custom_count': rec.custom_count,
                })
                rec.lc_details_id = lc_details.id
                rec.lc_created = True
                rec.custom_count = 1  # Set count to 1 to indicate LC creation

    @api.onchange('bank_id')
    def _onchange_bank_id(self):
        
        if not self.bank_id:
            self.bic = False
            self.bank_account_ids = False

    def naming_proforma(self, caller):
        print("caller",caller)
        for rec in self:
            if rec.state == 'sent' and rec.proforma_invoice_name == _('New'):
                rec.proforma_invoice_name = rec.env['ir.sequence'].next_by_code('sale.proforma.invoice') or _('New')
            elif  rec.proforma_invoice_name ==  _('New') and caller == "from email action":
                rec.proforma_invoice_name = rec.env['ir.sequence'].next_by_code('sale.proforma.invoice') or _('New')
            elif rec.state not in ['draft', 'sent'] and rec.name == _('New'):
                rec.name = rec.env['ir.sequence'].next_by_code('sale.order') or _('New')
        



    
    @api.onchange('state')
    def _onchange_state(self):
        self.naming_proforma("from state change")
            

    def action_confirm(self):
        for order in self:
            if order.name == _('New'):
                order.name = self.env['ir.sequence'].next_by_code('sale.order') or _('New')
        return super(SaleOrder, self).action_confirm()

    @api.depends('incoterm_id')
    def _compute_port_of_discharge(self):
        for order in self:
            if order.incoterm_id.transport_type == 'sea':
                order.port_of_discharge = order.lc_details_id.port_of_discharge or "Port of discharge"
            else:
                order.port_of_discharge = False

    # Override action_confirm to handle LC validation and creation
    def action_confirm(self):
        for order in self:
            # If LC is required, check for LC details
            
            if order.lc_requiers and not order.lc_details_id:
                raise UserError(_("LC is required for this sales order. Please create the LC before confirming the order."))

            # Fetch the LC number from the LC details
            if order.lc_details_id:
                order.lc_no = order.lc_details_id.lc_number

        # Call the original confirm method
        return super(SaleOrder, self).action_confirm()

   

    def action_quotation_send(self):
        """ Override the default behavior to load the custom email template when sending a quotation. """
        self.ensure_one()
        self.naming_proforma("from email action")

        # Fetch your custom email template (replace 'your_module.custom_sale_order_email_template' with your actual template XML ID)
        custom_template = self.env.ref('custom_sale_proforma_invoice.custom_proforma_invoice_email_template')

        # If the template is found, set it as the default template
        template_id = custom_template.id if custom_template else False

        # Prepare the context with the custom email template
        ctx = {
            'default_model': 'sale.order',
            'default_res_id': self.id,
            'default_use_template': bool(template_id),
            'default_template_id': template_id,  # Set the custom template by default
            'default_composition_mode': 'comment',
            'mark_so_as_sent': True,
            'force_email': True
        }

        # Open the email composer with your custom template
        return {
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'mail.compose.message',
            'view_id': self.env.ref('mail.email_compose_message_wizard_form').id,
            'target': 'new',
            'context': ctx,
        }