# Guía Git para trabajo en pareja

Cada integrante debe tener su propia rama y commits propios.

## Configuración inicial (cada uno, con su nombre real)
    git config user.name "Nombre Apellido"
    git config user.email "correo@ejemplo.com"

## Flujo sugerido
1. Integrante A crea el repo en GitHub, sube `main` y agrega a B como colaborador.
2. Cada uno trabaja en su rama:
       git checkout -b feature/integrante-a-modelos-listado
       git checkout -b feature/integrante-b-formularios-validaciones
3. Commits pequeños y descriptivos:
       git add .
       git commit -m "Agrega formulario de edición con validaciones"
       git push -u origin feature/integrante-b-formularios-validaciones
4. Pull Request hacia `main` y revisión del otro integrante.

## Reparto de trabajo sugerido
| Integrante A | Integrante B |
|---|---|
| models.py, migraciones, settings (MySQL) | forms.py y validaciones |
| views: inicio, listar, detalle | views: crear, editar, eliminar |
| templates: base, inicio, listar, detalle | templates: crear, editar, eliminar, _campos |

## Para la defensa
    git log --oneline --author="Tu Nombre"
    git branch -a


> Para la EVA04 usa los comandos de `GUIA_EVA04.md` (sección 6): una rama por integrante y merge a `main`.
