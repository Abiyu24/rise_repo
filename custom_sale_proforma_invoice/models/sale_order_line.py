from odoo import models, fields, api, _
class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    # Add the HS Code field to the sale order line
   # hs_code = fields.Char(string='HS Code', related='product_id.hs_code', readonly=True,)
    #hs_code = fields.Char(string="HS Code", compute="_compute_hs_code", store=True)
    hs_code = fields.Char(string="HS Code", store=True)
    #manufacturer_id = fields.Many2one('res.partner', string="Manufacturer", compute="_compute_manufacturer", store=True)
    manufacturer= fields.Char( string="Manufacturer", store=True)
    #shelf_life_id = fields.Many2one('product.shelf.life',  string="Shelf Life",compute="_compute_shelf_life_id",store=True)
    shelf_life_id = fields.Many2one('product.shelf.life', string="Shelf Life",
                                    store=True)

    @api.depends('product_id')
    def _compute_shelf_life_id(self):
        """Fetch Shelf Life from the product of the sale order line"""
        for line in self:
            if line.product_id and line.product_id.shelf_life_id:
                line.shelf_life_id = line.product_id.shelf_life_id
            else:
                line.shelf_life_id = False

    @api.depends('product_id')
    def _compute_hs_code(self):
        """Fetch HS code from the product of the sale order line"""
        for line in self:
            if line.product_id and line.product_id.hs_code:
                line.hs_code = line.product_id.hs_code
            else:
                line.hs_code = ''

    @api.depends('product_id')
    def _compute_manufacturer(self):
        """Fetch Manufacturer from the product of the sale order line"""
        for line in self:
            if line.product_id and line.product_id.manufacturer_id:
                line.manufacturer_id = line.product_id.manufacturer_id
            else:
                line.manufacturer_id = False
class ProductShelfLife(models.Model):
    _name = 'product.shelf.life'
    _description = 'Product Shelf Life'

    name = fields.Char(string='Shelf Life Name', required=True)
    duration = fields.Integer(string='Duration (days)', help='Shelf life duration in days')