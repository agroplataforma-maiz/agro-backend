"""
Esquemas Pydantic: Organizaciones, Siembra y Comunidad

Descripción:
Define los esquemas de validación, creación y respuesta para la gestión
de organizaciones, integrantes, siembras, comunidades, propietarios,
investigadores disponibles y creación de claves API.

==================== MODELOS ====================

1. ORGANIZACIÓN
   - OrganizacionCrear
   - OrganizacionRespuesta

2. MIEMBROS DE ORGANIZACIÓN
   - OrganizacionMiembroCrear
   - OrganizacionMiembroRespuesta

3. SIEMBRA
   - SiembraBase
   - SiembraCreate
   - SiembraRespuesta

4. INFORMACIÓN DEL PROPIETARIO DE ORGANIZACIÓN
   - OrganizacionPropietarioRespuesta

5. INVESTIGADORES DISPONIBLES
   - InvestigadorDisponibleRespuesta

6. COMUNIDAD
   - ComunidadBase
   - ComunidadCrear
   - ComunidadRespuesta

7. CLAVE API
   - ApiKeyCrear

==================== FUNCIONALIDAD ====================

- Organizaciones: permite registrar organizaciones y consultar su información,
  incluyendo su propietario y estado de actividad.
- Miembros: permite registrar usuarios como integrantes de una organización
  y consultar su fecha de ingreso y estado.
- Siembra: permite registrar información del ciclo agrícola, fechas de siembra,
  corte y cosecha, densidad y rendimiento.
- Edad del cultivo: incluye campos para representar la edad de la siembra
  en días, meses y años.
- Propietarios: permite consultar el nombre y correo electrónico del
  propietario de una organización.
- Investigadores: define la estructura de respuesta para consultar
  investigadores disponibles.
- Comunidades: permite registrar información territorial, cultural,
  ecológica y relacionada con la presencia de maíz nativo.
- Validaciones: establece límites de longitud para nombres y rangos de
  puntuación de diversidad ecológica y riqueza cultural.
- Claves API: define el esquema para registrar el nombre de una integración
  o servicio externo.
"""
from uuid import UUID
from datetime import datetime, date
from typing import Optional

from pydantic import BaseModel, Field


class OrganizacionCrear(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=200)
    descripcion: str | None = None
    propietario_id: UUID


class OrganizacionRespuesta(BaseModel):
    id: UUID
    nombre: str
    descripcion: str | None = None
    propietario_id: UUID
    activo: bool

    class Config:
        from_attributes = True


class OrganizacionMiembroCrear(BaseModel):
    usuario_id: UUID


class OrganizacionMiembroRespuesta(BaseModel):
    id: UUID
    organizacion_id: UUID
    usuario_id: UUID
    fecha_ingreso: datetime
    activo: bool

    class Config:
        from_attributes = True

# =================== SIEMBRA ===================

class SiembraBase(BaseModel):
    parcela_id: UUID
    germoplasma_id: UUID
    fecha_siembra: Optional[date] = None
    fecha_corte: Optional[date] = None
    fecha_cosecha: Optional[date] = None
    densidad: Optional[float] = None
    rendimiento_kg_ha: Optional[float] = None
    ciclo_agricola: Optional[str] = None


class SiembraCreate(SiembraBase):
    pass


class SiembraRespuesta(SiembraBase):
    id: UUID
    edad_dias: Optional[int] = None
    edad_meses: Optional[int] = None
    edad_anios: Optional[int] = None

    class Config:
        from_attributes = True

class OrganizacionPropietarioRespuesta(BaseModel):
    organizacion_id: UUID
    organizacion_nombre: str
    propietario_id: UUID
    propietario_nombre: str
    propietario_email: str

    class Config:
        from_attributes = True

class InvestigadorDisponibleRespuesta(BaseModel):
    id: UUID
    nombre_completo: str
    email: str

    class Config:
        from_attributes = True

# =================== COMUNIDAD ===================

class ComunidadBase(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=200)
    nombre_lengua_orig: Optional[str] = None
    tipo: Optional[str] = None
    municipio_id: int
    ubicacion_id: Optional[UUID] = None
    presencia_maiz_nativo: bool = False
    presencia_historica_maiz: bool = False
    diversidad_ecologica_score: Optional[int] = Field(
        default=None,
        ge=1,
        le=5
    )
    riqueza_cultural_score: Optional[int] = Field(
        default=None,
        ge=1,
        le=5
    )
    prioridad_muestreo: str = "media"
    poblacion_total: Optional[int] = None
    num_localidades: Optional[int] = None
    fuente: Optional[str] = "INEGI 2020"


class ComunidadCrear(ComunidadBase):
    pass


class ComunidadRespuesta(ComunidadBase):
    id: UUID
    activo: bool

    class Config:
        from_attributes = True


class ApiKeyCrear(BaseModel):
    nombre: str = Field(
        min_length=1,
        max_length=100,
        description="Nombre de la integración o servicio externo")