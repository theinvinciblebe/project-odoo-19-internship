
from odoo import models, fields


class SevaBookingLine(models.Model):
    _name = 'seva.booking.line'
    _description = 'SEVA Booking Quotation Line'

    booking_id = fields.Many2one(
        'seva.booking',
        required=True,
        ondelete='cascade'
    )

    product_id = fields.Many2one(
        'product.product',
        string='Service'
    )

    description = fields.Char(
        string='Description'
    )

    quantity = fields.Float(
        string='Qty',
        default=1.0
    )

    price_unit = fields.Float(
        string='Unit Price'
    )

    adjustment = fields.Float(
        string='Adjustment',
        default=0.0
    )

    tax_ids = fields.Many2many(
        'account.tax',
        string='Taxes'
    )
