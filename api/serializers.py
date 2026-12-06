from decimal import Decimal
from typing import Optional
from rest_framework import serializers
from .models import Aprendiz, Calificacion, Curso, Inscripcion, Modalidad, Profesor


def _validar_texto_no_vacio(valor: str, campo: str) -> str:
    limpio = valor.strip()
    if not limpio:
        raise serializers.ValidationError(f"El campo '{campo}' no puede estar vacío.")
    return limpio


class ProfesorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profesor
        fields = [
            "id",
            "nombre",
            "documento",
            "edad",
            "profesion",
            "codigo",
            "especialidad",
            "activo",
            "eliminado_en",
            "creado_en",
        ]
        read_only_fields = ["id", "activo", "eliminado_en", "creado_en"]

    def validate_nombre(self, value):
        return _validar_texto_no_vacio(value, "nombre")

    def validate_documento(self, value):
        return _validar_texto_no_vacio(value, "documento")

    def validate_profesion(self, value):
        return _validar_texto_no_vacio(value, "profesion")

    def validate_codigo(self, value):
        return _validar_texto_no_vacio(value, "codigo")

    def validate_especialidad(self, value):
        return _validar_texto_no_vacio(value, "especialidad")


class AprendizSerializer(serializers.ModelSerializer):
    class Meta:
        model = Aprendiz
        fields = [
            "id",
            "nombre",
            "documento",
            "edad",
            "correo",
            "telefono",
            "direccion",
            "activo",
            "eliminado_en",
            "creado_en",
        ]
        read_only_fields = ["id", "activo", "eliminado_en", "creado_en"]

    def validate_nombre(self, value):
        return _validar_texto_no_vacio(value, "nombre")

    def validate_documento(self, value):
        return _validar_texto_no_vacio(value, "documento")

    def validate_telefono(self, value):
        limpio = _validar_texto_no_vacio(value, "telefono")
        caracteres_validos = set("0123456789+-() ")
        if not all(c in caracteres_validos for c in limpio) or not any(
            c.isdigit() for c in limpio
        ):
            raise serializers.ValidationError("El teléfono contiene caracteres no válidos.")
        return limpio

    def validate_direccion(self, value):
        return _validar_texto_no_vacio(value, "direccion")


class ModalidadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Modalidad
        fields = ["id", "tipo", "nivel", "certificacion", "activo", "eliminado_en"]
        read_only_fields = ["id", "activo", "eliminado_en"]


class CursoSerializer(serializers.ModelSerializer):
    modalidad_nombre = serializers.CharField(source="modalidad.__str__", read_only=True)
    profesor_nombre = serializers.CharField(
        source="profesor_responsable.nombre", read_only=True, default=None
    )

    class Meta:
        model = Curso
        fields = [
            "id",
            "codigo",
            "nombre",
            "descripcion",
            "duracion_horas",
            "modalidad",
            "modalidad_nombre",
            "profesor_responsable",
            "profesor_nombre",
            "activo",
            "eliminado_en",
            "creado_en",
        ]
        read_only_fields = ["id", "activo", "eliminado_en", "creado_en"]

    def validate_codigo(self, value):
        return _validar_texto_no_vacio(value, "codigo")

    def validate_nombre(self, value):
        return _validar_texto_no_vacio(value, "nombre")

    def validate_descripcion(self, value):
        limpio = _validar_texto_no_vacio(value, "descripcion")
        if len(limpio) > 300:
            raise serializers.ValidationError("La descripción no puede superar los 300 caracteres.")
        return limpio


class CalificacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calificacion
        fields = ["id", "inscripcion", "nota", "observacion", "activo", "eliminado_en", "creado_en"]
        read_only_fields = ["id", "activo", "eliminado_en", "creado_en"]


def calcular_rendimiento_inscripcion(inscripcion: Inscripcion) -> dict:
    """Calcula cantidad de notas, promedio y estado de aprobación de una inscripción."""
    notas = list(inscripcion.calificaciones.values_list("nota", flat=True))
    cantidad = len(notas)
    tiene_minimo = cantidad >= Calificacion.MINIMO_CALIFICACIONES

    if not tiene_minimo:
        return {
            "inscripcion_id": inscripcion.id,
            "aprendiz": inscripcion.aprendiz.nombre,
            "aprendiz_documento": inscripcion.aprendiz.documento,
            "curso": inscripcion.curso.nombre,
            "curso_codigo": inscripcion.curso.codigo,
            "notas": [float(n) for n in notas],
            "cantidad_notas": cantidad,
            "minimo_requerido": Calificacion.MINIMO_CALIFICACIONES,
            "promedio": None,
            "estado_aprobacion": f"Pendiente ({cantidad}/{Calificacion.MINIMO_CALIFICACIONES} notas)",
        }

    promedio = round(sum(notas, Decimal("0.00")) / Decimal(cantidad), 2)
    estado = "Aprobado" if promedio >= Calificacion.NOTA_APROBACION else "Reprobado"
    return {
        "inscripcion_id": inscripcion.id,
        "aprendiz": inscripcion.aprendiz.nombre,
        "aprendiz_documento": inscripcion.aprendiz.documento,
        "curso": inscripcion.curso.nombre,
        "curso_codigo": inscripcion.curso.codigo,
        "notas": [float(n) for n in notas],
        "cantidad_notas": cantidad,
        "minimo_requerido": Calificacion.MINIMO_CALIFICACIONES,
        "promedio": float(promedio),
        "estado_aprobacion": estado,
    }


class InscripcionSerializer(serializers.ModelSerializer):
    aprendiz_nombre = serializers.CharField(source="aprendiz.nombre", read_only=True)
    curso_nombre = serializers.CharField(source="curso.nombre", read_only=True)
    cantidad_notas = serializers.SerializerMethodField()
    promedio = serializers.SerializerMethodField()
    estado_aprobacion = serializers.SerializerMethodField()

    class Meta:
        model = Inscripcion
        fields = [
            "id",
            "aprendiz",
            "aprendiz_nombre",
            "curso",
            "curso_nombre",
            "fecha",
            "estado",
            "cantidad_notas",
            "promedio",
            "estado_aprobacion",
            "activo",
            "eliminado_en",
        ]
        read_only_fields = ["id", "activo", "eliminado_en"]

    def get_cantidad_notas(self, obj) -> int:
        return obj.calificaciones.count()

    def get_promedio(self, obj) -> Optional[float]:
        return calcular_rendimiento_inscripcion(obj)["promedio"]

    def get_estado_aprobacion(self, obj) -> str:
        return calcular_rendimiento_inscripcion(obj)["estado_aprobacion"]
