from odoo import models, fields, _
from odoo.exceptions import UserError


class SevaBookingRescheduleWizard(models.TransientModel):

    _name = 'seva.booking.reschedule.wizard'
    _description = 'Reschedule SEVA Booking'

    booking_id = fields.Many2one(
        'seva.booking',
        string='Booking',
        required=True,
        readonly=True
    )

    scheduled = fields.Datetime(
        string='New Scheduled Date',
        required=True
    )

    def action_apply(self):
        self.ensure_one()

        booking = self.booking_id

        if booking.state != 'booked':
            raise UserError(
                _('Only booked reservations can be rescheduled.')
            )

        if self.scheduled <= fields.Datetime.now():
            raise UserError(
                _('The new scheduled date must be in the future.')
            )

        booking.write({
            'scheduled': self.scheduled
        })

        return {'type': 'ir.actions.act_window_close'}