"""
Esquemas Pydantic: Información Agronómica

Descripción:
Define los esquemas de validación, creación y actualización para el registro
de información agronómica de las parcelas. Permite documentar variables
relacionadas con el ciclo agrícola, prácticas de cultivo, manejo, fertilización,
riego, desarrollo fenológico y rendimiento del maíz.

==================== ENUMERACIONES ====================

1. VARIABLE AGRONÓMICA
   - VariableAgronomica
     * FECHA_SIEMBRA
     * CICLO
     * SUPERFICIE_SEMBRADA
     * DENSIDAD
     * SISTEMA_CULTIVO
     * PRACTICAS_AGRICOLAS
     * FERTILIZACION
     * RIEGO
     * MANEJO_MALEZAS
     * MANEJO_PLAGAS
     * ETAPA_FENOLOGICA
     * FECHA_ESTIMADA_COSECHA
     * RENDIMIENTO_OBSERVADO

==================== MODELOS ====================

1. INFORMACIÓN AGRONÓMICA - CREACIÓN
   - InformacionAgronomicaCreate

2. INFORMACIÓN AGRONÓMICA - ACTUALIZACIÓN
   - InformacionAgronomicaUpdate

==================== FUNCIONALIDAD ====================

- Registro agronómico: permite asociar información con una parcela mediante
  su identificador UUID.
- Clasificación de variables: utiliza una enumeración para identificar
  el tipo de información agronómica registrada.
- Registro de valores: permite almacenar valores de diferentes tipos
  mediante el atributo valor.
- Unidades de medida: permite especificar la unidad correspondiente
  a cada variable.
- Trazabilidad: registra la fecha, el método de medición y el responsable
  de proporcionar la información.
- Información complementaria: permite asociar el ciclo agrícola y la etapa
  fenológica correspondiente.
- Validación de creación: exige un valor, un método de medición y un
  responsable; además, requiere etapa_fenologica_id cuando la variable
  corresponde a una etapa fenológica.
- Actualización parcial: permite modificar valores, unidades, fechas,
  métodos de medición, responsables y datos complementarios.
- Validación de actualización: exige al menos un campo y evita valores
  nulos en el atributo valor cuando se proporciona para actualizar.
"""
from datetime import date
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class VariableAgronomica(str, Enum):
    FECHA_SIEMBRA = "fecha_siembra"
    CICLO = "ciclo"
    SUPERFICIE_SEMBRADA = "superficie_sembrada"
    DENSIDAD = "densidad"
    SISTEMA_CULTIVO = "sistema_cultivo"
    PRACTICAS_AGRICOLAS = "practicas_agricolas"
    FERTILIZACION = "fertilizacion"
    RIEGO = "riego"
    MANEJO_MALEZAS = "manejo_malezas"
    MANEJO_PLAGAS = "manejo_plagas"
    ETAPA_FENOLOGICA = "etapa_fenologica"
    FECHA_ESTIMADA_COSECHA = "fecha_estimada_cosecha"
    RENDIMIENTO_OBSERVADO = "rendimiento_observado"


class InformacionAgronomicaCreate(BaseModel):
    parcela_id: UUID

    variable: VariableAgronomica
    valor: Any

    unidad: str | None = None
    fecha: date

    metodo_medicion: str
    responsable: str

    ciclo: str | None = None
    etapa_fenologica_id: int | None = None

    @model_validator(mode="after")
    def validar_datos(self):
        if self.valor is None:
            raise ValueError("El valor no puede ser null.")

        if not str(self.metodo_medicion).strip():
            raise ValueError("El método de medición es obligatorio.")

        if not str(self.responsable).strip():
            raise ValueError("El responsable es obligatorio.")

        if (
            self.variable == VariableAgronomica.ETAPA_FENOLOGICA
            and self.etapa_fenologica_id is None
        ):
            raise ValueError(
                "Debes proporcionar etapa_fenologica_id "
                "cuando la variable sea etapa_fenologica."
            )

        return self


class InformacionAgronomicaUpdate(BaseModel):
    valor: Any = None
    unidad: str | None = None
    fecha: date | None = None
    metodo_medicion: str | None = None
    responsable: str | None = None
    ciclo: str | None = None
    etapa_fenologica_id: int | None = None

    @model_validator(mode="after")
    def validar_actualizacion(self):
        if not self.model_fields_set:
            raise ValueError(
                "Debes proporcionar al menos un campo para actualizar."
            )

        if "valor" in self.model_fields_set and self.valor is None:
            raise ValueError("El valor no puede ser null.")

        if (
            "metodo_medicion" in self.model_fields_set
            and self.metodo_medicion is not None
            and not self.metodo_medicion.strip()
        ):
            raise ValueError("El método de medición no puede estar vacío.")

        if (
            "responsable" in self.model_fields_set
            and self.responsable is not None
            and not self.responsable.strip()
        ):
            raise ValueError("El responsable no puede estar vacío.")

        return self
