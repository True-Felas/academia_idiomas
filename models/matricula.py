from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Matricula(models.Model):
    _name = 'academia.matricula'
    _description = 'Matrícula de Alumno en Sesión'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'fecha_matricula desc'

    name = fields.Char(
        string='Número de Matrícula',
        required=True,
        copy=False,
        readonly=True,
        default='Nuevo',
        tracking=True
    )
    
    # Relación Many2one con Alumno
    alumno_id = fields.Many2one(
        'academia.alumno',
        string='Alumno',
        required=True,
        ondelete='restrict',
        tracking=True
    )
    
    # Relación Many2one con Sesión
    sesion_id = fields.Many2one(
        'academia.sesion',
        string='Sesión',
        required=True,
        ondelete='restrict',
        tracking=True
    )
    
    fecha_matricula = fields.Date(
        string='Fecha de Matrícula',
        required=True,
        default=fields.Date.today,
        tracking=True
    )
    
    # Flujo de estados: borrador -> confirmada -> pagada
    estado = fields.Selection([
        ('borrador', 'Borrador'),
        ('confirmada', 'Confirmada'),
        ('pagada', 'Pagada'),
        ('cancelada', 'Cancelada'),
    ], string='Estado', default='borrador', required=True, tracking=True)
    
    importe = fields.Float(
        string='Importe',
        required=True,
        default=0.0,
        tracking=True,
        help='Importe de la matrícula'
    )
    
    descuento = fields.Float(
        string='Descuento (%)',
        default=0.0,
        help='Porcentaje de descuento aplicado'
    )
    
    importe_final = fields.Float(
        string='Importe Final',
        compute='_compute_importe_final',
        store=True,
        help='Importe con descuento aplicado'
    )
    
    notas = fields.Text(
        string='Notas',
        help='Observaciones sobre la matrícula'
    )
    
    # Relación con Facturación (opcional)
    facturacion_id = fields.Many2one(
        'academia.facturacion',
        string='Factura',
        help='Factura asociada a esta matrícula'
    )
    
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code('academia.matricula') or 'Nuevo'
        return super(Matricula, self).create(vals_list)
    
    @api.depends('importe', 'descuento')
    def _compute_importe_final(self):
        for matricula in self:
            if matricula.descuento > 0:
                matricula.importe_final = matricula.importe * (1 - matricula.descuento / 100)
            else:
                matricula.importe_final = matricula.importe
    
    @api.constrains('descuento')
    def _check_descuento(self):
        for matricula in self:
            if matricula.descuento < 0 or matricula.descuento > 100:
                raise ValidationError('El descuento debe estar entre 0 y 100%.')
    
    @api.constrains('importe')
    def _check_importe(self):
        for matricula in self:
            if matricula.importe < 0:
                raise ValidationError('El importe no puede ser negativo.')
    
    @api.constrains('alumno_id', 'sesion_id')
    def _check_matricula_duplicada(self):
        """Evita que un alumno se matricule dos veces en la misma sesión"""
        for matricula in self:
            if matricula.alumno_id and matricula.sesion_id:
                duplicadas = self.search([
                    ('id', '!=', matricula.id),
                    ('alumno_id', '=', matricula.alumno_id.id),
                    ('sesion_id', '=', matricula.sesion_id.id),
                    ('estado', '!=', 'cancelada'),
                ])
                if duplicadas:
                    raise ValidationError(
                        f'El alumno {matricula.alumno_id.name} ya está matriculado en esta sesión.'
                    )
    
    def action_confirmar(self):
        """Confirmar matrícula (borrador -> confirmada)"""
        for matricula in self:
            if matricula.estado != 'borrador':
                raise ValidationError('Solo se pueden confirmar matrículas en borrador.')
            
            # Verificar que haya asientos disponibles
            if matricula.sesion_id.asientos_disponibles <= 0:
                raise ValidationError('No hay asientos disponibles en esta sesión.')
            
            matricula.write({'estado': 'confirmada'})
            
            # Añadir alumno a la sesión si no está
            if matricula.alumno_id not in matricula.sesion_id.alumno_ids:
                matricula.sesion_id.write({
                    'alumno_ids': [(4, matricula.alumno_id.id)]
                })
    
    def action_marcar_pagada(self):
        """Marcar como pagada (confirmada -> pagada)"""
        for matricula in self:
            if matricula.estado != 'confirmada':
                raise ValidationError('Solo se pueden marcar como pagadas matrículas confirmadas.')
            
            matricula.write({'estado': 'pagada'})
            
            # Opcional: crear factura automáticamente
            if not matricula.facturacion_id:
                factura = self.env['academia.facturacion'].create({
                    'alumno_id': matricula.alumno_id.id,
                    'cantidad': matricula.importe_final,
                    'concepto': f'Matrícula {matricula.name} - {matricula.sesion_id.name}',
                    'estado': 'pagada',
                    'metodo_pago': 'transferencia',
                })
                matricula.write({'facturacion_id': factura.id})
    
    def action_cancelar(self):
        """Cancelar matrícula"""
        for matricula in self:
            if matricula.estado == 'pagada':
                raise ValidationError('No se puede cancelar una matrícula ya pagada.')
            
            matricula.write({'estado': 'cancelada'})
            
            # Quitar alumno de la sesión
            if matricula.alumno_id in matricula.sesion_id.alumno_ids:
                matricula.sesion_id.write({
                    'alumno_ids': [(3, matricula.alumno_id.id)]
                })
    
    def action_volver_borrador(self):
        """Volver a borrador desde confirmada"""
        for matricula in self:
            if matricula.estado not in ['confirmada', 'cancelada']:
                raise ValidationError('Solo se pueden volver a borrador matrículas confirmadas o canceladas.')
            
            matricula.write({'estado': 'borrador'})
            
            # Quitar alumno de la sesión si está
            if matricula.estado == 'confirmada' and matricula.alumno_id in matricula.sesion_id.alumno_ids:
                matricula.sesion_id.write({
                    'alumno_ids': [(3, matricula.alumno_id.id)]
                })
