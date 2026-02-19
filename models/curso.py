from odoo import models, fields, api


class Curso(models.Model):
    _name = 'academia.curso'
    _description = 'Curso de Idiomas'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(
        string='Título',
        required=True,
        tracking=True,
        help='Título del curso'
    )
    
    descripcion = fields.Text(
        string='Descripción',
        help='Descripción detallada del curso'
    )
    
    nivel = fields.Selection([
        ('a1', 'A1 - Principiante'),
        ('a2', 'A2 - Elemental'),
        ('b1', 'B1 - Intermedio'),
        ('b2', 'B2 - Intermedio Alto'),
        ('c1', 'C1 - Avanzado'),
        ('c2', 'C2 - Maestría'),
    ], string='Nivel', required=True, default='a1', tracking=True)
    
    precio = fields.Float(
        string='Precio',
        required=True,
        default=0.0,
        tracking=True,
        help='Precio del curso en euros'
    )
    
    idioma = fields.Selection([
        ('ingles', 'Inglés'),
        ('frances', 'Francés'),
        ('aleman', 'Alemán'),
        ('italiano', 'Italiano'),
        ('portugues', 'Portugués'),
        ('chino', 'Chino'),
        ('japones', 'Japonés'),
        ('otro', 'Otro'),
    ], string='Idioma', required=True, default='ingles')
    
    duracion_horas = fields.Integer(
        string='Duración (horas)',
        help='Duración total del curso en horas'
    )
    
    activo = fields.Boolean(
        string='Activo',
        default=True
    )
    
    # Relación Many2many con Profesor (un curso puede ser impartido por varios profesores)
    profesor_ids = fields.Many2many(
        'academia.profesor',
        'curso_profesor_rel',
        'curso_id',
        'profesor_id',
        string='Profesores',
        help='Profesores que imparten este curso'
    )
    
    # Relación One2many con Sesion
    sesion_ids = fields.One2many(
        'academia.sesion',
        'curso_id',
        string='Sesiones'
    )
    
    # Campos calculados
    numero_sesiones = fields.Integer(
        string='Número de Sesiones',
        compute='_compute_numero_sesiones',
        store=True
    )
    
    @api.depends('sesion_ids')
    def _compute_numero_sesiones(self):
        for curso in self:
            curso.numero_sesiones = len(curso.sesion_ids)
    
    _precio_positivo = models.Constraint(
        'CHECK(precio >= 0)',
        'El precio debe ser positivo o cero.',
    )
