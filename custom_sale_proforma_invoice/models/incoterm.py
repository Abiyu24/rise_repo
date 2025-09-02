from odoo import models, fields, api, _

class SaleIncoterm(models.Model):
    _name = 'sale.incoterm'
    _description = 'Incoterm'

    
    name = fields.Char(string="Abbreviation", required=True)
    description = fields.Text(string="Description")
    transport_type = fields.Selection([
        ('air', 'Air'),
        ('sea', 'Sea')
    ], string="Transport Type", required=True)

class DeliveryRange(models.Model):
    _name = 'delivery.range'
    _description = 'Delivery Date Range'
    
    name = fields.Char(string='Name')
    delivery_date_start = fields.Date(string="Delivery Start Date")
    delivery_date_end = fields.Date(string="Delivery End Date")



