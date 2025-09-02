{
    'name': 'Custom Sale Proforma Invoice',
    'version': '16.0.1.0.0',
    'category': 'Sales',
    'summary': 'Change Quotations to Proforma Invoice in Sales Module',
    'description': """
        This module changes the labels for Quotations in the Sales module to Proforma Invoice using view inheritance.
    """,
    'author': 'Your Name',
    'depends': ['sale_management','sale','amount_in_words_invoice','stock','custom_partner_pobox'],
    'data': [
        'data/incoterm_data.xml',
        'data/res.country.xml',
        
        #'report/report_action_proforoma_invoice.xml',
        'report/report_action_proforma_invoices.xml',
        'report/report_actions_commercial_invoice.xml',
        'report/report_actions_packing_list.xml',

        'security/ir.model.access.csv',
        'views/product_shelf_life_views.xml',
        'views/sale_order_views.xml',
        'views/sale_naming.xml',    
        'views/sales_sequence.xml',
        'views/product_template.xml',
        'views/created_lc_view.xml',
        'views/custom_sale_order.xml',
        'data/email_template.xml',
       

    ],
    'assets': {
    'web.assets_backend': [
        'custom_sale_proforma_invoice/static/src/img/icon.png',
    ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
