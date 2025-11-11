from odoo import models, fields, api


class SaleOrder(models.Model):
    _inherit = 'sale.order'

    daily_sales_amount = fields.Monetary(
        string='Daily Sales Amount',
        compute='_compute_daily_sales',
        store=True,
        currency_field='currency_id'
    )
    sale_type = fields.Selection([
        ('cash', 'Cash'),
        ('credit', 'Credit'),
    ], string='Sale Type', required=True, default='cash')

    @api.depends('order_line.price_total')
    def _compute_daily_sales(self):
        for order in self:
            order.daily_sales_amount = sum(order.order_line.mapped('price_total'))

   # def action_print_sale_order(self):
    #    self.ensure_one()
     #   return self.env.ref('custom_sale_order.action_report_sale_order_custom').report_action(self)
    def action_print_sale_order(self):
        self.ensure_one()
        return self.env.ref('sales_order.action_report_sale_order_custom').report_action(self)

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    lot_id = fields.Many2one(
        'stock.lot',
        string='Batch Number',
        domain="[('product_id', '=', product_id), ('company_id', '=', company_id)]",
        help="Select the batch number for this product."
    )

    expiration_date = fields.Datetime(
        string='Expiration Date',
        related='lot_id.expiration_date',
        store=True,
        readonly=True,
        help="Expiration date of the selected batch."
    )

    #@api.depends('lot_id')
    #def _compute_expiration_date(self):
     #   for line in self:
      #      line.expiration_date = line.lot_id.expiration_date if line.lot_id else False

    @api.onchange('product_id')
    def _onchange_product_id(self):
        """Update domain for lot_id based on selected product."""
        if self.product_id and self.product_id.tracking in ('lot', 'serial'):
            self.lot_id = False  # Reset lot when product changes
            return {'domain': {
                'lot_id': [('product_id', '=', self.product_id.id), ('company_id', '=', self.company_id.id)]}}
        self.lot_id = False
        return {'domain': {'lot_id': []}}