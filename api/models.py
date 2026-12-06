from decimal import Decimal
from django.core.validators import MaxLengthValidator, MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone


class SoftDeleteQuerySet(models.QuerySet):
    """QuerySet que implementa borrado lógico en operaciones masivas."""

    def delete(self):
        return super().update(activo=False, eliminado_en=timezone.now())

    def hard_delete(self):
        return super().delete()

    def activos(self):
        return self.filter(activo=True)


class SoftDeleteManager(models.Manager):
    """Manager por defecto que solo expone registros activos."""

    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db).filter(activo=True)


class SoftDeleteModel(models.Model):
    """Clase base abstracta para borrado lógico (soft delete)."""

    activo = models.BooleanField(default=True, db_index=True)
    eliminado_en = models.DateTimeField(null=True, blank=True)

    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False):
        self.activo = False
        self.eliminado_en = timezone.now()
        self.save(update_fields=["activo", "eliminado_en"])

    def restaurar(self):
        self.activo = True
        self.eliminado_en = None
        self.save(update_fields=["activo", "eliminado_en"])


class PersonaBase(SoftDeleteModel):
    """Clase base abstracta para las personas del sistema académico."""

    nombre = models.CharField(max_length=45)
    documento = models.CharField(max_length=20, unique=True)
    edad = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(120)]
    )
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True


class Profesor(PersonaBase):
    """Profesor registrado en el sistema académico."""

    profesion = models.CharField(max_length=60)
    codigo = models.CharField(max_length=20, unique=True)
    especialidad = models.CharField(max_length=60)

    class Meta:
        verbose_name = "Profesor"
        verbose_name_plural = "Profesores"
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} ({self.codigo})"


class Aprendiz(PersonaBase):
    """Aprendiz registrado en el sistema académico."""

    correo = models.EmailField(max_length=100, unique=True)
    telefono = models.CharField(max_length=20)
    direccion = models.CharField(max_length=120)

    class Meta:
        verbose_name = "Aprendiz"
        verbose_name_plural = "Aprendices"
        ordering = ["nombre"]

    def __str__(self):
        return f"{self.nombre} ({self.documento})"


class Modalidad(SoftDeleteModel):
    """Modalidad de formación de un curso (Titulada o Complementaria)."""

    class TipoModalidad(models.TextChoices):
        TITULADA = "Formación Titulada", "Formación Titulada"
        COMPLEMENTARIA = "Formación Complementaria", "Formación Complementaria"

    tipo = models.CharField(max_length=40, choices=TipoModalidad.choices)
    nivel = models.CharField(max_length=45, blank=True, default="")
    certificacion = models.CharField(max_length=60, blank=True, default="")

    class Meta:
        verbose_name = "Modalidad"
        verbose_name_plural = "Modalidades"
        ordering = ["tipo", "nivel", "certificacion"]

    def __str__(self):
        detalle = self.nivel or self.certificacion
        return f"{self.tipo} ({detalle})" if detalle else self.tipo


class Curso(SoftDeleteModel):
    """Curso académico con modalidad y profesor responsable."""

    codigo = models.CharField(max_length=20, unique=True)
    nombre = models.CharField(max_length=60)
    descripcion = models.TextField(validators=[MaxLengthValidator(300)])
    duracion_horas = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    modalidad = models.ForeignKey(
        Modalidad,
        on_delete=models.PROTECT,
        related_name="cursos",
    )
    profesor_responsable = models.ForeignKey(
        Profesor,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="cursos",
    )
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Curso"
        verbose_name_plural = "Cursos"
        ordering = ["codigo"]

    def __str__(self):
        return f"[{self.codigo}] {self.nombre}"


class Inscripcion(SoftDeleteModel):
    """Relación muchos a muchos entre Aprendiz y Curso con fecha y estado."""

    class EstadoInscripcion(models.TextChoices):
        ACTIVA = "Activa", "Activa"
        COMPLETADA = "Completada", "Completada"
        CANCELADA = "Cancelada", "Cancelada"

    aprendiz = models.ForeignKey(
        Aprendiz,
        on_delete=models.CASCADE,
        related_name="inscripciones",
    )
    curso = models.ForeignKey(
        Curso,
        on_delete=models.CASCADE,
        related_name="inscripciones",
    )
    fecha = models.DateField(default=timezone.localdate)
    estado = models.CharField(
        max_length=20,
        choices=EstadoInscripcion.choices,
        default=EstadoInscripcion.ACTIVA,
    )

    class Meta:
        verbose_name = "Inscripción"
        verbose_name_plural = "Inscripciones"
        ordering = ["-fecha", "id"]
        constraints = [
            models.UniqueConstraint(
                fields=["aprendiz", "curso"],
                condition=models.Q(activo=True),
                name="unique_inscripcion_aprendiz_curso",
            )
        ]

    def __str__(self):
        return f"{self.aprendiz.documento}_{self.curso.codigo} ({self.estado})"


class Calificacion(SoftDeleteModel):
    """Nota registrada para una inscripción (rango 0.00 a 5.00)."""

    NOTA_MINIMA = Decimal("0.00")
    NOTA_MAXIMA = Decimal("5.00")
    NOTA_APROBACION = Decimal("3.00")
    MINIMO_CALIFICACIONES = 3

    inscripcion = models.ForeignKey(
        Inscripcion,
        on_delete=models.CASCADE,
        related_name="calificaciones",
    )
    nota = models.DecimalField(
        max_digits=3,
        decimal_places=2,
        validators=[
            MinValueValidator(NOTA_MINIMA),
            MaxValueValidator(NOTA_MAXIMA),
        ],
    )
    observacion = models.CharField(max_length=120, blank=True, default="")
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Calificación"
        verbose_name_plural = "Calificaciones"
        ordering = ["creado_en", "id"]

    def __str__(self):
        return f"{self.inscripcion} -> {self.nota}"
