from datetime import datetime, timezone as dt_timezone

from django.conf import settings
from django.contrib.auth import authenticate
from drf_spectacular.utils import OpenApiResponse, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .jwt_servicio import TokenError, crear_sesion, renovar_access, verificar
from .serializers import (
    AccessSerializer, ErrorSerializer, LoginSerializer, MensajeSerializer,
    RefreshSerializer, TokensSerializer, VerificarRespuestaSerializer, VerificarSerializer,
)

TAG = ["Autenticación JWT"]


def _error(e, codigo_http=status.HTTP_401_UNAUTHORIZED):
    return Response({"detail": e.mensaje, "code": e.codigo}, status=codigo_http)


class LoginAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        tags=TAG, summary="Iniciar sesión y obtener Access y Refresh Token",
        request=LoginSerializer,
        responses={200: TokensSerializer, 400: ErrorSerializer, 401: ErrorSerializer},
    )
    def post(self, request):
        datos = LoginSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        usuario = authenticate(
            username=datos.validated_data["username"], password=datos.validated_data["password"]
        )
        if usuario is None or not usuario.is_active:
            return Response(
                {"detail": "Credenciales inválidas.", "code": "credenciales_invalidas"},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        sesion, access, refresh = crear_sesion(usuario, request, origen="api")
        return Response({
            "access": access, "refresh": refresh, "token_type": "Bearer",
            "expires_in": settings.JWT_ACCESS_MINUTOS * 60, "sesion_id": sesion.pk,
        })


class RefreshAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        tags=TAG, summary="Renovar el Access Token con el Refresh Token",
        request=RefreshSerializer,
        responses={200: AccessSerializer, 400: ErrorSerializer, 401: ErrorSerializer},
    )
    def post(self, request):
        datos = RefreshSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        try:
            _, access = renovar_access(datos.validated_data["refresh"])
        except TokenError as e:
            return _error(e)
        return Response({
            "access": access, "token_type": "Bearer",
            "expires_in": settings.JWT_ACCESS_MINUTOS * 60,
        })


class VerificarAPIView(APIView):
    authentication_classes = []
    permission_classes = [AllowAny]

    @extend_schema(
        tags=TAG, summary="Verificar si un token es válido",
        request=VerificarSerializer,
        responses={200: VerificarRespuestaSerializer, 400: ErrorSerializer, 401: ErrorSerializer},
    )
    def post(self, request):
        datos = VerificarSerializer(data=request.data)
        datos.is_valid(raise_exception=True)
        try:
            sesion, payload = verificar(datos.validated_data["token"])
        except TokenError as e:
            return _error(e)
        return Response({
            "valido": True, "tipo": payload["type"], "usuario": sesion.usuario.username,
            "sesion_id": sesion.pk,
            "expira": datetime.fromtimestamp(payload["exp"], tz=dt_timezone.utc),
        })


class LogoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(
        tags=TAG, summary="Cerrar sesión (revoca la sesión y sus tokens)",
        request=None,
        responses={200: MensajeSerializer, 401: ErrorSerializer},
    )
    def post(self, request):
        request.auth.revocar()   # request.auth es la Sesion
        return Response({"detail": "Sesión cerrada. Los tokens ya no son válidos."})
