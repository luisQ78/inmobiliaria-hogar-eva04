from django.contrib import admin
from .models import Propiedad, Sesion

admin.site.register(Propiedad)


@admin.register(Sesion)
class SesionAdmin(admin.ModelAdmin):
    list_display = ("id", "usuario", "origen", "ip", "creada_en", "expira_en", "activa")
    list_filter = ("origen", "activa")
