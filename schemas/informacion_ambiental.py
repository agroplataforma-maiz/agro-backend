"""
Esquemas Pydantic: Información Ambiental

Descripción:
Define los esquemas de validación, creación y actualización para el registro
de información ambiental de las parcelas. Permite documentar mediciones
relacionadas con las condiciones climáticas, características del suelo,
topografía y cobertura, identificando la fuente de información y el método
utilizado para obtener cada medición.

==================== ENUMERACIONES ====================

1. VARIABLE AMBIENTAL
   - VariableAmbiental
     * TEMPERATURA
     * PRECIPITACION
     * HUMEDAD
     * HUMEDAD_SUELO
     * TIPO_SUELO
     * PH
     * ALTITUD
     * PENDIENTE
     * EXPOSICION
     * COBERTURA
     * CONDICIONES_CLIMATICAS

2. FUENTE DE DATOS AMBIENTALES
   - FuenteDatosAmbientales
     * MANUAL
     * SENSOR
     * FUENTE_EXTERNA

==================== MODELOS ====================

1. MEDICIÓN AMBIENTAL
   - MedicionAmbientalCreate

2. INFORMACIÓN AMBIENTAL - CREACIÓN
   - InformacionAmbientalCreate

3. INFORMACIÓN AMBIENTAL - ACTUALIZACIÓN
   - InformacionAmbientalUpdate

==================== FUNCIONALIDAD ====================

- Variables ambientales: permite clasificar las mediciones de temperatura,
  precipitación, humedad, suelo, pH, altitud, pendiente, exposición y cobertura.
- Mediciones: registra el valor, unidad, método de medición y responsable.
- Registro ambiental: permite asociar varias mediciones a una parcela y
  establecer la fecha de recopilación.
- Fuentes de información: identifica si los datos provienen de registros
  manuales, sensores o fuentes externas.
- Identificación de fuentes: permite registrar un identificador para
  reconocer el sensor o fuente de información utilizada.
- Validación de mediciones: exige un valor, método de medición y responsable,
  además de validar que la unidad no esté vacía cuando se proporciona.
- Validación de registros: exige al menos una medición y evita repetir
  variables ambientales dentro del mismo registro.
- Validación de sensores: exige un identificador de fuente cuando los datos
  provienen de un sensor.
- Actualización parcial: permite modificar la fecha, mediciones y fuente
  de información sin exigir el envío de todos los campos.
- Control de actualización: exige al menos un campo y valida que las
  mediciones proporcionadas no estén vacías ni contengan variables repetidas.
"""
from datetime import date
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


# ============== VARIABLES AMBIENTALES =================

class VariableAmbiental(str, Enum):
    TEMPERATURA = "temperatura"
    PRECIPITACION = "precipitacion"
    HUMEDAD = "humedad"
    HUMEDAD_SUELO = "humedad_suelo"
    TIPO_SUELO = "tipo_suelo"
    PH = "ph"
    ALTITUD = "altitud"
    PENDIENTE = "pendiente"
    EXPOSICION = "exposicion"
    COBERTURA = "cobertura"
    CONDICIONES_CLIMATICAS = "condiciones_climaticas"


# FUENTES DE INFORMACION

class FuenteDatosAmbientales(str, Enum):
    MANUAL = "manual"
    SENSOR = "sensor"
    FUENTE_EXTERNA = "fuente_externa"


# MEDICIONES AMBIENTALES

class MedicionAmbientalCreate(BaseModel):
    variable: VariableAmbiental
    valor: Any
    unidad: str | None = None
    metodo_medicion: str
    responsable: str

    @model_validator(mode="after")
    def validar_medicion(self):
        if self.valor is None:
            raise ValueError("El valor de la medición no puede ser null.")

        if not self.metodo_medicion.strip():
            raise ValueError("El método de medición es obligatorio.")

        if not self.responsable.strip():
            raise ValueError("El responsable es obligatorio.")

        if self.unidad is not None and not self.unidad.strip():
            raise ValueError("La unidad no puede estar vacía.")

        return self


# REGISTRO DE INFORMACION AMBIENTAL

class InformacionAmbientalCreate(BaseModel):
    parcela_id: UUID
    fecha: date
    mediciones: list[MedicionAmbientalCreate] = Field(min_length=1)

    fuente_datos: FuenteDatosAmbientales = FuenteDatosAmbientales.MANUAL
    identificador_fuente: str | None = None

    @model_validator(mode="after")
    def validar_registro(self):
        if self.identificador_fuente is not None:
            if not self.identificador_fuente.strip():
                raise ValueError(
                    "El identificador de la fuente no puede estar vacío."
                )

        variables = [medicion.variable for medicion in self.mediciones]

        if len(variables) != len(set(variables)):
            raise ValueError(
                "No se puede repetir una variable en el mismo registro."
            )

        if (
            self.fuente_datos == FuenteDatosAmbientales.SENSOR
            and not self.identificador_fuente
        ):
            raise ValueError(
                "Debes proporcionar identificador_fuente cuando "
                "la información provenga de un sensor."
            )

        return self


# ACTUALIZACION DE INFORMACION AMBIENTAL

class InformacionAmbientalUpdate(BaseModel):
    fecha: date | None = None
    mediciones: list[MedicionAmbientalCreate] | None = None

    fuente_datos: FuenteDatosAmbientales | None = None
    identificador_fuente: str | None = None

    @model_validator(mode="after")
    def validar_actualizacion(self):
        if not self.model_fields_set:
            raise ValueError(
                "Debes proporcionar al menos un campo para actualizar."
            )

        if "fecha" in self.model_fields_set and self.fecha is None:
            raise ValueError("La fecha no puede ser null.")

        if "mediciones" in self.model_fields_set:
            if not self.mediciones:
                raise ValueError(
                    "Debes proporcionar al menos una medición."
                )

            variables = [
                medicion.variable for medicion in self.mediciones
            ]

            if len(variables) != len(set(variables)):
                raise ValueError(
                    "No se puede repetir una variable en el mismo registro."
                )

        if (
            "identificador_fuente" in self.model_fields_set
            and self.identificador_fuente is not None
            and not self.identificador_fuente.strip()
        ):
            raise ValueError(
                "El identificador de la fuente no puede estar vacío."
            )

        return self
