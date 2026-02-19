from odoo import models, fields, api
from odoo.exceptions import ValidationError


class Facturacion(models.Model):
    _name = 'academia.facturacion'
    _description = 'Facturación'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'fecha_pago desc'

    name = fields.Char(
        string='Número de Factura',
        required=True,
        copy=False,
        readonly=True,
        default='Nuevo',
        tracking=True
    )
    
    # Relación Many2one con Alumno (una factura pertenece a un alumno)
    alumno_id = fields.Many2one(
        'academia.alumno',
        string='Alumno',
        required=True,
        ondelete='restrict',
        tracking=True
    )
    
    cantidad = fields.Float(
        string='Cantidad',
        required=True,
        default=0.0,
        tracking=True,
        help='Importe de la factura en euros'
    )
    
    fecha_pago = fields.Date(
        string='Fecha de Pago',
        required=True,
        default=fields.Date.today,
        tracking=True
    )
    
    fecha_emision = fields.Date(
        string='Fecha de Emisión',
        default=fields.Date.today,
        tracking=True
    )
    
    fecha_vencimiento = fields.Date(
        string='Fecha de Vencimiento',
        tracking=True
    )
    
    concepto = fields.Text(
        string='Concepto',
        required=True,
        tracking=True,
        help='Descripción del concepto de la factura'
    )
    
    # Relación Many2one opcional con Sesion
    sesion_id = fields.Many2one(
        'academia.sesion',
        string='Sesión',
        help='Sesión relacionada con esta factura'
    )
    
    estado = fields.Selection([
        ('pendiente', 'Pendiente'),
        ('pagada', 'Pagada'),
        ('vencida', 'Vencida'),
        ('cancelada', 'Cancelada'),
    ], string='Estado', default='pendiente', tracking=True)
    
    metodo_pago = fields.Selection([
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
        ('domiciliacion', 'Domiciliación'),
        ('otro', 'Otro'),
    ], string='Método de Pago', tracking=True)
    
    notas = fields.Text(
        string='Notas',
        help='Notas adicionales sobre la factura'
    )
    
    iva = fields.Float(
        string='IVA (%)',
        default=21.0
    )
    
    base_imponible = fields.Float(
        string='Base Imponible',
        compute='_compute_base_imponible',
        store=True
    )
    
    importe_iva = fields.Float(
        string='Importe IVA',
        compute='_compute_importe_iva',
        store=True
    )
    
    @api.model
    def create(self, vals_list):
        # Odoo 19: create receives a list of dictionaries
        if not isinstance(vals_list, list):
            vals_list = [vals_list]
        
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code('academia.facturacion') or 'Nuevo'
        
        return super(Facturacion, self).create(vals_list)
    
    @api.depends('cantidad', 'iva')
    def _compute_base_imponible(self):
        for factura in self:
            if factura.iva > 0:
                factura.base_imponible = factura.cantidad / (1 + factura.iva / 100)
            else:
                factura.base_imponible = factura.cantidad
    
    @api.depends('base_imponible', 'iva')
    def _compute_importe_iva(self):
        for factura in self:
            factura.importe_iva = factura.base_imponible * (factura.iva / 100)
    
    @api.constrains('cantidad')
    def _check_cantidad(self):
        for factura in self:
            if factura.cantidad <= 0:
                raise ValidationError('La cantidad debe ser mayor que cero.')
    
    @api.constrains('fecha_vencimiento', 'fecha_emision')
    def _check_fechas(self):
        for factura in self:
            if factura.fecha_vencimiento and factura.fecha_emision:
                if factura.fecha_vencimiento < factura.fecha_emision:
                    raise ValidationError(
                        'La fecha de vencimiento no puede ser anterior a la fecha de emisión.'
                    )
    
    def action_marcar_pagada(self):
        """Acción para marcar la factura como pagada"""
        self.ensure_one()
        self.write({
            'estado': 'pagada',
            'fecha_pago': fields.Date.today()
        })
    
    def action_marcar_vencida(self):
        """Acción para marcar la factura como vencida"""
        self.ensure_one()
        self.write({'estado': 'vencida'})
