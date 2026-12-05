from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    AprendizViewSet,
    CalificacionViewSet,
    CursoViewSet,
    InscripcionViewSet,
    ModalidadViewSet,
    ProfesorViewSet,
    health_check,
    informe_rendimiento,
)

router = DefaultRouter()
router.register(r"profesores", ProfesorViewSet, basename="profesor")
router.register(r"aprendices", AprendizViewSet, basename="aprendiz")
router.register(r"modalidades", ModalidadViewSet, basename="modalidad")
router.register(r"cursos", CursoViewSet, basename="curso")
router.register(r"inscripciones", InscripcionViewSet, basename="inscripcion")
router.register(r"calificaciones", CalificacionViewSet, basename="calificacion")

urlpatterns = [
    path("health/", health_check, name="health-check"),
    path("rendimiento/", informe_rendimiento, name="informe-rendimiento"),
    path("", include(router.urls)),
]
