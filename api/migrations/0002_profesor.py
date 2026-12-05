import django.core.validators
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("api", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Profesor",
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
                ("nombre", models.CharField(max_length=150)),
                ("documento", models.CharField(max_length=50, unique=True)),
                (
                    "edad",
                    models.PositiveSmallIntegerField(
                        validators=[
                            django.core.validators.MinValueValidator(0),
                            django.core.validators.MaxValueValidator(120),
                        ]
                    ),
                ),
                ("creado_en", models.DateTimeField(auto_now_add=True)),
                ("profesion", models.CharField(max_length=120)),
                ("codigo", models.CharField(max_length=50, unique=True)),
                ("especialidad", models.CharField(max_length=120)),
            ],
            options={
                "verbose_name": "Profesor",
                "verbose_name_plural": "Profesores",
                "ordering": ["nombre"],
            },
        ),
    ]
