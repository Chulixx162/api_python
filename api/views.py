from django.shortcuts import get_object_or_404
from rest_framework import viewsets
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from .models import Aprendiz, Calificacion, Curso, Inscripcion, Modalidad, Profesor
from .serializers import (
    AprendizSerializer,
    CalificacionSerializer,
    CursoSerializer,
    InscripcionSerializer,
    ModalidadSerializer,
    ProfesorSerializer,
    calcular_rendimiento_inscripcion,
)


@api_view(["GET"])
def health_check(request):
    return Response(
        {
            "status": "ok",
            "mensaje": "API de Gestión Académica (Django + PostgreSQL) funcionando",
        }
    )


@api_view(["GET"])
def informe_rendimiento(request):
    """Genera el informe de rendimiento académico de todas las inscripciones activas."""
    inscripciones = Inscripcion.objects.select_related("aprendiz", "curso").prefetch_related(
        "calificaciones"
    )
    datos = [calcular_rendimiento_inscripcion(ins) for ins in inscripciones]
    return Response(datos)


class SoftDeleteModelViewSet(viewsets.ModelViewSet):
    """ViewSet base que aplica borrado lógico y permite restaurar registros desactivados."""

    @action(detail=True, methods=["post"])
    def restaurar(self, request, pk=None):
        """Reactiva un registro previamente desactivado mediante soft delete."""
        modelo = self.get_queryset().model
        instancia = get_object_or_404(modelo.all_objects, pk=pk)
        instancia.restaurar()
        serializer = self.get_serializer(instancia)
        return Response(serializer.data)


class ProfesorViewSet(SoftDeleteModelViewSet):
    queryset = Profesor.objects.all()
    serializer_class = ProfesorSerializer


class AprendizViewSet(SoftDeleteModelViewSet):
    queryset = Aprendiz.objects.all()
    serializer_class = AprendizSerializer


class ModalidadViewSet(SoftDeleteModelViewSet):
    queryset = Modalidad.objects.all()
    serializer_class = ModalidadSerializer


class CursoViewSet(SoftDeleteModelViewSet):
    queryset = Curso.objects.select_related("modalidad", "profesor_responsable").all()
    serializer_class = CursoSerializer


class InscripcionViewSet(SoftDeleteModelViewSet):
    queryset = (
        Inscripcion.objects.select_related("aprendiz", "curso")
        .prefetch_related("calificaciones")
        .all()
    )
    serializer_class = InscripcionSerializer

    @action(detail=True, methods=["get"])
    def rendimiento(self, request, pk=None):
        """Calcula el promedio y estado de aprobación de una inscripción específica."""
        inscripcion = self.get_object()
        return Response(calcular_rendimiento_inscripcion(inscripcion))


class CalificacionViewSet(SoftDeleteModelViewSet):
    queryset = Calificacion.objects.select_related(
        "inscripcion", "inscripcion__aprendiz", "inscripcion__curso"
    ).all()
    serializer_class = CalificacionSerializer
