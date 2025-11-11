from token import STRING

from odoo import models, fields, api
from odoo.exceptions import UserError
from num2words import num2words


class AccountMove(models.Model):
    _inherit = 'account.move'

    sale_type = fields.Selection(
        selection=[('cash', 'Cash'),
                   ('credit', 'Credit')],
        string='Sale Type', default='cash',
        help='Indicates whether the invoice is for cash or credit sales.')
    fs_no = fields.Char(string='Fs No.')
    tn_no = fields.Many2one('res.partner', string='TN no')
    tn_vat = fields.Char(related='tn_no.vat', string='TN VAT', readonly=True, store=True)
    order_no = fields.Char(string='Order No.', compute='_compute_order_no', store=True)
    payment_term = fields.Char(string='Payment Term', help='Payment terms for the invoice (e.g., 2 Months).')
    amount_in_words = fields.Char(string='Total Amount in Words', compute='_compute_amount_in_words', store=True,
                                  help='Total amount in words.')
    memo_note = fields.Text(string='Memo/Note', help='Additional notes or memo for the invoice.')
    prepared_by = fields.Char(string='Prepared By', help='Name of the person who prepared the invoice.')
    checked_by = fields.Char(string='Checked By', help='Name of the person who checked the invoice.')
    approved_by = fields.Char(string='Approved By', help='Name of the person who approved the invoice.')
    received_by = fields.Char(string='Received By', help='Name of the person who received the goods/services.')
    daily_sales_amount = fields.Monetary(string='Daily Sales Amount', currency_field='currency_id',
                                         compute='_compute_daily_sales_amount', store=True,
                                         help='Total sales amount for the day, based on invoice date.')

    @api.depends('invoice_line_ids.sale_line_ids.order_id')
    def _compute_order_no(self):
        for invoice in self:
            # Get sales orders linked via invoice lines
            sale_orders = invoice.invoice_line_ids.mapped('sale_line_ids.order_id')
            if sale_orders:
                # Concatenate sales order names (e.g., "SOD-25-164511, SOD-25-164512")
                invoice.order_no = ', '.join(sale_orders.mapped('name'))
            else:
                invoice.order_no = ''

    @api.depends('invoice_date', 'amount_total')
    def _compute_daily_sales_amount(self):
        for invoice in self:
            if invoice.invoice_date:
                # Sum amount_total for all invoices on the same date
                daily_invoices = self.env['account.move'].search([
                    ('invoice_date', '=', invoice.invoice_date),
                    ('move_type', '=', 'out_invoice'),
                    ('state', '=', 'posted')
                ])
                invoice.daily_sales_amount = sum(daily_invoices.mapped('amount_total'))
            else:
                invoice.daily_sales_amount = 0.0

    def action_print_invoice(self):
        """Action to trigger the custom invoice report."""
        if self.state != 'posted':
            raise UserError('You can only print invoices in the Posted state.')
        return self.env.ref('sales_order.action_report_invoice_custom').report_action(self)

    @api.depends('amount_total', 'currency_id')
    def _compute_amount_in_words(self):
        for invoice in self:
            if invoice.amount_total:
                invoice.amount_in_words = num2words(
                    invoice.amount_total, lang='en'
                ).replace(' and ', ' ').title() + ' ' + invoice.currency_id.name
            else:
                invoice.amount_in_words = ''


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    lot_id = fields.Many2one('stock.lot', string='Lot/Serial Number', domain="[('product_id', '=', product_id)]",
                             help='Lot/Serial number associated with the product.')
    expiration_date = fields.Datetime(string='Expiration Date', related='lot_id.expiration_date', store=True,
                                      help='Expiration date of the lot/serial number.')