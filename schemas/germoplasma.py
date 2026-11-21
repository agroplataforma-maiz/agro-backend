from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
from datetime import date

# =================== GERMOPLASMA ===================
class RazaMaizBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    region_origen: Optional[str] = None
    tipo_ciclo: Optional[str] = None
    es_nativa: Optional[bool] = True


class RazaMaizCreate(RazaMaizBase):
    pass


class RazaMaiz(RazaMaizBase):
    id: int
    created_at: datetime | None
    updated_at: datetime | None


    class Config:
        from_attributes = True

class ColorGranoBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    es_nativo: Optional[bool] = True


class ColorGranoCreate(ColorGranoBase):
    pass


class ColorGrano(ColorGranoBase):
    id: int
    created_at: datetime | None
    updated_at: datetime | None


    class Config:
        from_attributes = True

class EstadoConservacionBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    nivel_riesgo: Optional[int] = None


class EstadoConservacionCreate(EstadoConservacionBase):
    pass


class EstadoConservacion(EstadoConservacionBase):
    id: int
    created_at: datetime | None
    updated_at: datetime | None


    class Config:
        from_attributes = True

class UsoMaizBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None


class UsoMaizCreate(UsoMaizBase):
    pass


class UsoMaiz(UsoMaizBase):
    id: int


    class Config:
        from_attributes = True

class GermoplasmaBase(BaseModel):
    identificador: str = Field(..., min_length=1, max_length=200)
    codigo_accesion: str = Field(..., min_length=1, max_length=30)
    nombre_local: str = Field(..., min_length=1, max_length=200)
    nombre_asignado_productor: str = Field(..., min_length=1, max_length=200)

    nombre_lengua_orig: Optional[str] = None

    raza_id: Optional[int] = None
    color_grano_id: Optional[int] = None

    ciclo_vegetativo: Optional[str] = None
    duracion_dias: Optional[int] = Field(default=None, gt=0)

    estado_conservacion_id: Optional[int] = None
    origen_muestra_id: Optional[int] = None

    comunidad_id: UUID
    ubicacion_id: Optional[UUID] = None
    tecnico_id: Optional[UUID] = None
    productor_id: Optional[UUID] = None
    fuente_id: Optional[int] = None

    notas: Optional[str] = None
    estado: str = Field(default="activo", pattern="^(activo|inactivo)$")
    fecha_registro: Optional[date] = None


class GermoplasmaCrear(GermoplasmaBase):
    pass

class GermoplasmaActualizar(BaseModel):
    identificador: Optional[str] = Field(
        default=None, min_length=1, max_length=200
    )
    codigo_accesion: Optional[str] = Field(
        default=None, min_length=1, max_length=30
    )
    nombre_local: Optional[str] = Field(
        default=None, min_length=1, max_length=200
    )
    nombre_asignado_productor: Optional[str] = Field(
        default=None, min_length=1, max_length=200
    )

    nombre_lengua_orig: Optional[str] = None

    raza_id: Optional[int] = None
    color_grano_id: Optional[int] = None

    ciclo_vegetativo: Optional[str] = None
    duracion_dias: Optional[int] = Field(default=None, gt=0)

    estado_conservacion_id: Optional[int] = None
    origen_muestra_id: Optional[int] = None

    comunidad_id: Optional[UUID] = None
    ubicacion_id: Optional[UUID] = None
    tecnico_id: Optional[UUID] = None
    productor_id: Optional[UUID] = None
    fuente_id: Optional[int] = None

    notas: Optional[str] = None
    estado: Optional[str] = Field(
        default=None,
        pattern="^(activo|inactivo)$"
    )
    fecha_registro: Optional[date] = None

    class Config:
        from_attributes = True

class GermoplasmaRespuesta(GermoplasmaBase):
    id: UUID
    creado_en: Optional[datetime] = None
    actualizado_en: Optional[datetime] = None

    class Config:
        from_attributes = True

# IMAGENES DE GERMOPLASMA

class GermoplasmaImagenBase(BaseModel):
    germoplasma_id: UUID
    tipo_medio: str = "imagen"

    subtipo: Optional[str] = Field(
        default=None,
        max_length=100
    )

    nombre_archivo: str = Field(
        ...,
        min_length=1,
        max_length=255
    )


    formato: str
    descripcion: Optional[str] = None


class GermoplasmaImagenCrear(GermoplasmaImagenBase):
    pass


class GermoplasmaImagenRespuesta(GermoplasmaImagenBase):
    id: str
    nombre_guardado: str
    peso_kb: float
    bucket: str
    object_key: str
    registrado_por: UUID
    creado_en: datetime
    actualizado_en: datetime
    url_temporal: Optional[str] = None

    class Config:
        from_attributes = True
