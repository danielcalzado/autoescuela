# -*- coding: utf-8 -*-
{
    'name': 'Autoescuela',
    'summary': 'Gestión de autoescuelas, profesores, alumnos y exámenes',
    'version': '17.0.1.0.0',
    'license': 'LGPL-3',
    'depends': ['base'],
    'data': [
        'security/security.xml',
        'security/ir.model.access.csv',
        'data/autoescuela_sequence.xml',
        'views/autoescuela_menus.xml',
    ],
    'application': True,
    'installable': True,
}