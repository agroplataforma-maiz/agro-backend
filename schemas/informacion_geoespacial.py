from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


# =================== PRODUCTOS GEOESPACIALES ===================

class ProductoGeoespacial(BaseModel):
    """
    Referencia a un producto generado durante el procesamiento
    de un levantamiento fotogramétrico.
    """

    url: str = Field(min_length=1, max_length=2048)
    formato: str | None = Field(default=None, max_length=50)
    tamano_bytes: int | None = Field(default=None, ge=0)
    fecha_procesamiento: datetime | None = None

    @model_validator(mode="after")
    def validar_url(self):
        if not self.url.strip():
            raise ValueError("La URL o ruta del producto es obligatoria.")
        return self


# =================== PRODUCTOS GENERADOS ===================

class ProductosGeoespaciales(BaseModel):
    ortomosaico: ProductoGeoespacial | None = None
    modelo_digital_superficie: ProductoGeoespacial | None = None
    modelo_3d: ProductoGeoespacial | None = None
    nube_puntos: ProductoGeoespacial | None = None
    modelo_elevacion: ProductoGeoespacial | None = None


# =================== CREAR LEVANTAMIENTO ===================

class InformacionGeoespacialCreate(BaseModel):
    parcela_id: UUID

    fecha_levantamiento: date

    dron: str = Field(min_length=1, max_length=150)

    altura_vuelo_m: float | None = Field(default=None, gt=0)

    gsd_cm_px: float | None = Field(default=None, gt=0)

    area_cubierta_ha: float | None = Field(default=None, gt=0)

    productos: ProductosGeoespaciales = Field(
        default_factory=ProductosGeoespaciales
    )

    @model_validator(mode="after")
    def validar_dron(self):
        if not self.dron.strip():
            raise ValueError("El modelo del dron no puede estar vacío.")
        return self


# =================== ACTUALIZAR LEVANTAMIENTO ===================

class InformacionGeoespacialUpdate(BaseModel):
    fecha_levantamiento: date | None = None

    dron: str | None = Field(default=None, min_length=1, max_length=150)

    altura_vuelo_m: float | None = Field(default=None, gt=0)

    gsd_cm_px: float | None = Field(default=None, gt=0)

    area_cubierta_ha: float | None = Field(default=None, gt=0)

    productos: ProductosGeoespaciales | None = None

    @model_validator(mode="after")
    def validar_actualizacion(self):
        if not self.model_fields_set:
            raise ValueError(
                "Debes proporcionar al menos un campo para actualizar."
            )

        if (
            "fecha_levantamiento" in self.model_fields_set
            and self.fecha_levantamiento is None
        ):
            raise ValueError("La fecha del levantamiento no puede ser null.")

        if "dron" in self.model_fields_set:
            if self.dron is None or not self.dron.strip():
                raise ValueError(
                    "El modelo del dron no puede estar vacío."
                )

        if (
            "productos" in self.model_fields_set
            and self.productos is None
        ):
            raise ValueError("Los productos no pueden ser null.")

        return self

