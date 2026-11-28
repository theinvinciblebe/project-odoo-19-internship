from odoo import models, fields, api


class SevaBooking(models.Model):
    _name = 'seva.booking'
    _description = 'SEVA24 Booking'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc'

    # =====================================
    # Booking Information
    # =====================================

    name = fields.Char(
        string='Booking Reference',
        required=True,
        copy=False,
        readonly=True,
        default='New',
        tracking=True
    )

    customer_id = fields.Many2one(
        'res.partner',
        string='Customer',
        required=True,
        tracking=True
    )

    vendor_id = fields.Many2one(
        'res.partner',
        string='Vendor',
        domain=[('supplier_rank', '>', 0)]
    )

    phone = fields.Char(
        string='Phone Number',
        related='customer_id.phone',
        readonly=True
    )

    booking_date = fields.Datetime(
        string='Booking Date',
        default=fields.Datetime.now,
        required=True,
        tracking=True
    )

    scheduled = fields.Datetime(
        string='Scheduled',
        required=True,
        tracking=True
    )

    service_address = fields.Text(
        string='Service Address'
    )

    description = fields.Text(
        string='Description'
    )

    active = fields.Boolean(
        string='Active',
        default=True
    )

    # =====================================
    # Booking Status
    # =====================================

    state = fields.Selection([
        ('booked', 'Booked'),
        ('confirmed', 'Confirmed'),
        ('vendor_assigned', 'Vendor Assigned'),
        ('member_assigned', 'Member Assigned'),
        ('on_the_way', 'On The Way'),
        ('arrived', 'Arrived'),
        ('in_progress', 'In Progress'),
        ('complete', 'Complete'),
        ('paid', 'Paid'),
        ('cancelled', 'Cancelled'),
    ], string='Status',
        default='booked',
        tracking=True,
        required=True
    )

    # =====================================
    # Related Records
    # =====================================

    quotation_line_ids = fields.One2many(
        'seva.booking.line',
        'booking_id',
        string='Quotation Details'
    )

    assignment_line_ids = fields.One2many(
        'seva.booking.member',
        'booking_id',
        string='Assigned Members'
    )

    # =====================================
    # Quotation Totals
    # =====================================

    subtotal = fields.Float(
        string='Subtotal',
        compute='_compute_amounts',
        store=True,
        digits=(16, 2)
    )

    adjustment_total = fields.Float(
        string='Adjustment',
        compute='_compute_amounts',
        store=True,
        digits=(16, 2)
    )

    tax_total = fields.Float(
        string='Tax',
        compute='_compute_amounts',
        store=True,
        digits=(16, 2)
    )

    total_amount = fields.Float(
        string='Total Amount',
        compute='_compute_amounts',
        store=True,
        digits=(16, 2)
    )

    @api.depends(
        'quotation_line_ids.quantity',
        'quotation_line_ids.price_unit',
        'quotation_line_ids.adjustment',
        'quotation_line_ids.tax_ids',
        'quotation_line_ids.tax_ids.amount',
        'quotation_line_ids.tax_ids.amount_type',
        'quotation_line_ids.tax_ids.price_include',
    )
    def _compute_amounts(self):
        currency = self.env.company.currency_id

        for booking in self:
            subtotal = 0.0
            adjustment = 0.0
            tax = 0.0

            for line in booking.quotation_line_ids:
                line_subtotal = line.quantity * line.price_unit
                line_adjustment = line.adjustment

                taxable_amount = line_subtotal + line_adjustment

                subtotal += line_subtotal
                adjustment += line_adjustment

                if line.tax_ids:
                    tax_result = line.tax_ids.compute_all(
                        taxable_amount,
                        currency=currency,
                        quantity=1.0,
                        product=line.product_id,
                        partner=booking.customer_id,
                    )

                    tax += (
                            tax_result['total_included']
                            - tax_result['total_excluded']
                    )

            booking.subtotal = subtotal
            booking.adjustment_total = adjustment
            booking.tax_total = tax
            booking.total_amount = (
                    subtotal + adjustment + tax
            )

    # =====================================
    # Sequence
    # =====================================

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = (
                        self.env['ir.sequence'].next_by_code(
                            'seva.booking'
                        ) or 'New'
                )

        return super().create(vals_list)


# =====================================
# Booking Actions
# =====================================

def action_confirm(self):
    for booking in self:
        if booking.state != 'booked':
            continue

        booking.write({
            'state': 'confirmed'
        })


def action_reschedule(self):
    self.ensure_one()

    if self.state != 'booked':
        return False

    return {
        'type': 'ir.actions.act_window',
        'name': 'Reschedule Booking',
        'res_model': 'seva.booking.reschedule.wizard',
        'view_mode': 'form',
        'target': 'new',
        'context': {
            'default_booking_id': self.id,
            'default_scheduled': self.scheduled,
        }
    }


def action_cancel_booking(self):
    for booking in self:
        if booking.state != 'booked':
            continue

        booking.write({
            'state': 'cancelled'
        })
