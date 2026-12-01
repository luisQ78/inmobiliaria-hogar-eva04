from django.urls import path
from . import views

urlpatterns = [
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("sesiones/", views.mis_sesiones, name="mis_sesiones"),
    path("sesiones/<int:pk>/cerrar/", views.cerrar_sesion, name="cerrar_sesion"),
    path("", views.inicio, name="inicio"),
    path("propiedades/", views.listar, name="listar"),
    path("propiedades/nueva/", views.crear, name="crear"),
    path("propiedades/<int:pk>/", views.detalle, name="detalle"),
    path("propiedades/<int:pk>/editar/", views.editar, name="editar"),
    path("propiedades/<int:pk>/eliminar/", views.eliminar, name="eliminar"),
]
