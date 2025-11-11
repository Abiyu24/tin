# models/daily_sales_report.py
from odoo import models, fields, api,tools
from datetime import date


class DailySalesReport(models.Model):
    _name = 'daily.sales.report'
    _description = 'Daily Sales Report'
    _auto = False

    date = fields.Date(string='Date')
    product_id = fields.Many2one('product.product', string='Product')
    #lot_id = fields.Many2one('stock.lot', string='Batch')
    quantity = fields.Float(string='Quantity')
    amount = fields.Float(string='Amount')
    customer_id = fields.Many2one('res.partner', string='Customer')

    
    def init(self):
        tools.drop_view_if_exists(self.env.cr, 'daily_sales_report')
        self.env.cr.execute("""
            CREATE OR REPLACE VIEW daily_sales_report AS (
                SELECT 
                    row_number() OVER () as id,
                    so.date_order::date as date,
                    sol.product_id as product_id,
                    sol.product_uom_qty as quantity,
                    sol.price_total as amount,
                    so.partner_id as customer_id
                FROM sale_order_line sol
                JOIN sale_order so ON sol.order_id = so.id
                WHERE so.state in ('sale', 'done')
                )
            """)