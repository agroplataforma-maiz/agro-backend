"""
Esquemas Pydantic: Caracterización de Maíz

Descripción:
Define los esquemas de validación para registrar y actualizar la
caracterización fenotípica del maíz. Organiza las características en tres
componentes: planta, mazorca y grano. Permite registrar cada característica
mediante un estado que indica si el dato es conocido, no registrado,
no aplica o está pendiente de medición.

==================== ENUMERACIONES ====================

1. ESTADO DEL DATO
   - EstadoDato
     * conocido
     * no_registrado
     * no_aplica
     * pendiente_medicion

==================== MODELOS ====================

1. DATO DE CARACTERIZACIÓN
   - DatoCaracterizacion
   - Valida la relación entre el estado, el valor y la unidad.

2. CARACTERIZACIÓN DE PLANTA
   - PlantaCaracterizacion
   - Altura
   - Número de hojas
   - Diámetro del tallo
   - Arquitectura
   - Coloración
   - Vigor

3. CARACTERIZACIÓN DE MAZORCA
   - MazorcaCaracterizacion
   - Longitud
   - Diámetro
   - Número de hileras
   - Forma
   - Color
   - Disposición de granos

4. CARACTERIZACIÓN DE GRANO
   - GranoCaracterizacion
   - Color
   - Forma
   - Tamaño
   - Textura
   - Características observadas

5. ESQUEMA DE CREACIÓN
   - CaracterizacionMaizCreate
   - parcela_id
   - germoplasma_id
   - planta
   - mazorca
   - grano
   - observaciones_generales

6. ESQUEMA DE ACTUALIZACIÓN
   - CaracterizacionMaizUpdate
   - planta
   - mazorca
   - grano
   - observaciones_generales

==================== FUNCIONALIDAD ====================

- Estados de información: permite identificar si una característica es
  conocida, no registrada, no aplicable o está pendiente de medición.
- Validación de datos: cuando el estado es conocido, exige un valor.
- Control de valores: impide registrar valores o unidades cuando el estado
  no corresponde a conocido.
- Características opcionales: permite crear una caracterización sin
  completar todas las características de planta, mazorca y grano.
- Identificación de registros: utiliza UUID para relacionar la
  caracterización con una parcela y un germoplasma.
- Actualización parcial: permite modificar los componentes de la
  caracterización sin exigir que todos estén presentes.
"""
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


# ESTADOS PERMITIDOS PARA CADA CARACTERISTICA

class EstadoDato(str, Enum):
    CONOCIDO = "conocido"
    NO_REGISTRADO = "no_registrado"
    NO_APLICA = "no_aplica"
    PENDIENTE_MEDICION = "pendiente_medicion"


# ESTRUCTURA GENERAL DE UNA CARACTERISTICA

class DatoCaracterizacion(BaseModel):
    estado: EstadoDato = EstadoDato.NO_REGISTRADO
    valor: Any = None
    unidad: str | None = None

    @model_validator(mode="after")
    def validar_estado(self):
        if self.estado == EstadoDato.CONOCIDO:
            if self.valor is None:
                raise ValueError(
                    "Un dato conocido debe tener un valor."
                )

        else:
            if self.valor is not None:
                raise ValueError(
                    "Solo los datos conocidos pueden tener valor."
                )

            if self.unidad is not None:
                raise ValueError(
                    "La unidad solo se permite cuando el dato es conocido."
                )

        return self


# PLANTA: 6 CARACTERISTICAS

class PlantaCaracterizacion(BaseModel):
    altura: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    numero_hojas: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    diametro_tallo: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    arquitectura: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    coloracion: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    vigor: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )


# MAZORCA: 6 CARACTERISTICAS

class MazorcaCaracterizacion(BaseModel):
    longitud: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    diametro: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    numero_hileras: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    forma: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    color: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    disposicion_granos: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )


# GRANO: 5 CARACTERISTICAS

class GranoCaracterizacion(BaseModel):
    color: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    forma: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    tamano: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    textura: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )

    caracteristicas_observadas: DatoCaracterizacion = Field(
        default_factory=DatoCaracterizacion
    )


# ESQUEMA PARA CREAR UNA CARACTERIZACION

class CaracterizacionMaizCreate(BaseModel):
    parcela_id: UUID
    germoplasma_id: UUID

    planta: PlantaCaracterizacion = Field(
        default_factory=PlantaCaracterizacion
    )

    mazorca: MazorcaCaracterizacion = Field(
        default_factory=MazorcaCaracterizacion
    )

    grano: GranoCaracterizacion = Field(
        default_factory=GranoCaracterizacion
    )

    observaciones_generales: str | None = None


# ESQUEMA PARA ACTUALIZAR UNA CARACTERIZACION

class CaracterizacionMaizUpdate(BaseModel):
    planta: PlantaCaracterizacion | None = None
    mazorca: MazorcaCaracterizacion | None = None
    grano: GranoCaracterizacion | None = None
    observaciones_generales: str | None = None
