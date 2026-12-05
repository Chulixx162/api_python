from django.contrib import admin
from .models import Aprendiz, Calificacion, Curso, Inscripcion, Modalidad, Profesor


@admin.register(Profesor)
class ProfesorAdmin(admin.ModelAdmin):
    list_display = ("id", "codigo", "nombre", "documento", "profesion", "especialidad")
    search_fields = ("codigo", "nombre", "documento", "especialidad")


@admin.register(Aprendiz)
class AprendizAdmin(admin.ModelAdmin):
    list_display = ("id", "nombre", "documento", "edad", "correo", "telefono")
    search_fields = ("nombre", "documento", "correo")


@admin.register(Modalidad)
class ModalidadAdmin(admin.ModelAdmin):
    list_display = ("id", "tipo", "nivel", "certificacion")
    list_filter = ("tipo",)


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ("id", "codigo", "nombre", "duracion_horas", "modalidad", "profesor_responsable")
    list_filter = ("modalidad",)
    search_fields = ("codigo", "nombre")


@admin.register(Inscripcion)
class InscripcionAdmin(admin.ModelAdmin):
    list_display = ("id", "aprendiz", "curso", "fecha", "estado")
    list_filter = ("estado", "fecha")
    search_fields = ("aprendiz__nombre", "aprendiz__documento", "curso__codigo", "curso__nombre")


@admin.register(Calificacion)
class CalificacionAdmin(admin.ModelAdmin):
    list_display = ("id", "inscripcion", "nota", "observacion", "creado_en")
    list_filter = ("creado_en",)
    search_fields = ("inscripcion__aprendiz__nombre", "inscripcion__curso__codigo")
