from rest_framework import serializers
from .models import Propiedad


class PropiedadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Propiedad
        fields = [
            "id", "titulo", "tipo", "operacion", "direccion", "ciudad", "precio",
            "habitaciones", "banos", "area_m2", "anio_construccion",
            "estado", "correo_contacto", "descripcion", "fecha_registro",
        ]
        read_only_fields = ["id", "fecha_registro"]

    def validate_titulo(self, valor):
        valor = valor.strip()
        if len(valor) < 5:
            raise serializers.ValidationError("El título debe tener al menos 5 caracteres.")
        return valor

    def validate_habitaciones(self, valor):
        if valor > 50:
            raise serializers.ValidationError("Cantidad de habitaciones no válida.")
        return valor


# ---------- Serializers de autenticación (también alimentan Swagger) ----------
class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(help_text="Nombre de usuario")
    password = serializers.CharField(write_only=True, style={"input_type": "password"})


class TokensSerializer(serializers.Serializer):
    access = serializers.CharField(help_text="Access Token (corta duración)")
    refresh = serializers.CharField(help_text="Refresh Token (larga duración)")
    token_type = serializers.CharField(default="Bearer")
    expires_in = serializers.IntegerField(help_text="Segundos de vida del access")
    sesion_id = serializers.IntegerField()


class RefreshSerializer(serializers.Serializer):
    refresh = serializers.CharField(help_text="Refresh Token obtenido en el login")


class AccessSerializer(serializers.Serializer):
    access = serializers.CharField()
    token_type = serializers.CharField(default="Bearer")
    expires_in = serializers.IntegerField()


class VerificarSerializer(serializers.Serializer):
    token = serializers.CharField(help_text="Access o Refresh Token a verificar")


class VerificarRespuestaSerializer(serializers.Serializer):
    valido = serializers.BooleanField()
    tipo = serializers.CharField()
    usuario = serializers.CharField()
    sesion_id = serializers.IntegerField()
    expira = serializers.DateTimeField()


class ErrorSerializer(serializers.Serializer):
    detail = serializers.CharField()
    code = serializers.CharField(required=False)


class MensajeSerializer(serializers.Serializer):
    detail = serializers.CharField()
