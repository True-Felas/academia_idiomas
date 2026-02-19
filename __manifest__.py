{
    'name': 'Academia de Idiomas',
    'version': '1.0',
    'category': 'Education',
    'summary': 'Gestión de cursos de idiomas, alumnos, profesores y facturación',
    'description': """
        Sistema completo para gestión de academia de idiomas que incluye:
        - Gestión de cursos por niveles (A1, A2, B1, B2, C1, C2)
        - Sesiones y clases programadas
        - Gestión de alumnos y profesores
        - Control de facturación
        - Relaciones ORM: Many2one, Many2many, One2one
    """,
    'author': 'Tu Nombre',
    'license': 'LGPL-3',
    'depends': ['base', 'mail'],
    'data': [
        'security/ir.model.access.csv',
        'views/curso_views.xml',
        'views/sesion_views.xml',
        'views/alumno_views.xml',
        'views/clase_views.xml',
        'views/matricula_views.xml',
        'views/facturacion_views.xml',
        'views/profesor_views.xml',
        'views/menu_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
