from odoo import models, fields, api, _


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    # Add the HS Code field to the product template
    hs_code = fields.Char(string="HS Code")
    manufacturer_id = fields.Many2one('res.partner', string="Manufacturer")
    #shelf_life_id = fields.Many2one(
    #'product.shelf.life',
    #string="Shelf Life",
    #related='product_id.shelf_life_id',
    #store=True  # Optional, if you need to store it for searching/reporting
    # )
    shelf_life_id = fields.Many2one('product.shelf.life', string='Shelf Life')
