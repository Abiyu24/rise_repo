from odoo import models, fields, api, _
from math import ceil
import re
from odoo.exceptions import ValidationError
from odoo.exceptions import UserError


class AccountMove(models.Model):
    _inherit = "account.move"

    order_sales_id = fields.Many2one('sale.order', string="Order From", compute='_compute_order_from')
    lc_number = fields.Char(string="LC Number")
    place_delivery = fields.Char(string="Place of Delivery")

    @api.depends('invoice_origin')
    def _compute_order_from(self):
        for record in self:
            recs = self.env['sale.order'].search([('name', '=', record.invoice_origin)])
            if recs:
                record.order_sales_id = recs[0].id


class ResPartner(models.Model):
    _inherit = "res.partner"

    contact_person = fields.Char('Contact Person')


class RaiseProductPackaging(models.Model):
    _name = "raise.product.packaging"
    _description = "Product Packaging"

    name = fields.Char(string="Container")
    max_kg = fields.Float(string="Maximum Kilogram")
    volume = fields.Float(string="Volume")
    max_volume = fields.Float(string="Max.Volume")
    safe_volume = fields.Float(string="Safe Volume")


class RaiseProduct(models.Model):
    _inherit = "product.template"

    add_packaging = fields.Boolean(string="Add Packaging")
    height = fields.Float(string="Height")
    weight = fields.Float(string="Weight in KG")
    length = fields.Float(string="Length")
    width = fields.Float(string="Width")
    hs_code = fields.Char(string="HS Code")
    volume = fields.Float(string="Volume", compute="_compute_volume", readonly=True)
    max_quantity = fields.Float(string="Max Quantity")
    field_name_ids = fields.One2many('product.packaging', 'product_id', string='Packaging')
    manufacturer = fields.Many2one(comodel_name="rise.manufacturer", string="Manufacturer")

    @api.depends('height', 'width', 'length')
    def _compute_volume(self):
        for record in self:
            record.volume = record.height * record.width * record.length


class RaiseProductPackaging(models.Model):
    _inherit = 'product.packaging'
    _rec_name = 'description'

    name = fields.Char(string="Packaging name")
    height = fields.Float(string="Height")
    weight = fields.Float(string="Weight in KG")
    length = fields.Float(string="Length")
    width = fields.Float(string="Width")
    hs_code = fields.Char(string="HS Code")
    volume = fields.Float(string="Volume", compute="_compute_volume", readonly=True)
    max_quantity = fields.Float(string="Max Quantity")
    description = fields.Char(string="Package", compute="_compute_description")
    product_id = fields.Many2one(
        string='Product',
        comodel_name='product.template',
        ondelete='restrict',
    )

    @api.depends('height', 'width', 'length')
    def _compute_volume(self):
        for record in self:
            record.volume = record.height * record.width * record.length

    def _compute_description(self):
        for record in self:
            record.description = f"{record.name or ''}  {record.product_id.name or ''}  : {record.volume}"


class RaisePurchase(models.Model):
    _inherit = "purchase.order"

    container = fields.Many2one(comodel_name="raise.product.packaging")
    safe_volume = fields.Float(related='container.safe_volume', string="Safe Volume")
    max_volume = fields.Float(related='container.max_volume', string="Maximum Volume")
    remaining_volume = fields.Float(compute="_compute_total_remaining", string="Remaining Volume")
    total_volume = fields.Float(compute="_compute_total_remaining", string="Total Volume")
    country_orgin = fields.Many2one(comodel_name="res.country", string="Country of Origin")
    country_destination = fields.Many2one(comodel_name="res.country", string="Country of Destination")
    custom_payment_term = fields.Many2one(comodel_name="raise.payment.term", string="Payment Term")
    incoterm_id = fields.Many2one(comodel_name="raise.incoterm", string="Incoterm")

    @api.depends('max_volume', 'order_line.total_volume')
    def _compute_total_remaining(self):
        for record in self:
            volume = 0
            for record_order in record.order_line:
                volume += record_order.total_volume
            record.total_volume = volume
            record.remaining_volume = record.max_volume - record.total_volume


class RaisePurchaseLine(models.Model):
    _inherit = "purchase.order.line"

    volume = fields.Float(string="Volume", related='product_id.volume')
    height = fields.Float(string="Height", related='product_id.height')
    weight = fields.Float(string="Weight", related='product_id.weight')
    length = fields.Float(string="Length", related='product_id.length')
    max_quantity = fields.Float(string="Max Quantity", related='product_id.max_quantity')
    remaining_quantity = fields.Float(string="Remaining Quantity", compute="_calculate_remaining")
    total_volume = fields.Float(string="T.CBM", compute="_calculate_remaining")

    @api.depends('max_quantity', 'product_qty', 'volume')
    def _calculate_remaining(self):
        for record in self:
            if record.max_quantity > 0:
                quantity_ratio = int(record.product_qty / record.max_quantity)
                remaining_quantity = record.max_quantity - (record.product_qty % record.max_quantity) if record.product_qty > record.max_quantity else record.max_quantity - record.product_qty
                total_volume = (quantity_ratio + 1) * record.volume if remaining_quantity > 0 else quantity_ratio * record.volume
            else:
                remaining_quantity = 0
                total_volume = 0
            record.remaining_quantity = remaining_quantity
            record.total_volume = total_volume


class RaisePaymentTerm(models.Model):
    _name = "raise.payment.term"
    _description = "Payment Term"

    name = fields.Char(string="Payment Term")
    code = fields.Char(string="Payment Term Code")


class RaiseIncoterm(models.Model):
    _name = "raise.incoterm"
    _description = "Incoterm"

    name = fields.Char(string="Incoterm")
    code = fields.Char(string="Incoterm Code")


class RiseManufacturer(models.Model):
    _name = "rise.manufacturer"
    _description = "Manufacturer"

    name = fields.Char(string="Manufacturer", required=True)
    city = fields.Char(string="City")
    sub_city = fields.Char(string="Sub City")
    street = fields.Char(string="Street")
    state = fields.Char(string="State")
    phone = fields.Char(string="Phone")
    email = fields.Char(string="Email")

    @api.constrains('email')
    def _check_email(self):
        for record in self:
            if record.email and not re.match(r"[^@]+@[^@]+\.[^@]+", record.email):
                raise ValidationError("Invalid email format.")


class RisePort(models.Model):
    _name = "rise.port"
    _description = "Port"

    name = fields.Char(string="Port")
    code = fields.Char(string="Port Code")


class RaiseSale(models.Model):
    _inherit = "sale.order"

    container = fields.Many2one(comodel_name="raise.product.packaging", string="Box")
    benfi_bank = fields.Many2one(comodel_name="res.bank", string="Beneficiary Bank")
    safe_volume = fields.Float(related='container.safe_volume', string="Safe Volume")
    max_volume = fields.Float(related='container.max_volume', string="Maximum Volume")
    remaining_volume = fields.Float(compute="_compute_total_remaining", string="Remaining Volume")
    total_volume = fields.Float(compute="_compute_total_remaining", string="T.CBM")
    num_container = fields.Integer(string="Number of Boxes")
    port_discharge = fields.Many2many(comodel_name="rise.port", string="Port of Discharge")
    mode_shipment = fields.Char(compute='_compute_mode_shipment', string="Mode of Shipment")
    hs_code = fields.Char(string="HS Code")
    country_orgin = fields.Many2one(comodel_name="res.country", string="Country of Origin")
    country_destination = fields.Many2one(comodel_name="res.country", string="Country of Destination")
    custom_payment_term = fields.Many2one(comodel_name="raise.payment.term", string="Payment Term")
    incoterm = fields.Many2one(comodel_name="raise.incoterm", string="Incoterm")
    loding_port = fields.Many2one(comodel_name="rise.port", string="Port of Loading")
    destination_port = fields.Many2one(comodel_name="rise.port", string="Destination Port")
    lc_number = fields.Char(string="LC Number")
    place_delivery = fields.Char(string="Place of Delivery")
    tin_num = fields.Char(string="TIN Number")
    po_count = fields.Integer(compute='_get_po', string='Purchase Order Count')

    @api.depends('incoterm')
    def _compute_mode_shipment(self):
        for record in self:
            record.mode_shipment = "Sea" if record.incoterm and record.incoterm.name == "FOB" else "Air"

    @api.depends('max_volume', 'order_line.total_volume')
    def _compute_total_remaining(self):
        for record in self:
            total_volume = sum(record.order_line.mapped('total_volume'))
            num_container = 0
            if record.max_volume > 0:
                num_container = ceil(total_volume / record.max_volume)
            record.total_volume = total_volume
            record.num_container = num_container
            record.remaining_volume = num_container * record.max_volume - total_volume

    def _get_po(self):
        for order in self:
            purchase_ids = self.env['purchase.order'].search([('origin', '=', order.name)])
            order.po_count = len(purchase_ids)

    def action_open_purchase_order(self):
        tree_id = self.env.ref("purchase.purchase_order_kpis_tree").id
        form_id = self.env.ref("purchase.purchase_order_form").id
        return {
            "name": _("Requests for Quotation"),
            "view_mode": "tree,form",
            "views": [(tree_id, "tree"), (form_id, "form")],
            "res_model": "purchase.order",
            "domain": [("origin", "=", self.name)],
            "type": "ir.actions.act_window",
            "target": "current",
        }

    def action_create_purchase_order_wizard(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Create Purchase Order',
            'res_model': 'create.purchase.order.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_sale_order_id': self.id},
        }


class RaiseSaleLine(models.Model):
    _inherit = "sale.order.line"

    pakage = fields.Many2one(string="Batch Type", comodel_name="product.packaging", domain="[('product_id', '=', product_id)]")
    volume = fields.Float(string="Volume", related='pakage.volume')
    width = fields.Float(string="Width", related='pakage.width')
    height = fields.Float(string="Height", related='pakage.height')
    weight = fields.Float(string="Weight", related='pakage.weight')
    length = fields.Float(string="Length", related='pakage.length')
    max_quantity = fields.Float(string="Max Quantity", related='pakage.max_quantity')
    remaining_quantity = fields.Float(string="Remaining Quantity", compute="_calculate_remaining")
    total_volume = fields.Float(string="T.CBM", compute="_calculate_remaining")
    total_weight = fields.Float(string="Total Weight in KG", compute="_calculate_remaining")
    box_qty = fields.Integer(string="Box Qty.", compute="_calculate_remaining")
    hs_code = fields.Char(string="HS Code", related='product_id.hs_code')
    product_int = fields.Integer(string='Product Int', compute="_int_product")
    manufacturer = fields.Many2one(related='product_id.manufacturer', string="Manufacturer")

    @api.depends('product_template_id')
    def _int_product(self):
        for record in self:
            record.product_int = int(record.product_template_id.id) if record.product_template_id else 0

    @api.depends('max_quantity', 'product_uom_qty', 'volume', 'weight')
    def _calculate_remaining(self):
        for record in self:
            if record.max_quantity > 0 and record.product_uom_qty > 0:
                box_qty = ceil(record.product_uom_qty / record.max_quantity)
                remaining_quantity = record.max_quantity - (record.product_uom_qty % record.max_quantity) if record.product_uom_qty > record.max_quantity else record.max_quantity - record.product_uom_qty
                total_volume = box_qty * record.volume
                total_weight = box_qty * record.weight
            else:
                box_qty = 0
                remaining_quantity = 0
                total_volume = 0
                total_weight = 0
            record.remaining_quantity = remaining_quantity
            record.total_volume = total_volume
            record.total_weight = total_weight
            record.box_qty = box_qty


class CreatePurchaseOrderWizard(models.TransientModel):
    _name = 'create.purchase.order.wizard'
    _description = 'Create Purchase Order Wizard'

    sale_order_id = fields.Many2one('sale.order', string='Sales Order', default=lambda self: self.env.context.get('active_id'))
    partner_id = fields.Many2one('res.partner', string='Vendor', required=True)
    product_ids = fields.Many2many('product.product', string='Products')

    @api.model
    def default_get(self, fields):
        res = super().default_get(fields)
        sale_order = self.env['sale.order'].browse(self.env.context.get('active_id'))
        if sale_order:
            res['product_ids'] = [(6, 0, sale_order.order_line.mapped('product_id').ids)]
        return res

    def action_create_purchase_order(self):
        if not self.partner_id:
            raise UserError("Please select a Vendor.")
        if not self.product_ids:
            raise UserError("Please select at least one product.")

        po_vals = {
            'partner_id': self.partner_id.id,
            'origin': self.sale_order_id.name,
            'order_line': [
                (0, 0, {
                    'product_id': product.id,
                    'name': product.name,
                    'product_qty': 1,
                    'product_uom': product.uom_id.id,
                    'price_unit': product.standard_price,
                    'date_planned': fields.Date.today(),
                })
                for product in self.product_ids
            ]
        }

        purchase_order = self.env['purchase.order'].create(po_vals)
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'purchase.order',
            'view_mode': 'form',
            'res_id': purchase_order.id,
            'target': 'current',
        }