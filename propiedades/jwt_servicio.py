"""Lógica de JWT (Access y Refresh), sesiones en base de datos y cookies."""
import uuid
from datetime import timedelta

import jwt
from django.conf import settings
from django.utils import timezone

from .models import Sesion

ALGORITMO = "HS256"


class TokenError(Exception):
    """Error de validación de token, con un código para identificar la causa."""

    def __init__(self, mensaje, codigo):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo


# ---------- creación ----------
def _firmar(sesion, tipo, duracion, jti):
    ahora = timezone.now()
    payload = {
        "sub": str(sesion.usuario_id),   # usuario
        "sid": sesion.pk,                # id de la sesión en la tabla
        "jti": jti,                      # identificador único del token
        "type": tipo,                    # "access" o "refresh"
        "iat": ahora,
        "exp": ahora + duracion,
    }
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=ALGORITMO)


def generar_access(sesion):
    sesion.access_jti = str(uuid.uuid4())
    sesion.ultimo_acceso = timezone.now()
    sesion.save(update_fields=["access_jti", "ultimo_acceso"])
    return _firmar(sesion, "access", timedelta(minutes=settings.JWT_ACCESS_MINUTOS), sesion.access_jti)


def crear_sesion(usuario, request, origen="web"):
    """Registra la sesión en MySQL y devuelve (sesion, access, refresh)."""
    sesion = Sesion.objects.create(
        usuario=usuario,
        refresh_jti=str(uuid.uuid4()),
        access_jti=str(uuid.uuid4()),
        origen=origen,
        ip=request.META.get("REMOTE_ADDR"),
        user_agent=request.META.get("HTTP_USER_AGENT", "")[:255],
        expira_en=timezone.now() + timedelta(days=settings.JWT_REFRESH_DIAS),
    )
    refresh = _firmar(sesion, "refresh", timedelta(days=settings.JWT_REFRESH_DIAS), sesion.refresh_jti)
    access = generar_access(sesion)
    return sesion, access, refresh


# ---------- validación ----------
def decodificar(token, tipo=None):
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITMO])
    except jwt.ExpiredSignatureError:
        raise TokenError("El token ha expirado.", "token_expirado")
    except jwt.InvalidTokenError:
        raise TokenError("El token es inválido.", "token_invalido")
    if tipo and payload.get("type") != tipo:
        raise TokenError(f"Se esperaba un token de tipo {tipo}.", "tipo_incorrecto")
    return payload


def _sesion_desde_payload(payload):
    try:
        sesion = Sesion.objects.select_related("usuario").get(
            pk=payload["sid"], usuario_id=payload["sub"]
        )
    except (Sesion.DoesNotExist, KeyError, ValueError):
        raise TokenError("La sesión del token no existe.", "sesion_inexistente")
    if not sesion.vigente():
        raise TokenError("La sesión fue cerrada, revocada o expiró.", "sesion_revocada")
    if not sesion.usuario.is_active:
        raise TokenError("El usuario está inactivo.", "usuario_inactivo")
    return sesion


def validar_access(token):
    """Devuelve la sesión si el Access Token es válido y su sesión sigue vigente."""
    return _sesion_desde_payload(decodificar(token, "access"))


def _validar_refresh(token):
    payload = decodificar(token, "refresh")
    sesion = _sesion_desde_payload(payload)
    if payload.get("jti") != sesion.refresh_jti:
        raise TokenError("El refresh token no corresponde a la sesión.", "refresh_invalido")
    return sesion


def renovar_access(refresh_token):
    """Valida el Refresh Token y entrega (sesion, nuevo_access)."""
    sesion = _validar_refresh(refresh_token)
    return sesion, generar_access(sesion)


def verificar(token):
    """Valida cualquier token (access o refresh). Devuelve (sesion, payload)."""
    payload = decodificar(token)
    if payload.get("type") == "refresh":
        return _validar_refresh(token), payload
    return _sesion_desde_payload(payload), payload


# ---------- cookies (web) ----------
def poner_cookie_access(respuesta, access):
    respuesta.set_cookie(
        settings.COOKIE_ACCESS, access,
        max_age=settings.JWT_ACCESS_MINUTOS * 60, httponly=True, samesite="Lax",
        secure=settings.COOKIE_SECURE,
    )


def poner_cookies(respuesta, access, refresh):
    """Cookies persistentes: siguen existiendo aunque se cierre el navegador."""
    poner_cookie_access(respuesta, access)
    respuesta.set_cookie(
        settings.COOKIE_REFRESH, refresh,
        max_age=settings.JWT_REFRESH_DIAS * 86400, httponly=True, samesite="Lax",
        secure=settings.COOKIE_SECURE,
    )


def borrar_cookies(respuesta):
    respuesta.delete_cookie(settings.COOKIE_ACCESS)
    respuesta.delete_cookie(settings.COOKIE_REFRESH)
