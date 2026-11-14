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
