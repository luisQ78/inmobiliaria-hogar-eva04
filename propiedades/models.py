from datetime import date
from decimal import Decimal

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


def validar_anio(valor):
    actual = date.today().year
    if valor < 1900 or valor > actual:
        raise ValidationError(f"El año debe estar entre 1900 y {actual}.")


class Propiedad(models.Model):
    TIPOS = [
        ("casa", "Casa"),
        ("departamento", "Departamento"),
        ("terreno", "Terreno"),
        ("oficina", "Oficina"),
        ("local", "Local comercial"),
    ]
    OPERACIONES = [("venta", "Venta"), ("alquiler", "Alquiler")]
    ESTADOS = [
        ("disponible", "Disponible"),
        ("reservada", "Reservada"),
        ("vendida", "Vendida / Alquilada"),
    ]

    titulo = models.CharField(max_length=120)
    tipo = models.CharField(max_length=20, choices=TIPOS)
    operacion = models.CharField(max_length=10, choices=OPERACIONES)
    direccion = models.CharField(max_length=200)
    ciudad = models.CharField(max_length=80)
    precio = models.DecimalField(
        max_digits=12, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"), "El precio debe ser mayor que cero.")],
    )
    habitaciones = models.PositiveIntegerField(default=0)
    banos = models.PositiveIntegerField("baños", default=0)
    area_m2 = models.DecimalField(
        "área (m²)", max_digits=8, decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"), "El área debe ser mayor que cero.")],
    )
    anio_construccion = models.PositiveIntegerField(
        "año de construcción", validators=[validar_anio]
    )
    estado = models.CharField(max_length=15, choices=ESTADOS, default="disponible")
    correo_contacto = models.EmailField("correo de contacto")
    descripcion = models.TextField(blank=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "propiedad"
        ordering = ["-fecha_registro"]
        verbose_name_plural = "propiedades"

    def __str__(self):
        return f"{self.titulo} ({self.get_tipo_display()})"


class Sesion(models.Model):
    """Registro de cada sesión iniciada (web o API). Permite controlar y revocar los tokens."""
    ORIGENES = [("web", "Web"), ("api", "API")]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sesiones_jwt"
    )
    refresh_jti = models.CharField(max_length=36, unique=True)   # id del Refresh Token
    access_jti = models.CharField(max_length=36)                 # id del último Access Token emitido
    origen = models.CharField(max_length=3, choices=ORIGENES, default="web")
    ip = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.CharField(max_length=255, blank=True)
    creada_en = models.DateTimeField(default=timezone.now)
    ultimo_acceso = models.DateTimeField(default=timezone.now)
    expira_en = models.DateTimeField()
    activa = models.BooleanField(default=True)
    revocada_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "sesion"
        ordering = ["-creada_en"]
        verbose_name_plural = "sesiones"

    def vigente(self):
        return self.activa and self.expira_en > timezone.now()

    def revocar(self):
        self.activa = False
        self.revocada_en = timezone.now()
        self.save(update_fields=["activa", "revocada_en"])

    def estado(self):
        if not self.activa:
            return "Cerrada"
        if self.expira_en <= timezone.now():
            return "Expirada"
        return "Activa"

    def __str__(self):
        return f"Sesión {self.pk} de {self.usuario} ({self.estado()})"
