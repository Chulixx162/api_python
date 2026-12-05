import django.db.models.deletion
import django.utils.timezone
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("api", "0005_curso"),
    ]

    operations = [
        migrations.CreateModel(
            name="Inscripcion",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                ("fecha", models.DateField(default=django.utils.timezone.localdate)),
                (
                    "estado",
                    models.CharField(
                        choices=[
                            ("Activa", "Activa"),
                            ("Completada", "Completada"),
                            ("Cancelada", "Cancelada"),
                        ],
                        default="Activa",
                        max_length=20,
                    ),
                ),
                (
                    "aprendiz",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="inscripciones",
                        to="api.aprendiz",
                    ),
                ),
                (
                    "curso",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="inscripciones",
                        to="api.curso",
                    ),
                ),
            ],
            options={
                "verbose_name": "Inscripción",
                "verbose_name_plural": "Inscripciones",
                "ordering": ["-fecha", "id"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("aprendiz", "curso"),
                        name="unique_inscripcion_aprendiz_curso",
                    )
                ],
            },
        ),
    ]
