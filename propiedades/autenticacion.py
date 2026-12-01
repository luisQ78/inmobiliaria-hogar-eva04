from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from .jwt_servicio import TokenError, validar_access


class JWTAuthentication(BaseAuthentication):
    """Lee 'Authorization: Bearer <access_token>' y valida el Access Token."""

    def authenticate(self, request):
        cabecera = request.headers.get("Authorization", "")
        if not cabecera:
            return None  # sin credenciales -> la permisión responde 401
        partes = cabecera.split()
        if len(partes) != 2 or partes[0].lower() != "bearer":
            raise AuthenticationFailed(
                {"detail": "Encabezado inválido. Use: Authorization: Bearer <access_token>",
                 "code": "encabezado_invalido"}
            )
        try:
            sesion = validar_access(partes[1])
        except TokenError as e:
            raise AuthenticationFailed({"detail": e.mensaje, "code": e.codigo})
        return (sesion.usuario, sesion)

    def authenticate_header(self, request):
        return 'Bearer realm="api"'
