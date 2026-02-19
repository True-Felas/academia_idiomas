from odoo import models, fields, api
from odoo.exceptions import ValidationError
from datetime import datetime, timedelta


class Clase(models.Model):
    _name = 'academia.clase'
    _description = 'Clase'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'fecha desc, hora_inicio'

    name = fields.Char(
        string='Nombre',
        compute='_compute_name',
        store=True
    )
    
    # Relación Many2one con Sesion (una clase pertenece a una sesión)
    sesion_id = fields.Many2one(
        'academia.sesion',
        string='Sesión',
        required=True,
        ondelete='cascade',
        tracking=True
    )
    
    # Relación Many2one con Profesor (una clase la imparte un profesor)
    # Esta es la relación One2one práctica: cada clase tiene un único profesor en ese momento
    profesor_id = fields.Many2one(
        'academia.profesor',
        string='Profesor',
        required=True,
        ondelete='restrict',
        tracking=True,
        help='Profesor que imparte esta clase'
    )
    
    fecha = fields.Date(
        string='Fecha',
        required=True,
        default=fields.Date.today,
        tracking=True
    )
    
    hora_inicio = fields.Float(
        string='Hora de Inicio',
        required=True,
        default=9.0,
        help='Hora de inicio en formato decimal (ej: 9.5 = 9:30)'
    )
    
    hora_fin = fields.Float(
        string='Hora de Fin',
        required=True,
        default=11.0,
        help='Hora de fin en formato decimal (ej: 11.5 = 11:30)'
    )
    
    # Campos datetime para el calendario
    fecha_inicio_dt = fields.Datetime(
        string='Fecha y Hora de Inicio',
        compute='_compute_datetime',
        store=True,
        help='Combinación de fecha y hora de inicio para el calendario'
    )
    
    fecha_fin_dt = fields.Datetime(
        string='Fecha y Hora de Fin',
        compute='_compute_datetime',
        store=True,
        help='Combinación de fecha y hora de fin para el calendario'
    )
    
    duracion_horas = fields.Float(
        string='Duración (horas)',
        compute='_compute_duracion',
        store=True
    )
    
    aula = fields.Char(
        string='Aula',
        help='Número o nombre del aula'
    )
    
    grupo = fields.Char(
        string='Grupo',
        help='Identificador del grupo (ej: A, B, Mañana, Tarde)'
    )
    
    dia_semana = fields.Selection([
        ('lunes', 'Lunes'),
        ('martes', 'Martes'),
        ('miercoles', 'Miércoles'),
        ('jueves', 'Jueves'),
        ('viernes', 'Viernes'),
        ('sabado', 'Sábado'),
        ('domingo', 'Domingo'),
    ], string='Día de la Semana', compute='_compute_dia_semana', store=True)
    
    estado = fields.Selection([
        ('programada', 'Programada'),
        ('realizada', 'Realizada'),
        ('cancelada', 'Cancelada'),
    ], string='Estado', default='programada', tracking=True)
    
    notas = fields.Text(
        string='Notas',
        help='Notas sobre la clase o temario impartido'
    )
    
    asistencia = fields.Integer(
        string='Asistencia',
        help='Número de alumnos que asistieron'
    )
    
    color = fields.Integer(
        string='Color',
        compute='_compute_color',
        help='Color para la vista kanban según el estado'
    )
    
    @api.depends('sesion_id', 'fecha', 'hora_inicio')
    def _compute_name(self):
        for clase in self:
            if clase.sesion_id and clase.fecha:
                clase.name = f"{clase.sesion_id.name} - {clase.fecha}"
            else:
                clase.name = "Nueva Clase"
    
    @api.depends('hora_inicio', 'hora_fin')
    def _compute_duracion(self):
        for clase in self:
            if clase.hora_inicio and clase.hora_fin:
                clase.duracion_horas = clase.hora_fin - clase.hora_inicio
            else:
                clase.duracion_horas = 0
    
    @api.depends('fecha')
    def _compute_dia_semana(self):
        dias = ['lunes', 'martes', 'miercoles', 'jueves', 'viernes', 'sabado', 'domingo']
        for clase in self:
            if clase.fecha:
                dia_numero = clase.fecha.weekday()
                clase.dia_semana = dias[dia_numero]
            else:
                clase.dia_semana = False
    
    @api.depends('fecha', 'hora_inicio', 'hora_fin')
    def _compute_datetime(self):
        """Convierte fecha + hora float a datetime para el calendario"""
        for clase in self:
            if clase.fecha and clase.hora_inicio and clase.hora_fin:
                # Convertir hora float a horas y minutos
                hora_inicio_int = int(clase.hora_inicio)
                minutos_inicio = int((clase.hora_inicio - hora_inicio_int) * 60)
                
                hora_fin_int = int(clase.hora_fin)
                minutos_fin = int((clase.hora_fin - hora_fin_int) * 60)
                
                # Crear datetime combinando fecha con hora
                clase.fecha_inicio_dt = datetime.combine(
                    clase.fecha,
                    datetime.min.time()
                ).replace(hour=hora_inicio_int, minute=minutos_inicio)
                
                clase.fecha_fin_dt = datetime.combine(
                    clase.fecha,
                    datetime.min.time()
                ).replace(hour=hora_fin_int, minute=minutos_fin)
            else:
                clase.fecha_inicio_dt = False
                clase.fecha_fin_dt = False
    
    @api.constrains('hora_inicio', 'hora_fin')
    def _check_horas(self):
        for clase in self:
            if clase.hora_fin <= clase.hora_inicio:
                raise ValidationError('La hora de fin debe ser posterior a la hora de inicio.')
            if clase.hora_inicio < 0 or clase.hora_inicio >= 24:
                raise ValidationError('La hora de inicio debe estar entre 0 y 24.')
            if clase.hora_fin < 0 or clase.hora_fin > 24:
                raise ValidationError('La hora de fin debe estar entre 0 y 24.')
    
    @api.constrains('profesor_id', 'fecha', 'hora_inicio', 'hora_fin')
    def _check_profesor_disponibilidad(self):
        """Verifica que el profesor no tenga otra clase al mismo tiempo"""
        for clase in self:
            if clase.profesor_id and clase.fecha and clase.hora_inicio and clase.hora_fin:
                # Buscar clases que se solapen en horario
                conflictos = self.search([
                    ('id', '!=', clase.id),
                    ('profesor_id', '=', clase.profesor_id.id),
                    ('fecha', '=', clase.fecha),
                    ('estado', '!=', 'cancelada'),
                    '|',
                    # Caso 1: La nueva clase empieza durante otra clase existente
                    '&', ('hora_inicio', '<=', clase.hora_inicio), ('hora_fin', '>', clase.hora_inicio),
                    '|',
                    # Caso 2: La nueva clase termina durante otra clase existente
                    '&', ('hora_inicio', '<', clase.hora_fin), ('hora_fin', '>=', clase.hora_fin),
                    # Caso 3: La nueva clase contiene completamente a otra clase
                    '&', ('hora_inicio', '>=', clase.hora_inicio), ('hora_fin', '<=', clase.hora_fin),
                ])
                if conflictos:
                    conflicto = conflictos[0]
                    raise ValidationError(
                        f'El profesor {clase.profesor_id.name} ya tiene otra clase programada '
                        f'el {clase.fecha} de {conflicto.hora_inicio:.2f}h a {conflicto.hora_fin:.2f}h. '
                        f'No puede dar dos clases al mismo tiempo.'
                    )
    
    @api.depends('estado', 'fecha')
    def _compute_color(self):
        """Define el color de la tarjeta kanban según el estado"""
        for clase in self:
            if clase.estado == 'cancelada':
                clase.color = 1  # Rojo
            elif clase.estado == 'realizada':
                clase.color = 10  # Verde
            elif clase.estado == 'programada':
                # Si la clase es hoy o está próxima, color amarillo, si no, azul
                if clase.fecha:
                    hoy = fields.Date.today()
                    if clase.fecha == hoy:
                        clase.color = 3  # Amarillo (hoy)
                    elif clase.fecha < hoy:
                        clase.color = 8  # Naranja (pasada pero no marcada como realizada)
                    else:
                        clase.color = 4  # Azul (futura)
                else:
                    clase.color = 0
            else:
                clase.color = 0
    
    def action_marcar_realizada(self):
        """Marca la clase como realizada"""
        self.write({'estado': 'realizada'})
        return True
    
    def action_cancelar(self):
        """Cancela la clase"""
        self.write({'estado': 'cancelada'})
        return True
