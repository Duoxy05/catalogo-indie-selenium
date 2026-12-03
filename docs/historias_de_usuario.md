# Historias de usuario — Catálogo de juegos indie

> Este archivo es la fuente para crear el tablero en Jira. El entregable oficial es el **tablero de Jira**; aquí queda solo como respaldo.

## HU-01 · Iniciar sesión

**Como usuario quiero iniciar sesión con mi usuario y contraseña para acceder al sistema del catálogo de forma segura.**

**Criterios de aceptación**

- ✅ Con usuario «admin» y contraseña «Admin123*» el sistema redirige a /juegos y muestra «Bienvenido, admin».
- ✅ El campo usuario acepta como máximo 50 caracteres.

**Criterios de rechazo**

- ❌ Con contraseña incorrecta se muestra «Usuario o contraseña incorrectos.» y el usuario permanece en /login.
- ❌ Con campos vacíos se muestra «Usuario y contraseña son obligatorios.».
- ❌ Acceder a /juegos sin sesión redirige a /login.
- ❌ Una contraseña de 1000 caracteres se rechaza con el mensaje normal, sin error del servidor.

**Casos de prueba automatizados**

- `test_HU01_login_camino_feliz`
- `test_HU01_login_negativo_clave_incorrecta`
- `test_HU01_login_negativo_campos_vacios`
- `test_HU01_login_negativo_acceso_sin_sesion`
- `test_HU01_login_limite_usuario_maximo_50_caracteres`
- `test_HU01_login_limite_clave_muy_larga_no_rompe`

## HU-02 · Crear juego

**Como usuario autenticado quiero registrar un juego (título, desarrollador, año y horas) para mantener actualizada mi colección.**

**Criterios de aceptación**

- ✅ Con datos válidos se guarda, se muestra «Juego creado correctamente.» y el juego aparece en el listado.
- ✅ Título de exactamente 100 caracteres es aceptado.
- ✅ Año 1980 y año actual son aceptados.

**Criterios de rechazo**

- ❌ Título vacío: «El título es obligatorio.» y no se crea el juego.
- ❌ Título de 101 caracteres: «El título no puede superar 100 caracteres.».
- ❌ Año 1979 o año futuro: «El año debe estar entre 1980 y <año actual>.».
- ❌ Año no numérico: «El año debe ser un número entero.».
- ❌ Título + desarrollador repetidos (sin distinguir mayúsculas): «Ya existe un juego con ese título y desarrollador.».

**Casos de prueba automatizados**

- `test_HU02_crear_camino_feliz`
- `test_HU02_crear_negativo_titulo_vacio`
- `test_HU02_crear_negativo_juego_duplicado`
- `test_HU02_crear_negativo_anio_no_numerico`
- `test_HU02_crear_limite_longitud_titulo (2)`
- `test_HU02_crear_limite_anio (4)`

## HU-03 · Consultar y buscar juegos

**Como usuario quiero ver el listado de juegos y buscarlos por título o desarrollador para encontrarlos rápidamente.**

**Criterios de aceptación**

- ✅ El listado muestra todos los juegos con título, desarrollador, año y horas, y el total correcto.
- ✅ La búsqueda por título o desarrollador (sin distinguir mayúsculas) filtra el listado.

**Criterios de rechazo**

- ❌ Una búsqueda sin coincidencias muestra «No se encontraron juegos para «<texto>».» y ningún resultado.
- ❌ Con cero juegos se muestra «No hay juegos registrados todavía.».
- ❌ Los caracteres «%», «_», un intento de inyección SQL o un texto de 200 caracteres se tratan como texto literal (sin resultados ni error).

**Casos de prueba automatizados**

- `test_HU03_leer_camino_feliz_lista_todos`
- `test_HU03_leer_camino_feliz_buscar_por_titulo_y_desarrollador`
- `test_HU03_leer_negativo_busqueda_sin_coincidencias`
- `test_HU03_leer_limite_lista_vacia`
- `test_HU03_leer_limite_busquedas_especiales (4)`

## HU-04 · Actualizar juego

**Como usuario quiero editar los datos de un juego para corregir errores en su información.**

**Criterios de aceptación**

- ✅ El formulario de edición carga los datos actuales del juego.
- ✅ Al guardar cambios válidos se muestra «Juego actualizado correctamente.» y el listado refleja los nuevos datos.
- ✅ Título de 100 caracteres y horas entre 1 y 500 son aceptados.

**Criterios de rechazo**

- ❌ Título vacío: «El título es obligatorio.» y el juego conserva sus datos originales.
- ❌ Renombrar con el título+desarrollador de otro juego: «Ya existe un juego con ese título y desarrollador.».
- ❌ Título de 101 caracteres: «El título no puede superar 100 caracteres.».
- ❌ Horas de juego 0 o 501: «Las horas deben estar entre 1 y 500.».

**Casos de prueba automatizados**

- `test_HU04_actualizar_camino_feliz`
- `test_HU04_actualizar_negativo_titulo_vacio`
- `test_HU04_actualizar_negativo_duplicado_con_otro_juego`
- `test_HU04_actualizar_limite_longitud_titulo (2)`
- `test_HU04_actualizar_limite_horas (4)`

## HU-05 · Eliminar juego

**Como usuario quiero eliminar un juego para mantener mi colección ordenada.**

**Criterios de aceptación**

- ✅ Al pulsar «Eliminar» aparece un cuadro de confirmación; al aceptar, el juego desaparece, el total disminuye y se muestra «Juego eliminado correctamente.».
- ✅ Al eliminar el único juego, el listado queda vacío con el mensaje «No hay juegos registrados todavía.».

**Criterios de rechazo**

- ❌ Si el usuario cancela el cuadro de confirmación, el juego NO se elimina y no se muestra mensaje de éxito.

**Casos de prueba automatizados**

- `test_HU05_eliminar_camino_feliz_confirmando`
- `test_HU05_eliminar_negativo_cancelando`
- `test_HU05_eliminar_limite_ultimo_juego`
