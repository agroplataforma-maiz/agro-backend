"""
Esquemas Pydantic: Historial Temporal

Descripción:
Define los esquemas de validación, creación, actualización y respuesta
para el registro de eventos relacionados con el historial temporal de las
parcelas. Permite documentar actividades agrícolas, eventos climáticos,
observaciones, monitoreos, vuelos de dron, muestreos y cosechas, identificando
el módulo de origen y almacenando evidencias e información adicional.

==================== ENUMERACIONES ====================

1. TIPO DE EVENTO
   - TipoEvento
     * SIEMBRA
     * FERTILIZACION
     * LLUVIA
     * SEQUIA
     * PLAGA
     * ENFERMEDAD
     * VISITA
     * MONITOREO
     * VUELO_DRON
     * MUESTREO
     * COSECHA

2. MÓDULO DE ORIGEN
   - ModuloOrigen
     * AGRONOMICO
     * AMBIENTAL
     * GEOESPACIAL
     * FENOTIPO
     * MANUAL

==================== MODELOS ====================

1. HISTORIAL TEMPORAL - CREACIÓN
   - HistorialTemporalCreate

2. HISTORIAL TEMPORAL - ACTUALIZACIÓN
   - HistorialTemporalUpdate

3. HISTORIAL TEMPORAL - RESPUESTA
   - HistorialTemporalRespuesta

==================== FUNCIONALIDAD ====================

- Registro de eventos: permite asociar eventos a una parcela mediante su UUID.
- Clasificación: identifica el tipo de evento y el módulo que lo origina.
- Información temporal: registra la fecha en que ocurrió el evento.
- Ubicación y descripción: permite documentar el lugar y los detalles
  de cada evento.
- Evidencias: permite adjuntar una lista de evidencias en formato de
  diccionarios.
- Datos adicionales: permite almacenar información flexible mediante
  estructuras de tipo diccionario.
- Validación de creación: exige una descripción no vacía y valida que
  la ubicación, cuando se proporciona, no esté vacía.
- Actualización parcial: permite modificar campos específicos sin exigir
  el envío de toda la información.
- Validación de actualización: exige al menos un campo y evita valores
  null en los campos que no admiten valores nulos.
- Respuestas: contempla identificadores del evento, parcela, usuario
  responsable, fechas, evidencias y datos adicionales.
"""
from datetime import date
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class TipoEvento(str, Enum):
    SIEMBRA = "SIEMBRA"
    FERTILIZACION = "FERTILIZACION"
    LLUVIA = "LLUVIA"
    SEQUIA = "SEQUIA"
    PLAGA = "PLAGA"
    ENFERMEDAD = "ENFERMEDAD"
    VISITA = "VISITA"
    MONITOREO = "MONITOREO"
    VUELO_DRON = "VUELO_DRON"
    MUESTREO = "MUESTREO"
    COSECHA = "COSECHA"
    # MEDICION = "medicion"
    # ETAPA_FENOLOGICA = "etapa_fenologica"
    # LEVANTAMIENTO_GEOESPACIAL = "levantamiento_geoespacial"
    # COSECHA = "cosecha"
    # OTRO = "otro"


class ModuloOrigen(str, Enum):
    AGRONOMICO = "agronomico"
    AMBIENTAL = "ambiental"
    GEOESPACIAL = "geoespacial"
    FENOTIPO = "fenotipo"
    MANUAL = "manual"

class HistorialTemporalCreate(BaseModel):
    parcela_id: UUID
    fecha_evento: date
    tipo_evento: TipoEvento
    modulo_origen: ModuloOrigen = ModuloOrigen.MANUAL
    ubicacion: str | None = Field(default=None, max_length=250)
    descripcion: str = Field(min_length=1, max_length=500)
    evidencias: list[dict[str, Any]] = Field(default_factory=list)
    datos: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def validar_datos(self):
        if not self.descripcion.strip():
            raise ValueError("La descripción no puede estar vacía.")

        if self.ubicacion is not None and not self.ubicacion.strip():
            raise ValueError("La ubicación no puede estar vacía.")

        return self


class HistorialTemporalUpdate(BaseModel):
    fecha_evento: date | None = None
    tipo_evento: TipoEvento | None = None
    modulo_origen: ModuloOrigen | None = None
    ubicacion: str | None = Field(default=None, max_length=250)
    descripcion: str | None = Field(
        default=None,
        min_length=1,
        max_length=500,
    )
    evidencias: list[dict[str, Any]] | None = None
    datos: dict[str, Any] | None = None

    @model_validator(mode="after")
    def validar_actualizacion(self):
        if not self.model_fields_set:
            raise ValueError(
                "Debes proporcionar al menos un campo para actualizar."
            )

        for campo in (
            "fecha_evento",
            "tipo_evento",
            "modulo_origen",
            "ubicacion",
            "descripcion",
            "evidencias",
            "datos",
        ):
            if campo in self.model_fields_set:
                valor = getattr(self, campo)

                if valor is None and campo != "ubicacion":
                    raise ValueError(
                        f"El campo '{campo}' no puede ser null."
                    )

        if self.descripcion is not None and not self.descripcion.strip():
            raise ValueError("La descripción no puede estar vacía.")

        if self.ubicacion is not None and not self.ubicacion.strip():
            raise ValueError("La ubicación no puede estar vacía.")

        return self

class HistorialTemporalRespuesta(BaseModel):
    id: str
    event_id: str | None = None
    parcela_id: str
    fecha_evento: date
    tipo_evento: TipoEvento
    modulo_origen: ModuloOrigen
    ubicacion: str | None = None
    descripcion: str
    evidencias: list[dict[str, Any]] = Field(default_factory=list)
    datos: dict[str, Any] = Field(default_factory=dict)
    registrado_por: str | None = None
    creado_en: Any = None
    actualizado_en: Any = None
    
# class HistorialTemporalCreate(BaseModel):
#     parcela_id: UUID
#     fecha_evento: date
#     tipo_evento: TipoEvento
#     modulo_origen: ModuloOrigen
#     descripcion: str = Field(min_length=1, max_length=500)
#     datos: dict[str, Any] = Field(default_factory=dict)

#     @model_validator(mode="after")
#     def validar_datos(self):
#         if not self.descripcion.strip():
#             raise ValueError("La descripción no puede estar vacía.")

#         return self


# class HistorialTemporalUpdate(BaseModel):
#     fecha_evento: date | None = None
#     tipo_evento: TipoEvento | None = None
#     modulo_origen: ModuloOrigen | None = None
#     descripcion: str | None = Field(
#         default=None,
#         min_length=1,
#         max_length=500,
#     )
#     datos: dict[str, Any] | None = None

#     @model_validator(mode="after")
#     def validar_actualizacion(self):
#         if not self.model_fields_set:
#             raise ValueError(
#                 "Debes proporcionar al menos un campo para actualizar."
#             )

#         for campo in (
#             "fecha_evento",
#             "tipo_evento",
#             "modulo_origen",
#             "descripcion",
#             "datos",
#         ):
#             if campo in self.model_fields_set:
#                 valor = getattr(self, campo)

#                 if valor is None:
#                     raise ValueError(
#                         f"El campo '{campo}' no puede ser null."
#                     )

#         if (
#             self.descripcion is not None
#             and not self.descripcion.strip()
#         ):
#             raise ValueError("La descripción no puede estar vacía.")

#         return self