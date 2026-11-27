"""
Esquemas Pydantic: Eje Cultural

Descripción:
Define los esquemas de validación, creación, actualización y respuesta para
el registro de información cultural relacionada con los saberes tradicionales,
rituales agrícolas, narrativas orales, gastronomía, transmisión de conocimientos
e identidad cultural de las comunidades.

También incluye los esquemas de los catálogos culturales utilizados para
clasificar y organizar la información registrada.

==================== REGISTROS CULTURALES ====================

1. SABER TRADICIONAL
   - SaberTradicionalBase
   - SaberTradicionalCreate
   - SaberTradicionalUpdate
   - SaberTradicionalOut

2. RITUAL AGRÍCOLA
   - RitualAgricolaBase
   - RitualAgricolaCreate
   - RitualAgricolaUpdate
   - RitualAgricolaOut

3. NARRATIVA ORAL
   - NarrativaOralBase
   - NarrativaOralCreate
   - NarrativaOralUpdate
   - NarrativaOralOut

4. GASTRONOMÍA TRADICIONAL
   - GastronomiaTradicionalBase
   - GastronomiaTradicionalCreate
   - GastronomiaTradicionalUpdate
   - GastronomiaTradicionalOut

5. TRANSMISIÓN DE CONOCIMIENTO
   - TransmisionConocimientoBase
   - TransmisionConocimientoCreate
   - TransmisionConocimientoUpdate
   - TransmisionConocimientoOut

6. IDENTIDAD CULTURAL
   - IdentidadCulturalBase
   - IdentidadCulturalCreate
   - IdentidadCulturalUpdate
   - IdentidadCulturalOut

7. NOMBRE DE LENGUA ORIGINARIA
   - NombreLenguaOriginariaBase
   - NombreLenguaOriginariaCreate
   - NombreLenguaOriginariaUpdate
   - NombreLenguaOriginariaOut

==================== CATÁLOGOS CULTURALES ====================

8. TIPO DE RITUAL AGRÍCOLA
   - TipoRitualAgricolaBase
   - TipoRitualAgricolaCreate
   - TipoRitualAgricola

9. TIPO DE NARRATIVA ORAL
   - TipoNarrativaOralBase
   - TipoNarrativaOralCreate
   - TipoNarrativaOral

10. CATEGORÍA DE SABER AGRÍCOLA
    - CategoriaSaberAgricolaBase
    - CategoriaSaberAgricolaCreate
    - CategoriaSaberAgricola

11. OCASIÓN
    - OcasionBase
    - OcasionCreate
    - Ocasion

12. MECANISMO DE TRANSMISIÓN
    - MecanismoTransmisionBase
    - MecanismoTransmisionCreate
    - MecanismoTransmision

13. VÍNCULO CON EL MAÍZ
    - VinculoMaizBase
    - VinculoMaizCreate
    - VinculoMaiz

==================== FUNCIONALIDAD ====================

- Creación y actualización: define esquemas para validar los datos de los
  registros culturales.
- Respuestas: incorpora identificadores y fechas de creación y actualización.
- Información comunitaria: relaciona los registros culturales con una
  comunidad y permite incluir información en lengua originaria.
- Saberes tradicionales: contempla categorías, generaciones, vigencia,
  importancia y evidencias multimedia.
- Rituales agrícolas: permite registrar fechas aproximadas, participantes,
  elementos utilizados, lugar de realización y relación con el ciclo agrícola.
- Narrativas orales: contempla títulos, transcripciones, resúmenes, temas
  principales y vínculos con el maíz.
- Gastronomía tradicional: permite registrar platillos y sus nombres en
  lengua originaria.
- Catálogos: proporcionan estructuras para clasificar los registros culturales.
- Compatibilidad ORM: utiliza from_attributes = True en los esquemas de
  respuesta para permitir la conversión de objetos ORM a modelos Pydantic.
"""
from pydantic import BaseModel, ConfigDict, Field
from typing import Optional, Literal
from datetime import date, datetime
from uuid import UUID

# --- CULTURALES ---
# --- SABER TRADICIONAL ---
class SaberTradicionalBase(BaseModel):
    productor_id: UUID
    comunidad_id: UUID
    categoria_saber_agricola_id: int
    descripcion: str
    lengua_id: int

    descripcion_lengua_orig: Optional[str] = None

    aprendio_de: Optional[
        Literal[
            "padre",
            "madre",
            "abuelo",
            "abuela",
            "familiar",
            "vecino",
            "comunidad",
            "otro"
        ]
    ] = None

    generaciones_estimadas: Optional[int] = Field(default=None, ge=0)

    esta_vigente: Optional[bool] = True
    razon_perdida: Optional[str] = None

    considera_importante: Optional[bool] = True
    importancia_descripcion: Optional[str] = None

    tiene_evidencia_audio: Optional[bool] = False
    tiene_evidencia_video: Optional[bool] = False
    tiene_evidencia_foto: Optional[bool] = False

    ruta_archivo_multimedia: Optional[str] = None
    fecha_registro: Optional[date] = None
    registrado_por: Optional[str] = None


class SaberTradicionalCreate(SaberTradicionalBase):
    pass


class SaberTradicionalUpdate(BaseModel):
    productor_id: Optional[UUID] = None
    comunidad_id: Optional[UUID] = None
    categoria_saber_agricola_id: Optional[int] = None
    descripcion: Optional[str] = None
    lengua_id: Optional[int] = None

    descripcion_lengua_orig: Optional[str] = None

    aprendio_de: Optional[
        Literal[
            "padre",
            "madre",
            "abuelo",
            "abuela",
            "familiar",
            "vecino",
            "comunidad",
            "otro"
        ]
    ] = None

    generaciones_estimadas: Optional[int] = Field(default=None, ge=0)

    esta_vigente: Optional[bool] = None
    razon_perdida: Optional[str] = None

    considera_importante: Optional[bool] = None
    importancia_descripcion: Optional[str] = None

    tiene_evidencia_audio: Optional[bool] = None
    tiene_evidencia_video: Optional[bool] = None
    tiene_evidencia_foto: Optional[bool] = None

    ruta_archivo_multimedia: Optional[str] = None
    fecha_registro: Optional[date] = None
    registrado_por: Optional[str] = None


class SaberTradicionalOut(SaberTradicionalBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

# --- RITUAL AGRÍCOLA ---
class RitualAgricolaBase(BaseModel):
    comunidad_id: UUID
    nombre: str = Field(max_length=200)

    nombre_lengua_orig: Optional[str] = Field(
        default=None,
        max_length=200
    )

    lengua_id: Optional[int] = None

    tipo_ritual_agricola_id: int

    mes_aproximado: Optional[int] = Field(
        default=None,
        ge=1,
        le=12
    )

    vinculado_ciclo_agricola: Optional[
        Literal[
            "Primavera-Verano",
            "Otoño-Invierno",
            "ambos",
            "sin_ciclo_fijo"
        ]
    ] = None

    descripcion: str
    descripcion_lengua_orig: Optional[str] = None

    participantes: Optional[str] = None
    elementos_utilizados: Optional[str] = None

    lugar_realizacion: Optional[str] = Field(
        default=None,
        max_length=200
    )

    frecuencia_actual: Optional[
        Literal[
            "anual",
            "ocasional",
            "en_desuso",
            "recuperado",
            "desconocido"
        ]
    ] = None

    esta_vigente: Optional[bool] = True

    razon_perdida: Optional[str] = None
    esfuerzos_recuperacion: Optional[str] = None

    tiene_evidencia_audio: Optional[bool] = False
    tiene_evidencia_video: Optional[bool] = False
    tiene_evidencia_foto: Optional[bool] = False

    ruta_archivo_multimedia: Optional[str] = None
    fecha_registro: Optional[date] = None
    registrado_por: Optional[str] = None


class RitualAgricolaCreate(RitualAgricolaBase):
    pass


class RitualAgricolaUpdate(BaseModel):
    comunidad_id: Optional[UUID] = None
    nombre: Optional[str] = Field(default=None, max_length=200)

    nombre_lengua_orig: Optional[str] = Field(
        default=None,
        max_length=200
    )

    lengua_id: Optional[int] = None
    tipo_ritual_agricola_id: Optional[int] = None

    mes_aproximado: Optional[int] = Field(
        default=None,
        ge=1,
        le=12
    )

    vinculado_ciclo_agricola: Optional[
        Literal[
            "Primavera-Verano",
            "Otoño-Invierno",
            "ambos",
            "sin_ciclo_fijo"
        ]
    ] = None

    descripcion: Optional[str] = None
    descripcion_lengua_orig: Optional[str] = None

    participantes: Optional[str] = None
    elementos_utilizados: Optional[str] = None

    lugar_realizacion: Optional[str] = Field(
        default=None,
        max_length=200
    )

    frecuencia_actual: Optional[
        Literal[
            "anual",
            "ocasional",
            "en_desuso",
            "recuperado",
            "desconocido"
        ]
    ] = None

    esta_vigente: Optional[bool] = None

    razon_perdida: Optional[str] = None
    esfuerzos_recuperacion: Optional[str] = None

    tiene_evidencia_audio: Optional[bool] = None
    tiene_evidencia_video: Optional[bool] = None
    tiene_evidencia_foto: Optional[bool] = None

    ruta_archivo_multimedia: Optional[str] = None
    fecha_registro: Optional[date] = None
    registrado_por: Optional[str] = None


class RitualAgricolaOut(RitualAgricolaBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# --- NARRATIVA ORAL ---
class NarrativaOralBase(BaseModel):
    comunidad_id: UUID
    productor_id: UUID
    tipo_narrativa_oral_id: int

    titulo: Optional[str] = Field(default=None, max_length=300)
    titulo_lengua_orig: Optional[str] = Field(default=None, max_length=300)
    lengua_id: Optional[int] = None

    contenido_resumen: str
    contenido_transcripcion: Optional[str] = None
    contenido_lengua_orig: Optional[str] = None
    temas_principales: Optional[str] = None

    vinculo_maiz_id: Optional[int] = None
    descripcion_vinculo_maiz: Optional[str] = None

    circunstancia_narracion: Optional[str] = None
    audiencia_habitual: Optional[str] = Field(default=None, max_length=100)
    aprendio_de: Optional[str] = Field(default=None, max_length=100)

    generaciones_estimadas: Optional[int] = Field(default=None, ge=0)

    esta_vigente: Optional[bool] = True
    tiene_audio: Optional[bool] = False
    tiene_video: Optional[bool] = False

    ruta_archivo_multimedia: Optional[str] = Field(default=None, max_length=500)
    fecha_registro: Optional[date] = None


class NarrativaOralCreate(NarrativaOralBase):
    pass


class NarrativaOralUpdate(BaseModel):
    comunidad_id: Optional[UUID] = None
    productor_id: Optional[UUID] = None
    tipo_narrativa_oral_id: Optional[int] = None

    titulo: Optional[str] = Field(default=None, max_length=300)
    titulo_lengua_orig: Optional[str] = Field(default=None, max_length=300)
    lengua_id: Optional[int] = None

    contenido_resumen: Optional[str] = None
    contenido_transcripcion: Optional[str] = None
    contenido_lengua_orig: Optional[str] = None
    temas_principales: Optional[str] = None

    vinculo_maiz_id: Optional[int] = None
    descripcion_vinculo_maiz: Optional[str] = None

    circunstancia_narracion: Optional[str] = None
    audiencia_habitual: Optional[str] = Field(default=None, max_length=100)
    aprendio_de: Optional[str] = Field(default=None, max_length=100)

    generaciones_estimadas: Optional[int] = Field(default=None, ge=0)

    esta_vigente: Optional[bool] = None
    tiene_audio: Optional[bool] = None
    tiene_video: Optional[bool] = None

    ruta_archivo_multimedia: Optional[str] = Field(default=None, max_length=500)
    fecha_registro: Optional[date] = None


class NarrativaOralOut(NarrativaOralBase):
    id: int
    registrado_por: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# --- GASTRONOMIA TRADICIONAL ---
class GastronomiaTradicionalBase(BaseModel):
    comunidad_id: UUID

    nombre_platillo: str = Field(max_length=200)
    nombre_lengua_orig: Optional[str] = Field(default=None, max_length=200)

    lengua_id: Optional[int] = None
    uso_maiz_id: Optional[int] = None
    ocasion_id: Optional[int] = None

    ingredientes_principales: Optional[str] = None
    descripcion_preparacion: Optional[str] = None
    descripcion_lengua_orig: Optional[str] = None

    variedad_maiz_preferida: Optional[str] = Field(default=None, max_length=200)
    color_grano_preferido: Optional[str] = Field(default=None, max_length=100)

    significado_cultural: Optional[str] = None

    vinculo_ritual: Optional[bool] = False
    ritual_asociado: Optional[str] = Field(default=None, max_length=200)

    frecuencia_preparacion: Optional[
        Literal[
            "diaria",
            "semanal",
            "mensual",
            "estacional",
            "festiva",
            "en_desuso"
        ]
    ] = None

    esta_vigente: Optional[bool] = True
    razon_perdida: Optional[str] = None

    tiene_foto: Optional[bool] = False
    tiene_video: Optional[bool] = False

    ruta_archivo_multimedia: Optional[str] = Field(default=None, max_length=500)
    fecha_registro: Optional[date] = None


class GastronomiaTradicionalCreate(GastronomiaTradicionalBase):
    pass


class GastronomiaTradicionalUpdate(BaseModel):
    comunidad_id: Optional[UUID] = None

    nombre_platillo: Optional[str] = Field(default=None, max_length=200)
    nombre_lengua_orig: Optional[str] = Field(default=None, max_length=200)

    lengua_id: Optional[int] = None
    uso_maiz_id: Optional[int] = None
    ocasion_id: Optional[int] = None

    ingredientes_principales: Optional[str] = None
    descripcion_preparacion: Optional[str] = None
    descripcion_lengua_orig: Optional[str] = None

    variedad_maiz_preferida: Optional[str] = Field(default=None, max_length=200)
    color_grano_preferido: Optional[str] = Field(default=None, max_length=100)

    significado_cultural: Optional[str] = None

    vinculo_ritual: Optional[bool] = None
    ritual_asociado: Optional[str] = Field(default=None, max_length=200)

    frecuencia_preparacion: Optional[
        Literal[
            "diaria",
            "semanal",
            "mensual",
            "estacional",
            "festiva",
            "en_desuso"
        ]
    ] = None

    esta_vigente: Optional[bool] = None
    razon_perdida: Optional[str] = None

    tiene_foto: Optional[bool] = None
    tiene_video: Optional[bool] = None

    ruta_archivo_multimedia: Optional[str] = Field(default=None, max_length=500)
    fecha_registro: Optional[date] = None


class GastronomiaTradicionalOut(GastronomiaTradicionalBase):
    id: int
    registrado_por: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class GastronomiaProductorCreate(BaseModel):
    gastronomia_id: int
    productor_id: UUID
    es_preparador: Optional[bool] = True


class GastronomiaProductorUpdate(BaseModel):
    es_preparador: Optional[bool] = None


class GastronomiaProductorOut(BaseModel):
    gastronomia_id: int
    productor_id: UUID
    es_preparador: Optional[bool] = True

    model_config = ConfigDict(from_attributes=True)

# --- TRANSMISION CONOCIMIENTO ---
class TransmisionConocimientoBase(BaseModel):

    productor_id: Optional[UUID] = None

    recibio_conocimiento_familiar: Optional[bool] = False
    generacion_transmisora: Optional[
        Literal["bisabuelos", "abuelos", "padres", "tios", "comunidad", "otro"]
    ] = None

    edad_inicio_aprendizaje: Optional[int] = Field(
        None, ge=0, le=100
    )

    transmite_a_hijos: Optional[bool] = False
    transmite_a_nietos: Optional[bool] = False
    transmite_a_comunidad: Optional[bool] = False
    transmite_a_jovenes: Optional[bool] = False

    mecanismo_transmision_id: Optional[int] = None
    descripcion_transmision: Optional[str] = None

    hay_barreras: Optional[bool] = False
    barrera_migracion_jovenes: Optional[bool] = False
    barrera_desinteres: Optional[bool] = False
    barrera_escolarizacion: Optional[bool] = False
    barrera_cambio_cultivos: Optional[bool] = False
    barrera_perdida_lengua: Optional[bool] = False
    barreras_otras: Optional[str] = None

    percibe_riesgo_perdida: Optional[bool] = False

    nivel_riesgo_percibido: Optional[
        Literal["bajo", "medio", "alto", "critico"]
    ] = None

    descripcion_riesgo: Optional[str] = None

    tiene_iniciativas_preservacion: Optional[bool] = False
    descripcion_iniciativas: Optional[str] = None
    propuestas_preservacion: Optional[str] = None

    fecha_registro: Optional[date] = None


class TransmisionConocimientoCreate(TransmisionConocimientoBase):
    pass


class TransmisionConocimientoUpdate(BaseModel):

    productor_id: Optional[UUID] = None

    recibio_conocimiento_familiar: Optional[bool] = None
    generacion_transmisora: Optional[
        Literal["bisabuelos", "abuelos", "padres", "tios", "comunidad", "otro"]
    ] = None

    edad_inicio_aprendizaje: Optional[int] = Field(
        None, ge=0, le=100
    )

    transmite_a_hijos: Optional[bool] = None
    transmite_a_nietos: Optional[bool] = None
    transmite_a_comunidad: Optional[bool] = None
    transmite_a_jovenes: Optional[bool] = None

    mecanismo_transmision_id: Optional[int] = None
    descripcion_transmision: Optional[str] = None

    hay_barreras: Optional[bool] = None
    barrera_migracion_jovenes: Optional[bool] = None
    barrera_desinteres: Optional[bool] = None
    barrera_escolarizacion: Optional[bool] = None
    barrera_cambio_cultivos: Optional[bool] = None
    barrera_perdida_lengua: Optional[bool] = None
    barreras_otras: Optional[str] = None

    percibe_riesgo_perdida: Optional[bool] = None
    nivel_riesgo_percibido: Optional[
        Literal["bajo", "medio", "alto", "critico"]
    ] = None

    descripcion_riesgo: Optional[str] = None

    tiene_iniciativas_preservacion: Optional[bool] = None
    descripcion_iniciativas: Optional[str] = None
    propuestas_preservacion: Optional[str] = None

    fecha_registro: Optional[date] = None


class TransmisionConocimientoOut(TransmisionConocimientoBase):

    id: int
    registrado_por: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# --- IDENTIDAD CULTURAL ---
class IdentidadCulturalBase(BaseModel):
    productor_id: Optional[UUID] = None

    se_identifica_etnia: Optional[bool] = False
    etnia_nombre: Optional[str] = None

    habla_lengua_originaria: Optional[bool] = False
    lengua_id: Optional[int] = None
    nivel_dominio_lengua: Optional[
        Literal["nativo", "fluido", "basico", "comprende_solo"]
    ] = None

    maiz_es_parte_identidad: Optional[bool] = False
    descripcion_vinculo_identidad: Optional[str] = None
    descripcion_vinculo_lengua_orig: Optional[str] = None

    se_siente_orgulloso_maiz_nativo: Optional[bool] = False
    razon_orgullo: Optional[str] = None

    valora_diversidad_variedades: Optional[bool] = False
    descripcion_valoracion: Optional[str] = None

    se_siente_guardian_semillas: Optional[bool] = False
    descripcion_responsabilidad: Optional[str] = None

    percibe_perdida_cultura_maiz: Optional[bool] = False
    descripcion_perdida_cultural: Optional[str] = None
    factores_perdida: Optional[str] = None

    apoyos_para_identidad: Optional[str] = None

    fecha_registro: Optional[date] = None
    registrado_por: Optional[str] = None


class IdentidadCulturalCreate(IdentidadCulturalBase):
    pass


class IdentidadCulturalUpdate(BaseModel):
    productor_id: Optional[UUID] = None

    se_identifica_etnia: Optional[bool] = None
    etnia_nombre: Optional[str] = None

    habla_lengua_originaria: Optional[bool] = None
    lengua_id: Optional[int] = None
    nivel_dominio_lengua: Optional[
        Literal["nativo", "fluido", "basico", "comprende_solo"]
    ] = None

    maiz_es_parte_identidad: Optional[bool] = None
    descripcion_vinculo_identidad: Optional[str] = None
    descripcion_vinculo_lengua_orig: Optional[str] = None

    se_siente_orgulloso_maiz_nativo: Optional[bool] = None
    razon_orgullo: Optional[str] = None

    valora_diversidad_variedades: Optional[bool] = None
    descripcion_valoracion: Optional[str] = None

    se_siente_guardian_semillas: Optional[bool] = None
    descripcion_responsabilidad: Optional[str] = None

    percibe_perdida_cultura_maiz: Optional[bool] = None
    descripcion_perdida_cultural: Optional[str] = None
    factores_perdida: Optional[str] = None

    apoyos_para_identidad: Optional[str] = None
    fecha_registro: Optional[date] = None


class IdentidadCulturalOut(IdentidadCulturalBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# --- NOMBRE LENGUA ORIGINARIA ---
class NombreLenguaOriginariaBase(BaseModel):

    germoplasma_id: Optional[UUID] = None
    lengua_id: Optional[int] = None
    comunidad_id: Optional[UUID] = None

    nombre: str = Field(..., min_length=1, max_length=300)

    transcripcion_fonetica: Optional[str] = None
    escritura_oficial: Optional[str] = None

    significado_literal: Optional[str] = None
    significado_cultural: Optional[str] = None
    contexto_uso: Optional[str] = None

    tiene_variantes: Optional[bool] = False
    variantes: Optional[str] = None

    informante_id: Optional[UUID] = None

    es_nombre_vigente: Optional[bool] = True

    notas_linguisticas: Optional[str] = None
    fecha_registro: Optional[date] = None


class NombreLenguaOriginariaCreate(NombreLenguaOriginariaBase):
    pass


class NombreLenguaOriginariaUpdate(BaseModel):

    germoplasma_id: Optional[UUID] = None
    lengua_id: Optional[int] = None
    comunidad_id: Optional[UUID] = None

    nombre: Optional[str] = Field(None, min_length=1, max_length=300)

    transcripcion_fonetica: Optional[str] = None
    escritura_oficial: Optional[str] = None

    significado_literal: Optional[str] = None
    significado_cultural: Optional[str] = None
    contexto_uso: Optional[str] = None

    tiene_variantes: Optional[bool] = None
    variantes: Optional[str] = None

    informante_id: Optional[UUID] = None

    es_nombre_vigente: Optional[bool] = None

    notas_linguisticas: Optional[str] = None
    fecha_registro: Optional[date] = None


class NombreLenguaOriginariaOut(NombreLenguaOriginariaBase):

    id: int
    registrado_por: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class TipoRitualAgricolaBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class TipoRitualAgricolaCreate(TipoRitualAgricolaBase):
	pass
class TipoRitualAgricola(TipoRitualAgricolaBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class TipoNarrativaOralBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class TipoNarrativaOralCreate(TipoNarrativaOralBase):
	pass
class TipoNarrativaOral(TipoNarrativaOralBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class CategoriaSaberAgricolaBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class CategoriaSaberAgricolaCreate(CategoriaSaberAgricolaBase):
	pass
class CategoriaSaberAgricola(CategoriaSaberAgricolaBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class OcasionBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class OcasionCreate(OcasionBase):
	pass
class Ocasion(OcasionBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class MecanismoTransmisionBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class MecanismoTransmisionCreate(MecanismoTransmisionBase):
	pass
class MecanismoTransmision(MecanismoTransmisionBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class VinculoMaizBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class VinculoMaizCreate(VinculoMaizBase):
	pass
class VinculoMaiz(VinculoMaizBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True