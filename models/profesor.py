from odoo import models, fields, api


class Profesor(models.Model):
    _name = 'academia.profesor'
    _description = 'Profesor'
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
        tracking=True
    )
    
    telefono = fields.Char(
        string='Teléfono'
    )
    
    titulacion = fields.Char(
        string='Titulación',
        required=True,
        help='Título o certificación del profesor'
    )
    
    especialidad = fields.Selection([
        ('ingles', 'Inglés'),
        ('frances', 'Francés'),
        ('aleman', 'Alemán'),
        ('italiano', 'Italiano'),
        ('portugues', 'Portugués'),
        ('chino', 'Chino'),
        ('japones', 'Japonés'),
        ('otro', 'Otro'),
    ], string='Especialidad', help='Idioma de especialización')
    
    fecha_contratacion = fields.Date(
        string='Fecha de Contratación',
        default=fields.Date.today
    )
    
    anos_experiencia = fields.Integer(
        string='Años de Experiencia',
        default=0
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
    
    biografia = fields.Text(
        string='Biografía',
        help='Breve descripción del profesor'
    )
    
    # Relación Many2many con Curso (un profesor puede impartir varios cursos)
    curso_ids = fields.Many2many(
        'academia.curso',
        'curso_profesor_rel',
        'profesor_id',
        'curso_id',
        string='Cursos que Imparte'
    )
    
    # Relación One2many con Clase
    clase_ids = fields.One2many(
        'academia.clase',
        'profesor_id',
        string='Clases'
    )
    
    # Campos calculados
    numero_cursos = fields.Integer(
        string='Número de Cursos',
        compute='_compute_numero_cursos',
        store=True
    )
    
    numero_clases = fields.Integer(
        string='Número de Clases',
        compute='_compute_numero_clases',
        store=True
    )
    
    horas_impartidas = fields.Float(
        string='Horas Impartidas',
        compute='_compute_horas_impartidas',
        store=True
    )
    
    @api.depends('nombre', 'apellidos')
    def _compute_nombre_completo(self):
        for profesor in self:
            if profesor.nombre and profesor.apellidos:
                profesor.nombre_completo = f"{profesor.nombre} {profesor.apellidos}"
            elif profesor.nombre:
                profesor.nombre_completo = profesor.nombre
            else:
                profesor.nombre_completo = "Sin nombre"
    
    @api.depends('curso_ids')
    def _compute_numero_cursos(self):
        for profesor in self:
            profesor.numero_cursos = len(profesor.curso_ids)
    
    @api.depends('clase_ids')
    def _compute_numero_clases(self):
        for profesor in self:
            profesor.numero_clases = len(profesor.clase_ids.filtered(lambda c: c.estado != 'cancelada'))
    
    @api.depends('clase_ids.duracion_horas')
    def _compute_horas_impartidas(self):
        for profesor in self:
            clases_realizadas = profesor.clase_ids.filtered(lambda c: c.estado == 'realizada')
            profesor.horas_impartidas = sum(clases_realizadas.mapped('duracion_horas'))
    
    _email_unique = models.Constraint(
        'UNIQUE(email)',
        'Ya existe un profesor con este email.',
    )
