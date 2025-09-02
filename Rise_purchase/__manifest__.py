{
    'name': 'rise custom sales',
    'version': '16.0.1.0.0',
    'category': 'Sales',
    'summary': 'customized sales module and invoices',
    'description': """
        This module changes the core fields and replace with custom rise company fields.
    """,
    'author': 'Droga consulting',
    'depends': ['sale_management','account'],
    'data': [
        'security/ir.model.access.csv',
        'views/rise_sales.xml',
        'views/rise_commercial_invoice.xml',
        'reports/report.xml',
        'wizard/create_purchase_order_wizard_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': '',
}
