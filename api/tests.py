from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APITestCase
from .models import Aprendiz, Calificacion, Curso, Inscripcion, Modalidad, Profesor


class GestionAcademicaAPITests(APITestCase):
    def setUp(self):
        cache.clear()
        self.profesor = Profesor.objects.create(
            nombre="Carlos Julio",
            documento="1001",
            edad=35,
            profesion="Ingeniero de Sistemas",
            codigo="PROF-01",
            especialidad="Backend Python",
        )
        self.aprendiz = Aprendiz.objects.create(
            nombre="Ana Gómez",
            documento="2002",
            edad=21,
            correo="ana@example.com",
            telefono="3001234567",
            direccion="Calle 10 #20-30",
        )
        self.modalidad = Modalidad.objects.create(
            tipo=Modalidad.TipoModalidad.TITULADA,
            nivel="Tecnólogo",
        )
        self.curso = Curso.objects.create(
            codigo="PY-101",
            nombre="Desarrollo API REST",
            descripcion="Curso de Django y PostgreSQL",
            duracion_horas=120,
            modalidad=self.modalidad,
            profesor_responsable=self.profesor,
        )

    def test_health_check(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "ok")

    def test_inscripcion_calificaciones_y_rendimiento(self):
        res_ins = self.client.post(
            "/api/inscripciones/",
            {"aprendiz": self.aprendiz.id, "curso": self.curso.id},
            format="json",
        )
        self.assertEqual(res_ins.status_code, status.HTTP_201_CREATED)
        inscripcion_id = res_ins.data["id"]

        # Menos de 3 notas -> Pendiente
        for nota in ["4.00", "3.50"]:
            res_cal = self.client.post(
                "/api/calificaciones/",
                {"inscripcion": inscripcion_id, "nota": nota},
                format="json",
            )
            self.assertEqual(res_cal.status_code, status.HTTP_201_CREATED)

        res_pend = self.client.get(f"/api/inscripciones/{inscripcion_id}/rendimiento/")
        self.assertEqual(res_pend.status_code, status.HTTP_200_OK)
        self.assertIsNone(res_pend.data["promedio"])
        self.assertIn("Pendiente", res_pend.data["estado_aprobacion"])

        # Tercera nota -> Aprobado
        self.client.post(
            "/api/calificaciones/",
            {"inscripcion": inscripcion_id, "nota": "4.50"},
            format="json",
        )
        res_apr = self.client.get(f"/api/inscripciones/{inscripcion_id}/rendimiento/")
        self.assertEqual(res_apr.status_code, status.HTTP_200_OK)
        self.assertEqual(res_apr.data["promedio"], 4.0)
        self.assertEqual(res_apr.data["estado_aprobacion"], "Aprobado")

    def test_nota_fuera_de_rango_falla(self):
        inscripcion = Inscripcion.objects.create(aprendiz=self.aprendiz, curso=self.curso)
        res = self.client.post(
            "/api/calificaciones/",
            {"inscripcion": inscripcion.id, "nota": "5.50"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_swagger_y_schema_disponibles(self):
        self.assertEqual(self.client.get("/api/schema/").status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get("/api/docs/").status_code, status.HTTP_200_OK)

    def test_paginacion_en_listados(self):
        res = self.client.get("/api/profesores/")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("count", res.data)
        self.assertIn("results", res.data)
        self.assertEqual(res.data["count"], 1)

    def test_throttling_responde_429(self):
        for _ in range(60):
            res = self.client.get("/api/health/")
            self.assertEqual(res.status_code, status.HTTP_200_OK)
        res_bloqueado = self.client.get("/api/health/")
        self.assertEqual(res_bloqueado.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_soft_delete_oculta_y_conserva_registros_relacionados(self):
        inscripcion = Inscripcion.objects.create(aprendiz=self.aprendiz, curso=self.curso)
        res_del = self.client.delete(f"/api/aprendices/{self.aprendiz.id}/")
        self.assertEqual(res_del.status_code, status.HTTP_204_NO_CONTENT)

        # No aparece en consultas activas
        self.assertEqual(self.client.get(f"/api/aprendices/{self.aprendiz.id}/").status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(self.client.get("/api/aprendices/").data["count"], 0)

        # Sigue en la BD marcado como inactivo y su inscripción relacionada no se borra
        aprendiz_bd = Aprendiz.all_objects.get(pk=self.aprendiz.id)
        self.assertFalse(aprendiz_bd.activo)
        self.assertIsNotNone(aprendiz_bd.eliminado_en)
        self.assertTrue(Inscripcion.all_objects.filter(pk=inscripcion.id).exists())

    def test_restaurar_registro_desactivado(self):
        self.client.delete(f"/api/profesores/{self.profesor.id}/")
        self.assertEqual(self.client.get("/api/profesores/").data["count"], 0)

        res_restaurar = self.client.post(f"/api/profesores/{self.profesor.id}/restaurar/")
        self.assertEqual(res_restaurar.status_code, status.HTTP_200_OK)
        self.assertTrue(res_restaurar.data["activo"])
        self.assertIsNone(res_restaurar.data["eliminado_en"])
        self.assertEqual(self.client.get("/api/profesores/").data["count"], 1)

    def test_validacion_longitud_maxima_campos(self):
        # Nombre > 45 caracteres rechazado en Profesor y Aprendiz
        res_prof = self.client.post(
            "/api/profesores/",
            {
                "nombre": "A" * 46,
                "documento": "9999",
                "edad": 30,
                "profesion": "Ingeniero",
                "codigo": "P-99",
                "especialidad": "Python",
            },
            format="json",
        )
        self.assertEqual(res_prof.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("nombre", res_prof.data)

        res_apr = self.client.post(
            "/api/aprendices/",
            {
                "nombre": "B" * 46,
                "documento": "D" * 21,
                "edad": 20,
                "correo": f"{'c' * 95}@x.com",
                "telefono": "1" * 21,
                "direccion": "Z" * 121,
            },
            format="json",
        )
        self.assertEqual(res_apr.status_code, status.HTTP_400_BAD_REQUEST)
        for campo in ("nombre", "documento", "correo", "telefono", "direccion"):
            self.assertIn(campo, res_apr.data)

        # Curso: codigo > 20, nombre > 60, descripcion > 300
        res_cur = self.client.post(
            "/api/cursos/",
            {
                "codigo": "C" * 21,
                "nombre": "N" * 61,
                "descripcion": "X" * 301,
                "duracion_horas": 40,
                "modalidad": self.modalidad.id,
            },
            format="json",
        )
        self.assertEqual(res_cur.status_code, status.HTTP_400_BAD_REQUEST)
        for campo in ("codigo", "nombre", "descripcion"):
            self.assertIn(campo, res_cur.data)
