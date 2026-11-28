from odoo import models, fields


class SevaBookingMember(models.Model):
    _name = 'seva.booking.member'
    _description = 'SEVA Booking Assigned Member'

    booking_id = fields.Many2one(
        'seva.booking',
        required=True,
        ondelete='cascade'
    )

    member_id = fields.Many2one(
        'hr.employee',
        string='Member'
    )

    task = fields.Char(string='Task')

    role = fields.Selection(
        [
            ('leader', 'Leader'),
            ('member', 'Member'),
        ],
        string='Role',
        default='member'
    )