# EVA04 – JWT, sesiones persistentes, decorador, Swagger y Postman

## 1. Puesta en marcha
    pip install -r requirements.txt
    python manage.py makemigrations propiedades     # crea la migración de la tabla `sesion`
    python manage.py migrate
    python manage.py createsuperuser                # si aún no tienes usuario
    python manage.py runserver

Con MySQL (XAMPP) iniciado. Después revisa en phpMyAdmin la tabla `sesion`.

## 2. Qué se agregó
| Requisito | Dónde está |
|---|---|
| Access y Refresh Token (JWT) | `propiedades/jwt_servicio.py` |
| Tabla de sesiones | modelo `Sesion` en `models.py` (tabla `sesion`) |
| Sesión persistente (cookie) | cookies HttpOnly con `max_age` (7 días) en `jwt_servicio.py` |
| Decorador personalizado | `propiedades/decoradores.py` → `@sesion_requerida` (usa `functools.wraps`) |
| Login / logout / revocar sesiones | `views.py`, `login.html`, `sesiones.html` |
| Autenticación de la API | `propiedades/autenticacion.py` (`Authorization: Bearer <access>`) |
| Endpoints de autenticación | `propiedades/api_auth.py` |
| CRUD de la API (GET, POST, PUT, DELETE) | `propiedades/api_views.py` |
| Swagger / OpenAPI | `drf-spectacular` → http://127.0.0.1:8000/api/docs/ |
| Postman | `postman/Inmobiliaria_JWT.postman_collection.json` |
| Prueba por consola | `probar_api.py` |

## 3. Cómo funciona
**Login web:** se validan las credenciales, se crea una fila en `sesion` y se generan un Access Token (15 min)
y un Refresh Token (7 días). Ambos van en cookies HttpOnly con `max_age`, por eso la sesión sigue
aunque se cierre el navegador, hasta que expire o se cierre/revoque.

**Decorador `@sesion_requerida`:** en cada vista protegida
1. valida el access de la cookie y que su sesión siga vigente en la tabla;
2. si el access expiró, usa el refresh para emitir uno nuevo;
3. si no hay sesión válida, borra las cookies y redirige a `/login/`.

**Logout / revocación:** marca `activa = False` y `revocada_en` en la tabla. Como cada validación consulta
la tabla, los tokens de esa sesión dejan de funcionar al instante.

**API:** `POST /api/auth/login/` entrega `access` y `refresh`; los endpoints protegidos exigen
`Authorization: Bearer <access>`. `POST /api/auth/refresh/` renueva el access; `POST /api/auth/verify/`
valida un token; `POST /api/auth/logout/` revoca la sesión.

## 4. Endpoints
| Método | URL | Protegido |
|---|---|---|
| POST | /api/auth/login/ | No |
| POST | /api/auth/refresh/ | No (usa el refresh) |
| POST | /api/auth/verify/ | No |
| POST | /api/auth/logout/ | Sí |
| GET | /api/propiedades/ | Sí |
| GET | /api/propiedades/<id>/ | Sí |
| POST | /api/propiedades/ | Sí |
| PUT | /api/propiedades/<id>/ | Sí |
| DELETE | /api/propiedades/<id>/ | Sí |

PATCH está deshabilitado. Códigos: 200, 201, 204, 400, 401 (token ausente, inválido, expirado o sesión revocada), 404, 405.

## 5. Probar
- **Swagger:** abre /api/docs/, ejecuta `POST /api/auth/login/`, copia `access`, pulsa **Authorize** y pégalo.
- **Postman:** Import → el archivo de `postman/`. Cambia las variables `usuario` y `clave` y ejecuta las carpetas en orden.
- **Consola:** `python probar_api.py USUARIO CONTRASEÑA`.
- **Sesión persistente:** inicia sesión, cierra todo el navegador, ábrelo y entra a http://127.0.0.1:8000/ sin volver a iniciar sesión.
- **Expiración:** para demostrarla rápido, pon `JWT_ACCESS_MINUTOS = 1` en `settings.py` y espera 1 minuto.

## 6. Seguridad y HTTPS
| Elemento | Cómo se protege |
|---|---|
| Contraseñas | Hash PBKDF2 de Django (nunca texto plano). |
| Tokens JWT | Firmados con HMAC-SHA256 y `SECRET_KEY`: no se pueden falsificar ni modificar. No llevan datos sensibles. |
| Cookies | `HttpOnly` (JavaScript no las lee), `SameSite=Lax` y `Secure` cuando se usa HTTPS. |
| Tráfico | HTTPS cifra la comunicación entre navegador y servidor. |

**Probar con HTTPS en local**
    pip install -r requirements-https.txt
    # PowerShell:
    $env:USAR_HTTPS="1"
    python manage.py runsslserver
Abrir https://127.0.0.1:8000/ (el navegador avisa por el certificado autofirmado: Avanzado → Continuar).
- Swagger: https://127.0.0.1:8000/api/docs/
- Postman: cambiar `baseUrl` a `https://127.0.0.1:8000` y desactivar *Settings → SSL certificate verification*.
- Consola (PowerShell): `$env:API_BASE="https://127.0.0.1:8000/api"; python probar_api.py USUARIO CLAVE`

Sin la variable `USAR_HTTPS=1` todo funciona igual por HTTP (las cookies no llevan `Secure`).

## 7. Git (por integrante)
    git checkout main && git pull
    git checkout -b feature/<integrante-a>-jwt-sesiones      # modelo Sesion, jwt_servicio, decorador, login web
    git add . && git commit -m "Agrega modelo Sesion, JWT y decorador de sesión"
    git push -u origin feature/<integrante-a>-jwt-sesiones

    git checkout main
    git checkout -b feature/<integrante-b>-api-swagger-postman   # api_auth, api_views, Swagger, colección Postman
    git add . && git commit -m "Agrega API con JWT, Swagger y colección Postman"
    git push -u origin feature/<integrante-b>-api-swagger-postman

    git checkout main
    git merge feature/<integrante-a>-jwt-sesiones
    git merge feature/<integrante-b>-api-swagger-postman    # resolver conflictos (settings.py, urls.py) y git commit
    git push origin main
