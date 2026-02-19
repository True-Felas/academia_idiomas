# Academia de Idiomas - Módulo Odoo

## Descripción

Sistema completo de gestión para academias de idiomas que permite administrar cursos, sesiones, clases, alumnos, profesores y facturación.

## Modelos Creados

### 1. **Curso** (`academia.curso`)

Gestión de cursos de idiomas por niveles.

**Campos principales:**

- `name`: Título del curso
- `descripcion`: Descripción detallada
- `nivel`: A1, A2, B1, B2, C1, C2
- `precio`: Precio en euros
- `idioma`: Idioma del curso
- `duracion_horas`: Duración total en horas

### 2. **Sesión** (`academia.sesion`)

Períodos de impartición de un curso.

**Campos principales:**

- `curso_id`: Curso al que pertenece (Many2one)
- `fecha_inicio`: Fecha de inicio
- `duracion`: Duración en semanas
- `numero_asientos`: Capacidad máxima
- `estado`: programada, en_curso, finalizada, cancelada

### 3. **Alumno** (`academia.alumno`)

Registro de estudiantes.

**Campos principales:**

- `nombre`: Nombre del alumno
- `apellidos`: Apellidos
- `email`: Correo electrónico (único)
- `telefono`: Teléfono de contacto
- `fecha_nacimiento`: Fecha de nacimiento
- `dni`: DNI/NIE (único)

### 4. **Clase** (`academia.clase`)

Clases individuales programadas.

**Campos principales:**

- `sesion_id`: Sesión a la que pertenece (Many2one)
- `profesor_id`: Profesor que imparte (Many2one - relación uno a uno)
- `fecha`: Fecha de la clase
- `hora_inicio`: Hora de inicio
- `hora_fin`: Hora de finalización
- `aula`: Aula donde se imparte
- `grupo`: Identificador del grupo

### 5. **Facturación** (`academia.facturacion`)

Gestión de facturas y pagos.

**Campos principales:**

- `name`: Número de factura (auto-generado)
- `alumno_id`: Alumno facturado (Many2one)
- `cantidad`: Importe total
- `fecha_pago`: Fecha de pago
- `concepto`: Descripción
- `estado`: pendiente, pagada, vencida, cancelada

### 6. **Profesor** (`academia.profesor`)

Registro de profesores.

**Campos principales:**

- `nombre`: Nombre del profesor
- `apellidos`: Apellidos
- `titulacion`: Título o certificación
- `especialidad`: Idioma de especialización
- `email`: Correo electrónico (único)
- `anos_experiencia`: Años de experiencia

## Relaciones ORM Implementadas

### 🔗 Many2one (Muchos a Uno)

1. **Sesión → Curso**: Cada sesión pertenece a un curso
   - `sesion.curso_id` → `curso`
2. **Clase → Sesión**: Cada clase pertenece a una sesión
   - `clase.sesion_id` → `sesion`
3. **Clase → Profesor**: Cada clase es impartida por un profesor
   - `clase.profesor_id` → `profesor`
4. **Facturación → Alumno**: Cada factura pertenece a un alumno
   - `facturacion.alumno_id` → `alumno`

### 🔗 Many2many (Muchos a Muchos)

1. **Curso ↔ Profesor**: Un curso puede tener varios profesores y un profesor puede impartir varios cursos
   - `curso.profesor_ids` ↔ `profesor.curso_ids`
   - Tabla relación: `curso_profesor_rel`
2. **Sesión ↔ Alumno**: Una sesión puede tener varios alumnos y un alumno puede estar en varias sesiones
   - `sesion.alumno_ids` ↔ `alumno.sesion_ids`
   - Tabla relación: `sesion_alumno_rel`

### 🔗 One2many (Uno a Muchos) - Inversas

1. **Curso → Sesiones**: Un curso tiene múltiples sesiones
   - `curso.sesion_ids`
2. **Sesión → Clases**: Una sesión tiene múltiples clases
   - `sesion.clase_ids`
3. **Alumno → Facturas**: Un alumno tiene múltiples facturas
   - `alumno.facturacion_ids`
4. **Profesor → Clases**: Un profesor imparte múltiples clases
   - `profesor.clase_ids`

### 🔗 One2one (Uno a Uno) - Implementación práctica

La relación One2one está implementada de forma práctica en:

- **Clase → Profesor**: Cada clase es impartida por un único profesor en un momento dado
- Se valida que un profesor no pueda estar en dos clases simultáneamente

## Características Adicionales

### Validaciones

- Email válido con símbolo @
- Unicidad de emails y DNIs
- Precio positivo en cursos
- Control de capacidad de sesiones
- Validación de horarios de clase
- Control de disponibilidad de profesores

### Campos Calculados

- Número de sesiones por curso
- Asientos disponibles en sesiones
- Edad de alumnos
- Total facturado por alumno
- Horas impartidas por profesor
- Base imponible e IVA en facturas

### Seguimiento (Chatter)

Todos los modelos incluyen:

- Seguidores
- Actividades
- Mensajes
- Historial de cambios (tracking)

### Vistas Implementadas

- **Tree**: Listas de registros
- **Form**: Formularios detallados
- **Kanban**: Vista de tarjetas (Cursos)
- **Calendar**: Vista de calendario (Clases)

## Instalación

1. Copiar la carpeta `academia_idiomas` a la ruta de addons
2. Reiniciar el servidor Odoo
3. Actualizar lista de aplicaciones
4. Instalar el módulo "Academia de Idiomas"

## Uso

### Flujo de trabajo típico:

1. Crear **Profesores** con sus titulaciones
2. Crear **Cursos** y asignar profesores
3. Crear **Sesiones** para los cursos con fechas
4. Registrar **Alumnos**
5. Inscribir alumnos en sesiones
6. Programar **Clases** dentro de las sesiones
7. Generar **Facturas** para los alumnos

## Estructura de Archivos

```
academia_idiomas/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── curso.py          # Modelo Curso
│   ├── sesion.py         # Modelo Sesión
│   ├── alumno.py         # Modelo Alumno
│   ├── clase.py          # Modelo Clase
│   ├── facturacion.py    # Modelo Facturación
│   └── profesor.py       # Modelo Profesor
├── views/
│   ├── curso_views.xml
│   ├── sesion_views.xml
│   ├── alumno_views.xml
│   ├── clase_views.xml
│   ├── facturacion_views.xml
│   ├── profesor_views.xml
│   └── menu_views.xml
└── security/
    └── ir.model.access.csv
```

## Menús

- **Academia de Idiomas**
  - **Cursos**
    - Cursos
    - Sesiones
    - Clases
  - **Personas**
    - Alumnos
    - Profesores
  - **Facturación**
    - Facturas

## Autor

Tu Nombre

## Versión

1.0

## Licencia

LGPL-3
