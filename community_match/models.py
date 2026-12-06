from django.db import models


class AppState(models.Model):
    id = models.IntegerField(primary_key=True)
    data = models.JSONField(default=dict)

    class Meta:
        db_table = "app_state"


# ---------------------------------------------------------------------------
# Perfiles de comunas. Por ahora solo en SQLite (local); en Supabase aún no existen.
# Los perfiles se crean con `manage.py crear_perfiles_comunas` (ver comunas.py).
# ---------------------------------------------------------------------------

class Region(models.Model):
    nombre = models.CharField(max_length=120, unique=True)
    orden = models.PositiveSmallIntegerField(help_text="Orden de norte a sur, como en la lista oficial")

    class Meta:
        db_table = "region"
        ordering = ["orden"]

    def __str__(self):
        return self.nombre


class Comuna(models.Model):
    nombre = models.CharField(max_length=80)
    region = models.ForeignKey(Region, on_delete=models.PROTECT, related_name="comunas")
    codigo_cut = models.CharField(max_length=5, blank=True, default="",
                                  help_text="Código Único Territorial; se completa desde una fuente oficial")
    adherida = models.BooleanField(default=True)
    fecha_adhesion = models.DateTimeField(null=True, blank=True)
    creada = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "comuna"
        ordering = ["region__orden", "nombre"]
        constraints = [models.UniqueConstraint(fields=["region", "nombre"], name="comuna_unica_por_region")]

    def __str__(self):
        return self.nombre


class Fuente(models.Model):
    """Una de las fuentes del catálogo de datos de Chile (los «vectores»)."""
    numero = models.PositiveIntegerField(unique=True, help_text="N° en el catálogo")
    nombre = models.CharField(max_length=400)
    area = models.CharField(max_length=120, blank=True, default="")
    organismo = models.CharField(max_length=400, blank=True, default="")
    tipo_acceso = models.CharField(max_length=60, blank=True, default="")

    class Meta:
        db_table = "fuente"
        ordering = ["numero"]

    def __str__(self):
        return f"{self.numero}. {self.nombre}"


class DatoComunal(models.Model):
    """Lo que una fuente dice de una comuna. Empieza vacía: se llena en la etapa de carga."""

    class Estado(models.TextChoices):
        PENDIENTE = "pendiente", "Pendiente"
        CARGADO = "cargado", "Cargado"
        NO_DISPONIBLE = "no_disponible", "No disponible"

    comuna = models.ForeignKey(Comuna, on_delete=models.CASCADE, related_name="datos")
    fuente = models.ForeignKey(Fuente, on_delete=models.PROTECT, related_name="datos")
    estado = models.CharField(max_length=20, choices=Estado.choices, default=Estado.PENDIENTE)
    nivel = models.CharField(max_length=20, blank=True, default="",
                             help_text="De qué nivel viene el dato: comuna, región o país")
    datos = models.JSONField(default=dict, blank=True)
    actualizado = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "dato_comunal"
        constraints = [models.UniqueConstraint(fields=["comuna", "fuente"], name="dato_unico_por_comuna_y_fuente")]
