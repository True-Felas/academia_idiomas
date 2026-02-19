from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Alumno(models.Model):
    _name = 'academia.alumno'
    _description = 'Alumno'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _rec_name = 'nombre_completo'

    nombre = fields.Char(
        string='Nombre',
        required=True,
        tracking=True
    )
    
    apellidos = fields.Char(
        string='Apellidos',
        required=True,
        tracking=True
    )
    
    nombre_completo = fields.Char(
        string='Nombre Completo',
        compute='_compute_nombre_completo',
        store=True
    )
    
    email = fields.Char(
        string='Email',
        required=True,
        tracking=True,
        help='Correo electrónico del alumno'
    )
    
    telefono = fields.Char(
        string='Teléfono',
        help='Número de teléfono de contacto'
    )
    
    fecha_nacimiento = fields.Date(
        string='Fecha de Nacimiento'
    )
    
    edad = fields.Integer(
        string='Edad',
        compute='_compute_edad'
    )
    
    dni = fields.Char(
        string='DNI/NIE',
        help='Documento de identidad'
    )
    
    direccion = fields.Text(
        string='Dirección'
    )
    
    activo = fields.Boolean(
        string='Activo',
        default=True
    )
    
    imagen = fields.Image(
        string='Foto',
        max_width=128,
        max_height=128
    )
    
    # Relación Many2many con Sesion (un alumno puede estar en varias sesiones)
    sesion_ids = fields.Many2many(
        'academia.sesion',
        'sesion_alumno_rel',
        'alumno_id',
        'sesion_id',
        string='Sesiones Inscritas'
    )
    
    # Relación One2many con Facturacion
    facturacion_ids = fields.One2many(
        'academia.facturacion',
        'alumno_id',
        string='Facturas'
    )
    
    # Campos calculados
    numero_sesiones = fields.Integer(
        string='Sesiones',
        compute='_compute_numero_sesiones',
        store=True
    )
    
    total_facturado = fields.Float(
        string='Total Facturado',
        compute='_compute_total_facturado',
        store=True
    )
    
    @api.depends('nombre', 'apellidos')
    def _compute_nombre_completo(self):
        for alumno in self:
            if alumno.nombre and alumno.apellidos:
                alumno.nombre_completo = f"{alumno.nombre} {alumno.apellidos}"
            elif alumno.nombre:
                alumno.nombre_completo = alumno.nombre
            else:
                alumno.nombre_completo = "Sin nombre"
    
    @api.depends('fecha_nacimiento')
    def _compute_edad(self):
        from datetime import date
        today = date.today()
        for alumno in self:
            if alumno.fecha_nacimiento:
                alumno.edad = today.year - alumno.fecha_nacimiento.year - (
                    (today.month, today.day) < (alumno.fecha_nacimiento.month, alumno.fecha_nacimiento.day)
                )
            else:
                alumno.edad = 0
    
    @api.depends('sesion_ids')
    def _compute_numero_sesiones(self):
        for alumno in self:
            alumno.numero_sesiones = len(alumno.sesion_ids)
    
    @api.depends('facturacion_ids.cantidad')
    def _compute_total_facturado(self):
        for alumno in self:
            alumno.total_facturado = sum(alumno.facturacion_ids.mapped('cantidad'))
    
    @api.constrains('email')
    def _check_email(self):
        for alumno in self:
            if alumno.email and '@' not in alumno.email:
                raise ValidationError('El email debe contener el símbolo @')
    
    _email_unique = models.Constraint(
        'UNIQUE(email)',
        'Ya existe un alumno con este email.',
    )
    _dni_unique = models.Constraint(
        'UNIQUE(dni)',
        'Ya existe un alumno con este DNI.',
    )
