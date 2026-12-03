# Catálogo de juegos indie — Pruebas automatizadas con Selenium (Python)

Proyecto individual de **Programación III (ITLA)** · Tarea 4.
Aplicación web Flask con login y CRUD de juegos, automatizada con **Selenium WebDriver + pytest**
usando el patrón **Page Object**. Genera un **reporte HTML** con una **captura de pantalla por escenario**.

- Tablero Jira (historias de usuario): Jira: https://farmalote.atlassian.net/jira/software/projects/CIS/boards/35
Acceso: profesor con rol Lector; invitación enviada al monitor (edwintejadar@gmail.com).
- Video demostrativo: https://youtu.be/mDCTL-u7pog

## Estructura

```
├── app.py                    # Aplicación Flask (login + CRUD de juegos, SQLite)
├── templates/ static/        # Vistas y estilos
├── pages/                    # Page Objects
│   ├── base_page.py          #   esperas explícitas y acciones comunes
│   ├── login_page.py
│   ├── juegos_page.py        #   listado, búsqueda, editar, eliminar
│   └── formulario_page.py    #   formulario crear/editar
├── tests/
│   ├── conftest.py           # servidor, navegador, capturas automáticas, reporte
│   ├── datos.py              # datos de prueba
│   └── test_hu01 … test_hu05 # un archivo por historia de usuario
├── capturas/                 # PNG generado por cada escenario
├── reportes/reporte_pruebas.html
└── docs/                     # historias de usuario, CSV para Jira, guion del video
```

## Requisitos

- Python 3.10+
- Google Chrome instalado (Selenium Manager descarga el `chromedriver` automáticamente; requiere internet la primera vez)

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows   (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
```

## Ejecución

```bash
pytest                          # todas las pruebas (el navegador se ve)
HEADLESS=1 pytest               # sin ventana (PowerShell: $env:HEADLESS="1"; pytest)
pytest -m HU02                  # solo una historia
DEMO_DELAY=0.7 pytest           # con pausas, ideal para grabar el video
```

`pytest` levanta la app Flask sola (puerto 5055, base de datos temporal) y la apaga al terminar.
Para usar la app a mano: `python app.py` → http://127.0.0.1:5000 · usuario `admin` / clave `Admin123*`.

Resultados: `reportes/reporte_pruebas.html` y `capturas/*.png`.

## Matriz de pruebas

| Historia | Camino feliz | Negativas | Límites | Casos |
|----------|:-----------:|:---------:|:-------:|:-----:|
| HU-01 Iniciar sesión | ✔ | clave incorrecta, vacíos, acceso sin sesión | usuario máx. 50, clave de 1000 caracteres | 6 |
| HU-02 Crear juego | ✔ | título vacío, duplicado, año no numérico | título 100/101, año 1980/1979/actual/futuro | 10 |
| HU-03 Consultar/buscar | ✔ (2) | búsqueda sin coincidencias | lista vacía, `%`, `_`, SQLi, 200 caracteres | 8 |
| HU-04 Actualizar juego | ✔ | título vacío, duplicado con otro juego | título 100/101, horas 1/0/500/501 | 9 |
| HU-05 Eliminar juego | ✔ | cancelar confirmación | eliminar el último juego | 3 |
| **Total** | | | | **36** |

## Notas técnicas

- Solo Selenium WebDriver (no se usa Selenium IDE).
- Esperas explícitas (`WebDriverWait`), sin `sleep` fijos en la lógica de pruebas.
- Los datos previos de cada prueba se insertan con un endpoint disponible únicamente cuando la app se
  inicia con `APP_ENV=test`; la acción que se prueba siempre se ejecuta por la interfaz.
- Cada prueba es independiente: la tabla de juegos se vacía antes de cada una.
