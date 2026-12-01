from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .decoradores import _sesion_desde_cookies, sesion_requerida
from .forms import PropiedadCrearForm, PropiedadEditarForm
from .jwt_servicio import borrar_cookies, crear_sesion, poner_cookies
from .models import Propiedad, Sesion


# ---------- Login / Logout / Sesiones ----------
def login_view(request):
    siguiente = request.POST.get("next") or request.GET.get("next") or ""

    # Si ya hay una sesión vigente (cookie persistente), no pide credenciales otra vez
    sesion, _ = _sesion_desde_cookies(request)
    if sesion is not None:
        return redirect("inicio")

    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            _, access, refresh = crear_sesion(form.get_user(), request, origen="web")
            destino = siguiente if url_has_allowed_host_and_scheme(siguiente, allowed_hosts=None) and siguiente else "inicio"
            respuesta = redirect(destino)
            poner_cookies(respuesta, access, refresh)
            return respuesta
    else:
        form = AuthenticationForm(request)
    return render(request, "login.html", {"form": form, "next": siguiente})


@require_POST
@sesion_requerida
def logout_view(request):
    request.sesion.revocar()
    messages.success(request, "Sesión cerrada correctamente.")
    respuesta = redirect("login")
    borrar_cookies(respuesta)
    return respuesta


@sesion_requerida
def mis_sesiones(request):
    sesiones = Sesion.objects.filter(usuario=request.user)[:20]
    return render(request, "sesiones.html", {"sesiones": sesiones, "actual": request.sesion.pk})


@require_POST
@sesion_requerida
def cerrar_sesion(request, pk):
    sesion = get_object_or_404(Sesion, pk=pk, usuario=request.user)
    sesion.revocar()
    if sesion.pk == request.sesion.pk:
        respuesta = redirect("login")
        borrar_cookies(respuesta)
        return respuesta
    messages.success(request, f"Sesión {sesion.pk} revocada.")
    return redirect("mis_sesiones")


# ---------- CRUD de propiedades ----------
@sesion_requerida
def inicio(request):
    contexto = {
        "total": Propiedad.objects.count(),
        "disponibles": Propiedad.objects.filter(estado="disponible").count(),
        "en_venta": Propiedad.objects.filter(operacion="venta").count(),
        "en_alquiler": Propiedad.objects.filter(operacion="alquiler").count(),
        "recientes": Propiedad.objects.all()[:3],
    }
    return render(request, "propiedades/inicio.html", contexto)


@sesion_requerida
def listar(request):
    propiedades = Propiedad.objects.all()
    q = request.GET.get("q", "").strip()
    operacion = request.GET.get("operacion", "")
    if q:
        propiedades = propiedades.filter(
            Q(titulo__icontains=q) | Q(ciudad__icontains=q) | Q(direccion__icontains=q)
        )
    if operacion:
        propiedades = propiedades.filter(operacion=operacion)
    return render(request, "propiedades/listar.html",
                  {"propiedades": propiedades, "q": q, "operacion": operacion})


@sesion_requerida
def detalle(request, pk):
    propiedad = get_object_or_404(Propiedad, pk=pk)
    return render(request, "propiedades/detalle.html", {"propiedad": propiedad})


@sesion_requerida
def crear(request):
    if request.method == "POST":
        form = PropiedadCrearForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Propiedad creada correctamente.")
            return redirect("listar")
    else:
        form = PropiedadCrearForm()
    return render(request, "propiedades/crear.html", {"form": form})


@sesion_requerida
def editar(request, pk):
    propiedad = get_object_or_404(Propiedad, pk=pk)
    if request.method == "POST":
        form = PropiedadEditarForm(request.POST, instance=propiedad)
        if form.is_valid():
            form.save()
            messages.success(request, "Propiedad actualizada correctamente.")
            return redirect("listar")
    else:
        form = PropiedadEditarForm(instance=propiedad)
    return render(request, "propiedades/editar.html", {"form": form, "propiedad": propiedad})


@sesion_requerida
def eliminar(request, pk):
    propiedad = get_object_or_404(Propiedad, pk=pk)
    if request.method == "POST":
        propiedad.delete()
        messages.success(request, "Propiedad eliminada correctamente.")
        return redirect("listar")
    return render(request, "propiedades/eliminar.html", {"propiedad": propiedad})
