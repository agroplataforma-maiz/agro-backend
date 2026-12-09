"""
Esquemas Pydantic: Eje Ambiental

Descripción:
Define los esquemas de validación, creación y respuesta para los catálogos
ambientales relacionados con el uso del suelo, eventos climáticos,
variables ambientales y tipos de amenazas.

==================== MODELOS ====================

1. CLASE DE USO DE SUELO
   - ClaseUsoSueloBase
   - ClaseUsoSueloCreate
   - ClaseUsoSuelo

2. TIPO DE EVENTO CLIMÁTICO
   - TipoEventoClimaticoBase
   - TipoEventoClimaticoCreate
   - TipoEventoClimatico

3. VARIABLE AMBIENTAL
   - VariableAmbientalBase
   - VariableAmbientalCreate
   - VariableAmbiental

4. TIPO DE AMENAZA
   - TipoAmenazaBase
   - TipoAmenazaCreate
   - TipoAmenaza

==================== FUNCIONALIDAD ====================

- Esquemas Base: definen los campos y tipos de datos de cada catálogo.
- Esquemas Create: permiten validar los datos para la creación de registros.
- Esquemas de respuesta: incorporan identificadores y fechas de registro.
- Campos opcionales: permiten registrar información ambiental sin obligar
  a proporcionar todos los atributos.
- Compatibilidad ORM: utiliza from_attributes = True para permitir la
  conversión de objetos ORM de SQLAlchemy a esquemas Pydantic.
"""
from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing import Optional, Literal
from datetime import date, datetime
from uuid import UUID
from decimal import Decimal

# =================== AMBIENTAL ===================
class ClaseUsoSueloBase(BaseModel):
	codigo: str
	nombre: str
	categoria_general: Optional[str] = None
	descripcion: Optional[str] = None
	relevante_maiz: Optional[bool] = None
	activo: Optional[bool] = None
class ClaseUsoSueloCreate(ClaseUsoSueloBase):
	pass
class ClaseUsoSuelo(ClaseUsoSueloBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class TipoEventoClimaticoBase(BaseModel):
	nombre: str
	severidad_base: Optional[int] = None
	descripcion: Optional[str] = None
class TipoEventoClimaticoCreate(TipoEventoClimaticoBase):
	pass
class TipoEventoClimatico(TipoEventoClimaticoBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class VariableAmbientalBase(BaseModel):
	nombre: str
	unidad: Optional[str] = None
	valor_min: Optional[float] = None
	valor_max: Optional[float] = None
class VariableAmbientalCreate(VariableAmbientalBase):
	pass
class VariableAmbiental(VariableAmbientalBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class TipoAmenazaBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class TipoAmenazaCreate(TipoAmenazaBase):
	pass
class TipoAmenaza(TipoAmenazaBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True
  
class ClaseUsoSueloUpdate(BaseModel):
    codigo: Optional[str] = None
    nombre: Optional[str] = None
    categoria_general: Optional[str] = None
    descripcion: Optional[str] = None
    relevante_maiz: Optional[bool] = None
    activo: Optional[bool] = None


class TipoEventoClimaticoUpdate(BaseModel):
    nombre: Optional[str] = None
    severidad_base: Optional[int] = None
    descripcion: Optional[str] = None


class VariableAmbientalUpdate(BaseModel):
    nombre: Optional[str] = None
    unidad: Optional[str] = None
    valor_min: Optional[float] = None
    valor_max: Optional[float] = None


class TipoAmenazaUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
      
TipoEstacion = Literal["fisica", "virtual", "satelital", "API"]
class EstacionMeteorologicaBase(BaseModel):
    nombre: str = Field(min_length=1, max_length=200)
    tipo: TipoEstacion

    fuente_informacion_id: Optional[int] = None
    municipio_id: Optional[int] = None
    ubicacion_id: Optional[UUID] = None

    activa: bool = True
    fecha_instalacion: Optional[date] = None


class EstacionMeteorologicaCreate(EstacionMeteorologicaBase):
    pass


class EstacionMeteorologicaUpdate(BaseModel):
    nombre: Optional[str] = Field(default=None, max_length=200)
    tipo: Optional[TipoEstacion] = None
    fuente_informacion_id: Optional[int] = None
    municipio_id: Optional[int] = None
    ubicacion_id: Optional[UUID] = None
    activa: Optional[bool] = None
    fecha_instalacion: Optional[date] = None


class EstacionMeteorologicaOut(EstacionMeteorologicaBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
    
class MedicionAmbientalBase(BaseModel):
    ubicacion_id: Optional[UUID] = None
    estacion_id: Optional[int] = None

    temperatura_c: Optional[Decimal] = Field(default=None, ge=-80, le=60)
    humedad_pct: Optional[Decimal] = Field(default=None, ge=0, le=100)
    precipitacion_mm: Optional[Decimal] = Field(default=None, ge=0)
    radiacion_solar: Optional[Decimal] = Field(default=None, ge=0)
    velocidad_viento: Optional[Decimal] = Field(default=None, ge=0)
    direccion_viento: Optional[Decimal] = Field(default=None, ge=0, lt=360)
    presion_atm_hpa: Optional[Decimal] = Field(default=None, ge=800, le=1100)

    fecha_medicion: datetime

    fuente_informacion_id: Optional[int] = None

    @model_validator(mode="after")
    def validar_referencia(self):
        if self.ubicacion_id is None and self.estacion_id is None:
            raise ValueError(
                "Debe proporcionar una ubicación o una estación meteorológica."
            )
        return self


class MedicionAmbientalCreate(MedicionAmbientalBase):
    pass


class MedicionAmbientalUpdate(BaseModel):
    ubicacion_id: Optional[UUID] = None
    estacion_id: Optional[int] = None
    temperatura_c: Optional[Decimal] = Field(default=None, ge=-80, le=60)
    humedad_pct: Optional[Decimal] = Field(default=None, ge=0, le=100)
    precipitacion_mm: Optional[Decimal] = Field(default=None, ge=0)
    radiacion_solar: Optional[Decimal] = Field(default=None, ge=0)
    velocidad_viento: Optional[Decimal] = Field(default=None, ge=0)
    direccion_viento: Optional[Decimal] = Field(default=None, ge=0, lt=360)
    presion_atm_hpa: Optional[Decimal] = Field(default=None, ge=800, le=1100)
    fecha_medicion: Optional[datetime] = None
    fuente_informacion_id: Optional[int] = None


class MedicionAmbientalOut(MedicionAmbientalBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
    
    
    
EstadoVegetacion = Literal["muy_bajo", "bajo", "moderado", "alto", "muy_alto"]
class IndiceVegetacionBase(BaseModel):
    imagen_id: Optional[int] = None
    ubicacion_id: Optional[UUID] = None
    parcela_id: Optional[UUID] = None

    fecha_calculo: date

    ndvi: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    ndwi: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    gndvi: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    ndmi: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    evi: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    lai: Optional[Decimal] = Field(default=None, ge=0)

    estado_vegetacion: Optional[EstadoVegetacion] = None

    estres_hidrico: bool = False
    estres_termico: bool = False

    plataforma: Optional[str] = Field(default=None, max_length=100)
    script_version: Optional[str] = Field(default=None, max_length=20)
    notas: Optional[str] = None


class IndiceVegetacionCreate(IndiceVegetacionBase):
    pass


class IndiceVegetacionUpdate(BaseModel):
    imagen_id: Optional[int] = None
    ubicacion_id: Optional[UUID] = None
    parcela_id: Optional[UUID] = None
    fecha_calculo: Optional[date] = None
    ndvi: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    ndwi: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    gndvi: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    ndmi: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    evi: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    lai: Optional[Decimal] = Field(default=None, ge=0)
    estado_vegetacion: Optional[EstadoVegetacion] = None
    estres_hidrico: Optional[bool] = None
    estres_termico: Optional[bool] = None
    plataforma: Optional[str] = None
    script_version: Optional[str] = None
    notas: Optional[str] = None


class IndiceVegetacionOut(IndiceVegetacionBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class SerieNDVIBase(BaseModel):
    parcela_id: UUID
    fecha: date

    ndvi_promedio: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    ndvi_max: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    ndvi_min: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    ndvi_std: Optional[Decimal] = Field(default=None, ge=0)
    nubosidad_pct: Optional[Decimal] = Field(default=None, ge=0, le=100)

    fuente: Optional[str] = Field(default=None, max_length=50)


class SerieNDVICreate(SerieNDVIBase):
    pass


class SerieNDVIUpdate(BaseModel):
    parcela_id: Optional[UUID] = None
    fecha: Optional[date] = None
    ndvi_promedio: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    ndvi_max: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    ndvi_min: Optional[Decimal] = Field(default=None, ge=-1, le=1)
    ndvi_std: Optional[Decimal] = Field(default=None, ge=0)
    nubosidad_pct: Optional[Decimal] = Field(default=None, ge=0, le=100)
    fuente: Optional[str] = None


class SerieNDVIOut(SerieNDVIBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


    
TexturaSuelo = Literal["arcilloso", "limoso", "arenoso", "franco", "otro"]
DisponibilidadAgua = Literal["temporal", "riego", "mixto", "escasa", "no_disponible"]
CoberturaVegetal = Literal["menor_25", "25_50", "50_75", "mayor_75"]
HumedadSuelo = Literal["seco", "moderadamente", "humedo", "saturado"]
PresenciaErosion = Literal["ninguna", "leve", "moderada", "severa"]
class CondicionEdaficaBase(BaseModel):
    parcela_id: Optional[UUID] = None

    tipo_suelo: Optional[str] = Field(default=None, max_length=100)
    textura: Optional[TexturaSuelo] = None

    ph: Optional[Decimal] = Field(default=None, ge=0, le=14)
    materia_organica_pct: Optional[Decimal] = Field(default=None, ge=0)

    nitrogeno_ppm: Optional[Decimal] = None
    fosforo_ppm: Optional[Decimal] = None
    potasio_ppm: Optional[Decimal] = None
    capacidad_campo_pct: Optional[Decimal] = None

    disponibilidad_agua: Optional[DisponibilidadAgua] = None
    hay_fuente_agua_cercana: bool = False

    distancia_fuente_agua_m: Optional[Decimal] = Field(default=None, ge=0)

    cobertura_vegetal: Optional[CoberturaVegetal] = None
    cobertura_arborea: Optional[str] = None
    condicion_humedad_suelo: Optional[HumedadSuelo] = None
    presencia_erosion: Optional[PresenciaErosion] = None

    pendiente_estimada_pct: Optional[Decimal] = Field(default=None, ge=0, le=100)

    fuente_informacion_id: Optional[int] = None
    fecha_muestreo: Optional[date] = None


class CondicionEdaficaCreate(CondicionEdaficaBase):
    pass


class CondicionEdaficaUpdate(BaseModel):
    parcela_id: Optional[UUID] = None
    tipo_suelo: Optional[str] = None
    textura: Optional[TexturaSuelo] = None
    ph: Optional[Decimal] = Field(default=None, ge=0, le=14)
    materia_organica_pct: Optional[Decimal] = Field(default=None, ge=0)
    nitrogeno_ppm: Optional[Decimal] = None
    fosforo_ppm: Optional[Decimal] = None
    potasio_ppm: Optional[Decimal] = None
    capacidad_campo_pct: Optional[Decimal] = None
    disponibilidad_agua: Optional[DisponibilidadAgua] = None
    hay_fuente_agua_cercana: Optional[bool] = None
    distancia_fuente_agua_m: Optional[Decimal] = Field(default=None, ge=0)
    cobertura_vegetal: Optional[CoberturaVegetal] = None
    cobertura_arborea: Optional[str] = None
    condicion_humedad_suelo: Optional[HumedadSuelo] = None
    presencia_erosion: Optional[PresenciaErosion] = None
    pendiente_estimada_pct: Optional[Decimal] = Field(default=None, ge=0, le=100)
    fuente_informacion_id: Optional[int] = None
    fecha_muestreo: Optional[date] = None


class CondicionEdaficaOut(CondicionEdaficaBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True) 



NivelRiesgo = Literal["bajo", "medio", "alto", "critico"]
FuenteDeteccion = Literal["imagen_satelital", "vuelo_dron", "entrevista_campo", "reporte_institucional", "modelo_ML", "otro"]
class AmenazaBase(BaseModel):
    tipo_amenaza_id: Optional[int] = None

    descripcion: Optional[str] = None
    nivel_riesgo: NivelRiesgo

    presencia_transgenicos: bool = False
    distancia_transgenicos_m: Optional[Decimal] = Field(default=None, ge=0)

    riesgo_deforestacion: bool = False

    obs_amenazas_campo: Optional[str] = None
    colindancias: Optional[str] = None

    fuente_deteccion: Optional[FuenteDeteccion] = None

    fecha_deteccion: date

    municipio_id: Optional[int] = None
    ubicacion_id: Optional[UUID] = None

    area_afectada_ha: Optional[Decimal] = Field(default=None, ge=0)

    poligono: Optional[dict] = None

    esta_activa: bool = True
    acciones_propuestas: Optional[str] = None


class AmenazaCreate(AmenazaBase):
    pass


class AmenazaUpdate(BaseModel):
    tipo_amenaza_id: Optional[int] = None
    descripcion: Optional[str] = None
    nivel_riesgo: Optional[NivelRiesgo] = None
    presencia_transgenicos: Optional[bool] = None
    distancia_transgenicos_m: Optional[Decimal] = Field(default=None, ge=0)
    riesgo_deforestacion: Optional[bool] = None
    obs_amenazas_campo: Optional[str] = None
    colindancias: Optional[str] = None
    fuente_deteccion: Optional[FuenteDeteccion] = None
    fecha_deteccion: Optional[date] = None
    municipio_id: Optional[int] = None
    ubicacion_id: Optional[UUID] = None
    area_afectada_ha: Optional[Decimal] = Field(default=None, ge=0)
    poligono: Optional[dict] = None
    esta_activa: Optional[bool] = None
    acciones_propuestas: Optional[str] = None


class AmenazaOut(AmenazaBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)                     