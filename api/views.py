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
    """Genera el informe de rendimiento académico de todas las inscripciones."""
    inscripciones = Inscripcion.objects.select_related("aprendiz", "curso").prefetch_related(
        "calificaciones"
    )
    datos = [calcular_rendimiento_inscripcion(ins) for ins in inscripciones]
    return Response(datos)


class ProfesorViewSet(viewsets.ModelViewSet):
    queryset = Profesor.objects.all()
    serializer_class = ProfesorSerializer


class AprendizViewSet(viewsets.ModelViewSet):
    queryset = Aprendiz.objects.all()
    serializer_class = AprendizSerializer


class ModalidadViewSet(viewsets.ModelViewSet):
    queryset = Modalidad.objects.all()
    serializer_class = ModalidadSerializer


class CursoViewSet(viewsets.ModelViewSet):
    queryset = Curso.objects.select_related("modalidad", "profesor_responsable").all()
    serializer_class = CursoSerializer


class InscripcionViewSet(viewsets.ModelViewSet):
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


class CalificacionViewSet(viewsets.ModelViewSet):
    queryset = Calificacion.objects.select_related(
        "inscripcion", "inscripcion__aprendiz", "inscripcion__curso"
    ).all()
    serializer_class = CalificacionSerializer
