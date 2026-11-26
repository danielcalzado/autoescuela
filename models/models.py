# -*- coding: utf-8 -*-
from dateutil.relativedelta import relativedelta

from odoo import api, fields, models, _


class Autoescuela(models.Model):
    _name = 'autoescuela.autoescuela'
    _description = 'Permite definir las características de una autoescuela'

    name = fields.Char('Nombre de la autoescuela', required=True)
    domicilio = fields.Char('Domicilio')
    localidad = fields.Char('Localidad')
    provincia = fields.Char('Provincia')
    contacto = fields.Char('Contacto')
    # Misma tabla intermedia que Examen.autoescuela_ids, con las columnas invertidas
    examen_ids = fields.Many2many(
        'autoescuela.examen', 'autoescuela_autoescuela_autoescuela_examen_rel',
        'autoescuela_autoescuela_id', 'autoescuela_examen_id', string='Exámenes')
    profesor_ids = fields.One2many(
        'autoescuela.profesor', 'autoescuela_id', string='Profesores asignados')
    alumno_ids = fields.One2many(
        'autoescuela.alumno', 'autoescuela_id', string='Alumnos matriculados')


class Profesor(models.Model):
    _name = 'autoescuela.profesor'
    _description = 'Permite definir las características de un profesor de autoescuela'

    name = fields.Char('Nombre del profesor', required=True)
    dni = fields.Char('DNI del profesor', required=True)
    coche = fields.Char('Coche del profesor')
    matricula = fields.Char('Matrícula del coche')
    autoescuela_id = fields.Many2one('autoescuela.autoescuela', string='Autoescuela asignada')
    incorporacion = fields.Date('Fecha de incorporación')
    # Sin store=True: depende de la fecha de hoy y guardado se quedaría desfasado
    antiguedad = fields.Integer('Antigüedad', compute='_compute_antiguedad')
    alumno_ids = fields.One2many(
        'autoescuela.alumno', 'profesor_id', string='Alumnos del profesor')

    _sql_constraints = [
        ('dni_unico', 'UNIQUE(dni)', 'Ya existe un profesor con ese DNI.'),
    ]

    @api.depends('incorporacion')
    def _compute_antiguedad(self):
        hoy = fields.Date.context_today(self)
        for profesor in self:
            if profesor.incorporacion:
                profesor.antiguedad = relativedelta(hoy, profesor.incorporacion).years
            else:
                profesor.antiguedad = 0


class Alumno(models.Model):
    _name = 'autoescuela.alumno'
    _description = 'Permite definir las características de un alumno'

    name = fields.Char('Nombre del alumno', required=True)
    dni = fields.Char('DNI del alumno', required=True)
    domicilio = fields.Char('Domicilio')
    matricula = fields.Char('Número de matrícula')
    autoescuela_id = fields.Many2one('autoescuela.autoescuela', string='Autoescuela')
    profesor_id = fields.Many2one('autoescuela.profesor', string='Profesor habitual')
    examen_ids = fields.One2many('autoescuela.examen', 'alumno_id', string='Exámenes')

    _sql_constraints = [
        ('matricula_unica', 'UNIQUE(matricula)',
         'Ya existe un alumno con ese número de matrícula.'),
    ]


class Examen(models.Model):
    _name = 'autoescuela.examen'
    _description = ('Permite definir las características de un examen de conducir '
                    'realizado o pendiente de realizar')

    name = fields.Char('Código del Examen', default=lambda self: _('Autogenerado'),
                       copy=False, readonly=True)
    fecha = fields.Date('Fecha del Examen')
    autoescuela_ids = fields.Many2many(
        'autoescuela.autoescuela', 'autoescuela_autoescuela_autoescuela_examen_rel',
        'autoescuela_examen_id', 'autoescuela_autoescuela_id',
        string='Autoescuelas Asociadas')
    alumno_id = fields.Many2one(
        'autoescuela.alumno', string='Alumno a Examinar o Ya Examinado', required=True)
    moneda_id = fields.Many2one(
        'res.currency', string='Moneda', default=lambda self: self.env.ref('base.EUR'))
    precio = fields.Monetary(string='Precio del Examen', currency_field='moneda_id')
    clases = fields.Integer('Número de clases')
    carnet = fields.Char(
        'Tipo de Carnet', required=True,
        help='AM = Ciclomotores (hasta 50 cc), '
             'A1 = Motocicletas (potencia máxima 11 kW), '
             'A2 = Motocicletas (potencia máxima 35 kW), '
             'A = Motocicletas y triciclos de motor, '
             'B = Automóviles (MMA hasta 3.500 kg)')
    aprobado = fields.Boolean('Aprobado')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Autogenerado')) == _('Autogenerado'):
                vals['name'] = self.env['ir.sequence'].next_by_code('autoescuela.examen')
        return super().create(vals_list)

    # En Odoo 17 el texto del registro (calendario incluido) se define aquí, no en name_get
    @api.depends('name', 'carnet')
    def _compute_display_name(self):
        for examen in self:
            examen.display_name = 'Código Examen: %s - Carnet: %s' % (
                examen.name, examen.carnet or '')