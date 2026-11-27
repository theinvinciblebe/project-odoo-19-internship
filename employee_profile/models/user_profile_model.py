from odoo import models, fields


class UserProfile(models.Model):
    _name = 'user.management.profile'
    _description = 'Employee Profile'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    user_id = fields.Many2one(
        'res.users',
        string='User',
        required=True,
        tracking=True,
    )

    department_name = fields.Char(
        string='Department Name',
        required=True,
        tracking=True,
    )

    phone_number = fields.Char(
        string='Phone Number',
        tracking=True,
    )

    # Additional Information
    notes = fields.Text(string='Notes')
    descriptions = fields.Html(string='Description')

    employment_type = fields.Selection([
        ('employment', 'Employee'),
        ('manager', 'Manager'),
        ('admin', 'Administrator'),
    ], string='Employment Type',
        default='employment',
        tracking=True,
    )

    active = fields.Boolean(
        string='Active',
        default=True
    )

    # Related image from the linked Odoo user

    user_avatar = fields.Image(
        string='Profile Image',
        max_width=1024,
        max_height=1024
    )
