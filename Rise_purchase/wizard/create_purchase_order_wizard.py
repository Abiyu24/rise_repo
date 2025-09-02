from odoo import models, fields, api
from odoo.exceptions import UserError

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
            # Pre-fill products from the sales order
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