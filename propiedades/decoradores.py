from functools import wraps
from urllib.parse import quote

from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect
from django.urls import reverse

from .jwt_servicio import (
    TokenError, borrar_cookies, poner_cookie_access, renovar_access, validar_access,
)


def _sesion_desde_cookies(request):
    """Devuelve (sesion, nuevo_access). Renueva el access con el refresh si hace falta."""
    access = request.COOKIES.get(settings.COOKIE_ACCESS)
    if access:
        try:
            return validar_access(access), None
        except TokenError:
            pass
    refresh = request.COOKIES.get(settings.COOKIE_REFRESH)
    if refresh:
        try:
            return renovar_access(refresh)
        except TokenError:
            pass
    return None, None


def sesion_requerida(vista):
    """Decorador (wrapper): solo deja pasar si existe una sesión válida; si no, redirige al login."""

    @wraps(vista)
    def envoltura(request, *args, **kwargs):
        sesion, nuevo_access = _sesion_desde_cookies(request)
        if sesion is None:
            messages.warning(request, "Debes iniciar sesión para continuar.")
            respuesta = redirect(f"{reverse('login')}?next={quote(request.get_full_path())}")
            borrar_cookies(respuesta)
            return respuesta

        request.sesion = sesion
        request.user = sesion.usuario
        respuesta = vista(request, *args, **kwargs)
        if nuevo_access and sesion.activa:
            poner_cookie_access(respuesta, nuevo_access)
        return respuesta

    return envoltura
