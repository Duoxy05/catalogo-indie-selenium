# Guion del video demostrativo (5–8 min)

**Antes de grabar:** cierra pestañas/ventanas innecesarias, deja la terminal visible junto al navegador y
activa la pausa entre acciones para que se vea todo:

```powershell
$env:DEMO_DELAY="0.7"      # Windows PowerShell   (Linux/Mac: export DEMO_DELAY=0.7)
```

| Min | Qué mostrar | Qué decir |
|-----|-------------|-----------|
| 0:00 | Tu cara/pantalla, nombre, matrícula | Presentación y objetivo de la tarea |
| 0:30 | Tablero de **Jira** (backlog con HU-01 a HU-05) y abrir una historia | Mostrar criterios de aceptación y rechazo |
| 1:30 | Repositorio **GitHub** y estructura de carpetas | Explicar `app.py`, `pages/` (Page Object), `tests/`, `capturas/`, `reportes/` |
| 2:30 | La aplicación abierta a mano (`python app.py`) | Mostrar login + CRUD rápidamente |
| 3:30 | Terminal: `pytest` (con el navegador visible) | Dejar correr las 36 pruebas; comentar camino feliz / negativa / límites |
| 6:00 | `reportes/reporte_pruebas.html` abierto en el navegador | Mostrar resumen, expandir un caso y ver su captura incrustada |
| 7:00 | Carpeta `capturas/` | Una imagen por escenario |
| 7:30 | Cierre | Resumen: 5 HU, 36 casos, reporte y capturas |

**Subida:** YouTube (visibilidad *Público* o *No listado*) u OneDrive con enlace «Cualquiera con el enlace puede ver».
**No** uses Google Drive. Abre el enlace en una ventana de incógnito para confirmar que se ve sin iniciar sesión.
