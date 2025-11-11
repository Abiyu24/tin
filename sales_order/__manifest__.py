{
    'name': 'Sale Order',
    'version': '1.0',
    'summary': 'Add Batch Number and Expiration Date to Sales Order Lines',
    'description': 'Extends sales order lines to include batch number and expiration date in tree view.',
    'category': 'Sales',
    'depends': ['sale', 'stock'],  # Depends on Sale and Stock modules
    'data': [
        'security/ir.model.access.csv',
        'views/sale_order_views.xml',
        'views/daily_sales_report_views.xml',
        'views/account_invoice_custom.xml',
        #'report/daily_sales_report.xml',
        #'report/sale_order_report.xml',
    ],
    'installable': True,
    'application': False,
}
