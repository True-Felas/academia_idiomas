from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Sesion(models.Model):
    _name = 'academia.sesion'
    _description = 'Sesión de Curso'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'fecha_inicio desc'

    name = fields.Char(
        string='Nombre',
        compute='_compute_name',
        store=True
    )
    
    # Relación Many2one con Curso (una sesión pertenece a un curso)
    curso_id = fields.Many2one(
        'academia.curso',
        string='Curso',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    
    fecha_inicio = fields.Date(
        string='Fecha de Inicio',
        required=True,
        default=fields.Date.today,
        tracking=True
    )
    
    fecha_fin = fields.Date(
        string='Fecha de Fin',
        compute='_compute_fecha_fin',
        store=True
    )
    
    duracion = fields.Integer(
        string='Duración (semanas)',
        required=True,
        default=12,
        help='Duración de la sesión en semanas'
    )
    
    numero_asientos = fields.Integer(
        string='Número de Asientos',
        required=True,
        default=20,
        help='Capacidad máxima de alumnos'
    )
    
    asientos_disponibles = fields.Integer(
        string='Asientos Disponibles',
        compute='_compute_asientos_disponibles',
        store=True
    )
    
    estado = fields.Selection([
        ('programada', 'Programada'),
        ('en_curso', 'En Curso'),
        ('finalizada', 'Finalizada'),
        ('cancelada', 'Cancelada'),
    ], string='Estado', default='programada', tracking=True)
    
    # Relación Many2many con Alumno (una sesión puede tener varios alumnos)
    alumno_ids = fields.Many2many(
        'academia.alumno',
        'sesion_alumno_rel',
        'sesion_id',
        'alumno_id',
        string='Alumnos Inscritos'
    )
    
    # Relación One2many con Clase
    clase_ids = fields.One2many(
        'academia.clase',
        'sesion_id',
        string='Clases'
    )
    
    numero_alumnos = fields.Integer(
        string='Número de Alumnos',
        compute='_compute_numero_alumnos',
        store=True
    )
    
    porcentaje_ocupacion = fields.Float(
        string='% Ocupación',
        compute='_compute_porcentaje_ocupacion',
        store=True,
        help='Porcentaje de ocupación de la sesión'
    )
    
    color = fields.Integer(
        string='Color',
        compute='_compute_color',
        help='Color para la vista (rojo si está llena, verde si disponible)'
    )
    
    @api.depends('curso_id', 'fecha_inicio')
    def _compute_name(self):
        for sesion in self:
            if sesion.curso_id and sesion.fecha_inicio:
                sesion.name = f"{sesion.curso_id.name} - {sesion.fecha_inicio}"
            else:
                sesion.name = "Nueva Sesión"
    
    @api.depends('fecha_inicio', 'duracion')
    def _compute_fecha_fin(self):
        for sesion in self:
            if sesion.fecha_inicio and sesion.duracion:
                from datetime import timedelta
                sesion.fecha_fin = sesion.fecha_inicio + timedelta(weeks=sesion.duracion)
            else:
                sesion.fecha_fin = False
    
    @api.depends('alumno_ids')
    def _compute_numero_alumnos(self):
        for sesion in self:
            sesion.numero_alumnos = len(sesion.alumno_ids)
    
    @api.depends('numero_asientos', 'numero_alumnos')
    def _compute_asientos_disponibles(self):
        for sesion in self:
            sesion.asientos_disponibles = sesion.numero_asientos - sesion.numero_alumnos
    
    @api.depends('numero_asientos', 'numero_alumnos')
    def _compute_porcentaje_ocupacion(self):
        for sesion in self:
            if sesion.numero_asientos > 0:
                sesion.porcentaje_ocupacion = (sesion.numero_alumnos / sesion.numero_asientos) * 100
            else:
                sesion.porcentaje_ocupacion = 0.0
    
    @api.depends('porcentaje_ocupacion')
    def _compute_color(self):
        for sesion in self:
            if sesion.porcentaje_ocupacion >= 100:
                sesion.color = 1  # Rojo - llena
            elif sesion.porcentaje_ocupacion >= 80:
                sesion.color = 3  # Naranja - casi llena
            else:
                sesion.color = 10  # Verde - disponible
    
    @api.constrains('alumno_ids', 'numero_asientos')
    def _check_asientos(self):
        """Asegura que el número de alumnos inscritos no supere el número de asientos"""
        for sesion in self:
            if len(sesion.alumno_ids) > sesion.numero_asientos:
                raise ValidationError(
                    f'¡Sesión llena! No se pueden inscribir más de {sesion.numero_asientos} alumnos. '
                    f'Actualmente hay {len(sesion.alumno_ids)} alumnos inscritos.'
                )
