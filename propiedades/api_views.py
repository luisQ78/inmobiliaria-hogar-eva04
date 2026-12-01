from drf_spectacular.utils import extend_schema, extend_schema_view
from rest_framework import viewsets

from .models import Propiedad
from .serializers import ErrorSerializer, PropiedadSerializer

TAG = ["Propiedades"]
E401 = {401: ErrorSerializer}


@extend_schema_view(
    list=extend_schema(tags=TAG, summary="Listar propiedades",
                       responses={200: PropiedadSerializer(many=True), **E401}),
    retrieve=extend_schema(tags=TAG, summary="Consultar una propiedad por ID",
                           responses={200: PropiedadSerializer, 404: ErrorSerializer, **E401}),
    create=extend_schema(tags=TAG, summary="Crear una propiedad",
                         responses={201: PropiedadSerializer, 400: ErrorSerializer, **E401}),
    update=extend_schema(tags=TAG, summary="Actualizar una propiedad por ID (PUT)",
                         responses={200: PropiedadSerializer, 400: ErrorSerializer,
                                    404: ErrorSerializer, **E401}),
    destroy=extend_schema(tags=TAG, summary="Eliminar una propiedad por ID",
                          responses={204: None, 404: ErrorSerializer, **E401}),
)
class PropiedadViewSet(viewsets.ModelViewSet):
    """CRUD de propiedades. Requiere Access Token (Authorization: Bearer ...). PATCH deshabilitado."""
    queryset = Propiedad.objects.all()
    serializer_class = PropiedadSerializer
    http_method_names = ["get", "post", "put", "delete", "head", "options"]
