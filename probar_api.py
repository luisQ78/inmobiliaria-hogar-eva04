"""
Prueba de la API con JWT (solo librería estándar).
Uso:  python probar_api.py USUARIO CONTRASEÑA
Requiere el servidor corriendo: python manage.py runserver
"""
import json
import os
import ssl
import sys
import urllib.error
import urllib.request

BASE = os.environ.get("API_BASE", "http://127.0.0.1:8000/api")
# Con HTTPS local (certificado autofirmado) no se verifica el certificado
CONTEXTO = ssl._create_unverified_context() if BASE.startswith("https") else None


def llamar(metodo, ruta, datos=None, token=None):
    cuerpo = json.dumps(datos).encode() if datos is not None else None
    req = urllib.request.Request(BASE + ruta, data=cuerpo, method=metodo)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, context=CONTEXTO) as r:
            texto = r.read().decode()
            return r.status, (json.loads(texto) if texto else None)
    except urllib.error.HTTPError as e:
        texto = e.read().decode()
        try:
            return e.code, json.loads(texto)
        except ValueError:
            return e.code, texto


def mostrar(titulo, resultado):
    print(f"\n=== {titulo} -> HTTP {resultado[0]}")
    print(json.dumps(resultado[1], indent=2, ensure_ascii=False) if resultado[1] is not None else "(sin contenido)")


usuario, clave = sys.argv[1], sys.argv[2]

estado, resp = llamar("POST", "/auth/login/", {"username": usuario, "password": clave})
mostrar("LOGIN (access + refresh)", (estado, resp))
access, refresh = resp["access"], resp["refresh"]

mostrar("LOGIN con clave incorrecta (401)", llamar("POST", "/auth/login/", {"username": usuario, "password": "x"}))
mostrar("GET sin token (401)", llamar("GET", "/propiedades/"))
mostrar("GET con token inválido (401)", llamar("GET", "/propiedades/", token="token.falso.invalido"))
mostrar("VERIFY access (200)", llamar("POST", "/auth/verify/", {"token": access}))

nueva = {
    "titulo": "Casa en Ñuñoa", "tipo": "casa", "operacion": "venta",
    "direccion": "Av. Irarrázaval 1234", "ciudad": "Santiago", "precio": "150000000",
    "habitaciones": 3, "banos": 2, "area_m2": "120.50", "anio_construccion": 2010,
    "estado": "disponible", "correo_contacto": "ventas@inmobiliaria.cl",
    "descripcion": "Casa de prueba creada desde la API",
}
estado, creada = llamar("POST", "/propiedades/", nueva, access)
mostrar("POST crear (201)", (estado, creada))
pk = creada["id"]

mostrar("GET listar (200)", llamar("GET", "/propiedades/", token=access))
mostrar("GET por ID (200)", llamar("GET", f"/propiedades/{pk}/", token=access))

nueva["precio"] = "160000000"
nueva["estado"] = "reservada"
mostrar("PUT actualizar (200)", llamar("PUT", f"/propiedades/{pk}/", nueva, access))

invalida = dict(nueva, precio="-5", correo_contacto="no-es-correo", anio_construccion=1500)
mostrar("POST datos inválidos (400)", llamar("POST", "/propiedades/", invalida, access))

mostrar("DELETE eliminar (204)", llamar("DELETE", f"/propiedades/{pk}/", token=access))
mostrar("GET ID inexistente (404)", llamar("GET", f"/propiedades/{pk}/", token=access))

estado, nuevo = llamar("POST", "/auth/refresh/", {"refresh": refresh})
mostrar("REFRESH -> nuevo access (200)", (estado, nuevo))
mostrar("REFRESH con un access en vez de refresh (401)", llamar("POST", "/auth/refresh/", {"refresh": access}))

mostrar("LOGOUT (200)", llamar("POST", "/auth/logout/", token=nuevo["access"]))
mostrar("GET con access de sesión revocada (401)", llamar("GET", "/propiedades/", token=nuevo["access"]))
mostrar("REFRESH con sesión revocada (401)", llamar("POST", "/auth/refresh/", {"refresh": refresh}))
