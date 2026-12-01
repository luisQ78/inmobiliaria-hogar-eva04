# Inmobiliaria Hogar – Django + MySQL/MariaDB (XAMPP)

CRUD de **Propiedades** con login JWT, sesiones persistentes en MySQL, API REST, Swagger y Postman.

## Puesta en marcha
1. Iniciar **Apache y MySQL** en XAMPP y crear la base con `sql/crear_base_de_datos.sql` (phpMyAdmin).
2. Instalar y migrar:
       python -m venv venv
       venv\Scripts\activate
       pip install -r requirements.txt
       python manage.py makemigrations propiedades
       python manage.py migrate
       python manage.py createsuperuser
       python manage.py runserver
3. Web: http://127.0.0.1:8000/ · Swagger: http://127.0.0.1:8000/api/docs/

Detalle de la evaluación en `GUIA_EVA04.md`.
