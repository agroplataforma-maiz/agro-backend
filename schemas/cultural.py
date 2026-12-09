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

    descripcion: str = Field(..., min_length=1)
    descripcion_lengua_orig: Optional[str] = None

    lengua_id: int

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

    generaciones_estimadas: Optional[int] = Field(
        default=None,
        ge=0
    )

    esta_vigente: bool = True
    razon_perdida: Optional[str] = None

    considera_importante: bool = True
    importancia_descripcion: Optional[str] = None


class SaberTradicionalCrear(SaberTradicionalBase):
    registrado_por: Optional[str] = None


class SaberTradicionalActualizar(BaseModel):
    productor_id: Optional[UUID] = None
    comunidad_id: Optional[UUID] = None
    categoria_saber_agricola_id: Optional[int] = None

    descripcion: Optional[str] = None
    descripcion_lengua_orig: Optional[str] = None
    lengua_id: Optional[int] = None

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

    generaciones_estimadas: Optional[int] = Field(
        default=None,
        ge=0
    )

    esta_vigente: Optional[bool] = None
    razon_perdida: Optional[str] = None

    considera_importante: Optional[bool] = None
    importancia_descripcion: Optional[str] = None

    registrado_por: Optional[str] = None


class MultimediaSaberTradicional(BaseModel):
    tipo_medio: Literal["foto", "audio", "video"]
    descripcion: Optional[str] = None
    fecha_captura: Optional[datetime] = None


class SaberTradicionalRespuesta(SaberTradicionalBase):
    id: str
    registrado_por: Optional[str] = None

    tiene_evidencia_audio: bool = False
    tiene_evidencia_video: bool = False
    tiene_evidencia_foto: bool = False

    fecha_registro: date
    created_at: datetime
    updated_at: datetime

    multimedia: list = []

    model_config = ConfigDict(from_attributes=True)

# --- RITUAL AGRÍCOLA ---
class RitualProductor(BaseModel):
    productor_id: UUID
    rol: Optional[str] = None


class RitualAgricolaBase(BaseModel):
    comunidad_id: UUID

    nombre: str = Field(..., min_length=1, max_length=200)
    nombre_lengua_orig: Optional[str] = None
    lengua_id: Optional[int] = None

    tipo_ritual_agricola_id: int
    mes_aproximado: Optional[int] = Field(
        default=None,
        ge=1,
        le=12
    )

    vinculado_ciclo_agricola: Optional[Literal[
        "Primavera-Verano",
        "Otoño-Invierno",
        "ambos",
        "sin_ciclo_fijo"
    ]] = None

    descripcion: str = Field(..., min_length=1)
    descripcion_lengua_orig: Optional[str] = None
    participantes: Optional[str] = None
    elementos_utilizados: Optional[str] = None
    lugar_realizacion: Optional[str] = None

    frecuencia_actual: Optional[Literal[
        "anual",
        "ocasional",
        "en_desuso",
        "recuperado",
        "desconocido"
    ]] = None

    esta_vigente: bool = True
    razon_perdida: Optional[str] = None
    esfuerzos_recuperacion: Optional[str] = None

    productores: list[RitualProductor] = Field(default_factory=list)


class RitualAgricolaCrear(RitualAgricolaBase):
    registrado_por: Optional[str] = None


class RitualAgricolaActualizar(BaseModel):
    comunidad_id: Optional[UUID] = None

    nombre: Optional[str] = None
    nombre_lengua_orig: Optional[str] = None
    lengua_id: Optional[int] = None

    tipo_ritual_agricola_id: Optional[int] = None
    mes_aproximado: Optional[int] = Field(
        default=None,
        ge=1,
        le=12
    )

    vinculado_ciclo_agricola: Optional[Literal[
        "Primavera-Verano",
        "Otoño-Invierno",
        "ambos",
        "sin_ciclo_fijo"
    ]] = None

    descripcion: Optional[str] = None
    descripcion_lengua_orig: Optional[str] = None
    participantes: Optional[str] = None
    elementos_utilizados: Optional[str] = None
    lugar_realizacion: Optional[str] = None

    frecuencia_actual: Optional[Literal[
        "anual",
        "ocasional",
        "en_desuso",
        "recuperado",
        "desconocido"
    ]] = None

    esta_vigente: Optional[bool] = None
    razon_perdida: Optional[str] = None
    esfuerzos_recuperacion: Optional[str] = None

    productores: Optional[list[RitualProductor]] = None
    registrado_por: Optional[str] = None


class RitualAgricolaRespuesta(RitualAgricolaBase):
    id: str

    registrado_por: Optional[str] = None

    tiene_evidencia_audio: bool = False
    tiene_evidencia_video: bool = False
    tiene_evidencia_foto: bool = False

    fecha_registro: date
    created_at: datetime
    updated_at: datetime

    multimedia: list = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
    
# --- NARRATIVA ORAL ---
class NarrativaOralBase(BaseModel):

    comunidad_id: UUID
    productor_id: UUID

    tipo_narrativa_oral_id: int
    titulo: Optional[str] = Field(default=None, max_length=300)
    titulo_lengua_orig: Optional[str] = Field(default=None, max_length=300)
    lengua_id: Optional[int] = None

    contenido_resumen: str = Field(..., min_length=1)
    contenido_transcripcion: Optional[str] = None
    contenido_lengua_orig: Optional[str] = None
    temas_principales: Optional[str] = None

    vinculo_maiz_id: Optional[int] = None
    descripcion_vinculo_maiz: Optional[str] = None

    circunstancia_narracion: Optional[str] = None
    audiencia_habitual: Optional[str] = Field(default=None, max_length=100)

    aprendio_de: Optional[str] = Field(default=None, max_length=100)
    generaciones_estimadas: Optional[int] = Field(default=None, ge=0)
    esta_vigente: bool = True


class NarrativaOralCrear(NarrativaOralBase):

    registrado_por: Optional[str] = None


class NarrativaOralActualizar(BaseModel):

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
    audiencia_habitual: Optional[str] = None

    aprendio_de: Optional[str] = None
    generaciones_estimadas: Optional[int] = Field(default=None, ge=0)
    esta_vigente: Optional[bool] = None

    registrado_por: Optional[str] = None


class NarrativaOralRespuesta(NarrativaOralBase):

    id: str

    registrado_por: Optional[str] = None

    tiene_audio: bool = False
    tiene_video: bool = False

    fecha_registro: date
    created_at: datetime
    updated_at: datetime

    multimedia: list = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
    
# --- GASTRONOMIA TRADICIONAL ---
class GastronomiaProductor(BaseModel):
    productor_id: UUID
    es_preparador: bool = True


class GastronomiaTradicionalBase(BaseModel):

    comunidad_id: UUID

    # Identificación
    nombre_platillo: str = Field(..., min_length=1, max_length=200)
    nombre_lengua_orig: Optional[str] = Field(default=None, max_length=200)
    lengua_id: Optional[int] = None

    # Categoría
    uso_maiz_id: Optional[int] = None
    ocasion_id: Optional[int] = None

    # Ingredientes y preparación
    ingredientes_principales: Optional[str] = None
    descripcion_preparacion: Optional[str] = None
    descripcion_lengua_orig: Optional[str] = None
    variedad_maiz_preferida: Optional[str] = Field(default=None, max_length=200)
    color_grano_preferido: Optional[str] = Field(default=None, max_length=100)

    # Valor cultural
    significado_cultural: Optional[str] = None
    vinculo_ritual: bool = False
    ritual_asociado: Optional[str] = Field(default=None, max_length=200)

    # Vigencia
    frecuencia_preparacion: Optional[Literal[
        "diaria",
        "semanal",
        "mensual",
        "estacional",
        "festiva",
        "en_desuso"
    ]] = None

    esta_vigente: bool = True
    razon_perdida: Optional[str] = None

    # Productores relacionados
    productores: list[GastronomiaProductor] = Field(default_factory=list)


class GastronomiaTradicionalCrear(GastronomiaTradicionalBase):

    registrado_por: Optional[str] = None


class GastronomiaTradicionalActualizar(BaseModel):

    comunidad_id: Optional[UUID] = None

    # Identificación
    nombre_platillo: Optional[str] = Field(default=None, max_length=200)
    nombre_lengua_orig: Optional[str] = Field(default=None, max_length=200)
    lengua_id: Optional[int] = None

    # Categoría
    uso_maiz_id: Optional[int] = None
    ocasion_id: Optional[int] = None

    # Ingredientes y preparación
    ingredientes_principales: Optional[str] = None
    descripcion_preparacion: Optional[str] = None
    descripcion_lengua_orig: Optional[str] = None
    variedad_maiz_preferida: Optional[str] = Field(default=None, max_length=200)
    color_grano_preferido: Optional[str] = Field(default=None, max_length=100)

    # Valor cultural
    significado_cultural: Optional[str] = None
    vinculo_ritual: Optional[bool] = None
    ritual_asociado: Optional[str] = None

    # Vigencia
    frecuencia_preparacion: Optional[Literal[
        "diaria",
        "semanal",
        "mensual",
        "estacional",
        "festiva",
        "en_desuso"
    ]] = None

    esta_vigente: Optional[bool] = None
    razon_perdida: Optional[str] = None

    # Productores
    productores: Optional[list[GastronomiaProductor]] = None

    registrado_por: Optional[str] = None


class GastronomiaTradicionalRespuesta(GastronomiaTradicionalBase):

    id: str

    registrado_por: Optional[str] = None

    tiene_foto: bool = False
    tiene_video: bool = False

    fecha_registro: date
    created_at: datetime
    updated_at: datetime

    multimedia: list = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
    
# --- TRANSMISION CONOCIMIENTO ---
from typing import Optional, Literal
from datetime import date, datetime
from uuid import UUID
from pydantic import BaseModel, Field


class TransmisionConocimientoBase(BaseModel):

    productor_id: Optional[UUID] = None

    recibio_conocimiento_familiar: bool = False

    generacion_transmisora: Optional[
        Literal[
            "bisabuelos",
            "abuelos",
            "padres",
            "tios",
            "comunidad",
            "otro"
        ]
    ] = None

    edad_inicio_aprendizaje: Optional[int] = Field(
        default=None,
        ge=0,
        le=100
    )

    transmite_a_hijos: bool = False
    transmite_a_nietos: bool = False
    transmite_a_comunidad: bool = False
    transmite_a_jovenes: bool = False

    mecanismo_transmision_id: Optional[int] = None
    descripcion_transmision: Optional[str] = None

    hay_barreras: bool = False
    barrera_migracion_jovenes: bool = False
    barrera_desinteres: bool = False
    barrera_escolarizacion: bool = False
    barrera_cambio_cultivos: bool = False
    barrera_perdida_lengua: bool = False
    barreras_otras: Optional[str] = None

    percibe_riesgo_perdida: bool = False

    nivel_riesgo_percibido: Optional[
        Literal[
            "bajo",
            "medio",
            "alto",
            "critico"
        ]
    ] = None

    descripcion_riesgo: Optional[str] = None

    tiene_iniciativas_preservacion: bool = False
    descripcion_iniciativas: Optional[str] = None

    propuestas_preservacion: Optional[str] = None


class TransmisionConocimientoCrear(TransmisionConocimientoBase):
    pass


class TransmisionConocimientoActualizar(BaseModel):

    productor_id: Optional[UUID] = None

    recibio_conocimiento_familiar: Optional[bool] = None
    generacion_transmisora: Optional[
        Literal[
            "bisabuelos",
            "abuelos",
            "padres",
            "tios",
            "comunidad",
            "otro"
        ]
    ] = None

    edad_inicio_aprendizaje: Optional[int] = Field(
        default=None,
        ge=0,
        le=100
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
        Literal[
            "bajo",
            "medio",
            "alto",
            "critico"
        ]
    ] = None

    descripcion_riesgo: Optional[str] = None

    tiene_iniciativas_preservacion: Optional[bool] = None
    descripcion_iniciativas: Optional[str] = None

    propuestas_preservacion: Optional[str] = None


class TransmisionConocimientoRespuesta(TransmisionConocimientoBase):

    id: str

    fecha_registro: Optional[date] = None
    registrado_por: Optional[str] = None

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
 
 
# --- IDENTIDAD CULTURAL ---
# ============================================================
# IDENTIDAD CULTURAL
# ============================================================

class IdentidadCulturalBase(BaseModel):

    # Autoadscripción étnica
    productor_id: Optional[UUID] = None

    se_identifica_etnia: bool = False
    etnia_nombre: Optional[str] = None

    habla_lengua_originaria: bool = False
    lengua_id: Optional[int] = None

    nivel_dominio_lengua: Optional[
        Literal[
            "nativo",
            "fluido",
            "basico",
            "comprende_solo"
        ]
    ] = None

    # Vínculo con el maíz
    maiz_es_parte_identidad: bool = False
    descripcion_vinculo_identidad: Optional[str] = None
    descripcion_vinculo_lengua_orig: Optional[str] = None

    # Orgullo y valoración
    se_siente_orgulloso_maiz_nativo: bool = False
    razon_orgullo: Optional[str] = None

    valora_diversidad_variedades: bool = False
    descripcion_valoracion: Optional[str] = None

    # Sentido de responsabilidad
    se_siente_guardian_semillas: bool = False
    descripcion_responsabilidad: Optional[str] = None

    # Cambios en la identidad cultural
    percibe_perdida_cultura_maiz: bool = False
    descripcion_perdida_cultural: Optional[str] = None
    factores_perdida: Optional[str] = None

    # Apoyos deseados
    apoyos_para_identidad: Optional[str] = None


class IdentidadCulturalCrear(IdentidadCulturalBase):
    pass


class IdentidadCulturalActualizar(BaseModel):

    productor_id: Optional[UUID] = None

    se_identifica_etnia: Optional[bool] = None
    etnia_nombre: Optional[str] = None

    habla_lengua_originaria: Optional[bool] = None
    lengua_id: Optional[int] = None

    nivel_dominio_lengua: Optional[
        Literal[
            "nativo",
            "fluido",
            "basico",
            "comprende_solo"
        ]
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


class IdentidadCulturalRespuesta(IdentidadCulturalBase):

    id: str

    fecha_registro: Optional[date] = None
    registrado_por: Optional[str] = None

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
# --- NOMBRE LENGUA ORIGINARIA ---
class NombreLenguaOriginariaBase(BaseModel):

    # Relaciones
    germoplasma_id: Optional[UUID] = None
    lengua_id: Optional[int] = None
    comunidad_id: Optional[UUID] = None

    # Nombre
    nombre: str
    transcripcion_fonetica: Optional[str] = None
    escritura_oficial: Optional[str] = None

    # Significado
    significado_literal: Optional[str] = None
    significado_cultural: Optional[str] = None
    contexto_uso: Optional[str] = None

    # Variantes
    tiene_variantes: bool = False
    variantes: Optional[str] = None

    # Fuente
    informante_id: Optional[UUID] = None
    es_nombre_vigente: bool = True
    notas_linguisticas: Optional[str] = None


class NombreLenguaOriginariaCrear(NombreLenguaOriginariaBase):
    pass


class NombreLenguaOriginariaActualizar(BaseModel):

    germoplasma_id: Optional[UUID] = None
    lengua_id: Optional[int] = None
    comunidad_id: Optional[UUID] = None

    nombre: Optional[str] = None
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


class NombreLenguaOriginariaRespuesta(NombreLenguaOriginariaBase):

    id: str

    fecha_registro: Optional[date] = None
    registrado_por: Optional[str] = None

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

# --- MEDIO CULTURAL ---
class MedioCulturalBase(BaseModel):

    # Referencia al registro cultural
    entidad_tipo: Literal[
        "saber_tradicional",
        "ritual_agricola",
        "narrativa_oral",
        "gastronomia_tradicional",
        "nombre_lengua_originaria",
        "identidad_cultural",
        "transmision_conocimiento",
        "sesion_entrevista"
    ]

    entidad_id: str

    # Identificación del archivo
    tipo_medio: Literal[
        "foto",
        "audio",
        "video"
    ]

    nombre_archivo: str

    # Contexto de captura
    campo_origen: Optional[str] = None
    descripcion: Optional[str] = None

    # Consentimiento
    consentimiento_verificado: bool = False
    productor_id: Optional[UUID] = None

    # Metadatos técnicos
    duracion_seg: Optional[int] = None
    resolucion: Optional[str] = None
    peso_kb: Optional[int] = None
    formato: Optional[str] = None

    # Trazabilidad
    uuid_envio: Optional[str] = None
    fecha_captura: Optional[date] = None


class MedioCulturalRespuesta(MedioCulturalBase):

    id: str
    object_key: str

    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    url_temporal: Optional[str] = None

class MedioCulturalActualizar(BaseModel):

    campo_origen: Optional[str] = None
    descripcion: Optional[str] = None

    consentimiento_verificado: Optional[bool] = None
    productor_id: Optional[UUID] = None

    duracion_seg: Optional[int] = None
    resolucion: Optional[str] = None

    uuid_envio: Optional[str] = None
    fecha_captura: Optional[date] = None

# --- USOS DEL MAIZ COSECHADO ---
class UsoMaizBase(BaseModel):
    cultivo_id: UUID

    # Distribución porcentual
    pct_autoconsumo: Optional[int] = Field(None, ge=0, le=100)
    pct_venta: Optional[int] = Field(None, ge=0, le=100)
    pct_semilla: Optional[int] = Field(None, ge=0, le=100)
    pct_forraje: Optional[int] = Field(None, ge=0, le=100)
    pct_otro: Optional[int] = Field(None, ge=0, le=100)
    uso_otro_descripcion: Optional[str] = Field(None, max_length=200)

    # Motivación para sembrar
    motivo_autoconsumo: bool = False
    motivo_venta: bool = False
    motivo_tradicion: bool = False
    motivo_forraje: bool = False
    motivo_semilla: bool = False
    motivo_otro: Optional[str] = Field(None, max_length=150)

    # Alimentos elaborados
    elabora_tortilla: bool = False
    elabora_tamales: bool = False
    elabora_atole: bool = False
    elabora_pozole: bool = False
    elabora_otros: Optional[str] = Field(None, max_length=200)

    # Sistema de cultivo
    sistema_cultivo_id: Optional[int] = None

    # Comercialización
    canal_tienda_local: bool = False
    canal_mercado_tianguis: bool = False
    canal_tortilleria: bool = False
    canal_central_abastos: bool = False
    canal_venta_directa: bool = False
    canal_intermediario: bool = False
    canal_otro: Optional[str] = Field(None, max_length=100)

    precio_kg: Optional[float] = Field(None, ge=0)
    epoca_venta: Optional[str] = Field(None, max_length=100)
    produccion_total_kg: Optional[float] = Field(None, ge=0)

    fecha_registro: Optional[date] = None


class UsoMaizCrear(UsoMaizBase):
    pass


class UsoMaizActualizar(BaseModel):
    cultivo_id: Optional[UUID] = None

    pct_autoconsumo: Optional[int] = Field(None, ge=0, le=100)
    pct_venta: Optional[int] = Field(None, ge=0, le=100)
    pct_semilla: Optional[int] = Field(None, ge=0, le=100)
    pct_forraje: Optional[int] = Field(None, ge=0, le=100)
    pct_otro: Optional[int] = Field(None, ge=0, le=100)
    uso_otro_descripcion: Optional[str] = Field(None, max_length=200)

    motivo_autoconsumo: Optional[bool] = None
    motivo_venta: Optional[bool] = None
    motivo_tradicion: Optional[bool] = None
    motivo_forraje: Optional[bool] = None
    motivo_semilla: Optional[bool] = None
    motivo_otro: Optional[str] = Field(None, max_length=150)

    elabora_tortilla: Optional[bool] = None
    elabora_tamales: Optional[bool] = None
    elabora_atole: Optional[bool] = None
    elabora_pozole: Optional[bool] = None
    elabora_otros: Optional[str] = Field(None, max_length=200)

    sistema_cultivo_id: Optional[int] = None

    canal_tienda_local: Optional[bool] = None
    canal_mercado_tianguis: Optional[bool] = None
    canal_tortilleria: Optional[bool] = None
    canal_central_abastos: Optional[bool] = None
    canal_venta_directa: Optional[bool] = None
    canal_intermediario: Optional[bool] = None
    canal_otro: Optional[str] = Field(None, max_length=100)

    precio_kg: Optional[float] = Field(None, ge=0)
    epoca_venta: Optional[str] = Field(None, max_length=100)
    produccion_total_kg: Optional[float] = Field(None, ge=0)

    fecha_registro: Optional[date] = None


class UsoMaizRespuesta(UsoMaizBase):
    id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None            