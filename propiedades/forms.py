from django import forms
from .models import Propiedad


class PropiedadBaseForm(forms.ModelForm):
    class Meta:
        model = Propiedad
        fields = [
            "titulo", "tipo", "operacion", "direccion", "ciudad", "precio",
            "habitaciones", "banos", "area_m2", "anio_construccion",
            "estado", "correo_contacto", "descripcion",
        ]
        widgets = {
            "descripcion": forms.Textarea(attrs={"rows": 3}),
            "precio": forms.NumberInput(attrs={"step": "0.01", "min": "0.01"}),
            "area_m2": forms.NumberInput(attrs={"step": "0.01", "min": "0.01"}),
            "habitaciones": forms.NumberInput(attrs={"min": "0"}),
            "banos": forms.NumberInput(attrs={"min": "0"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nombre, campo in self.fields.items():
            clase = "form-select" if isinstance(campo.widget, forms.Select) else "form-control"
            campo.widget.attrs["class"] = clase

    def clean_titulo(self):
        titulo = self.cleaned_data["titulo"].strip()
        if len(titulo) < 5:
            raise forms.ValidationError("El título debe tener al menos 5 caracteres.")
        return titulo

    def clean_habitaciones(self):
        valor = self.cleaned_data["habitaciones"]
        if valor > 50:
            raise forms.ValidationError("Cantidad de habitaciones no válida.")
        return valor


class PropiedadCrearForm(PropiedadBaseForm):
    """Formulario exclusivo para CREAR."""
    pass


class PropiedadEditarForm(PropiedadBaseForm):
    """Formulario exclusivo para EDITAR."""
    pass
