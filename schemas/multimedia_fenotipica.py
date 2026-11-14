from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, Field, model_validator


class MultimediaFenotipicaCrear(BaseModel):

    # Identificador de la caracterización
    caracterizacion_id: str = Field(
        ...,
        min_length=24,
        max_length=24
    )

    # Sección y característica del maíz
    seccion: Optional[
        Literal[
            "planta",
            "mazorca",
            "grano",
            "general"
        ]
    ] = None

    caracteristica: Optional[str] = None

    # Tipo de evidencia
    tipo_medio: Literal[
        "fotografia",
        "video",
        "audio",
        "documento",
        "fotografia_dron",
        "ortomosaico",
        "modelo_3d",
        "resultado_laboratorio",
        "entrevista"
    ]

    subtipo: Optional[str] = None

    # Información del archivo
    ruta_archivo: Optional[str] = None
    nombre_archivo: Optional[str] = None
    campo_origen: Optional[str] = None
    uuid_envio: Optional[str] = None

    # Información de captura
    fecha_captura: Optional[datetime] = None
    modelo_captura: Optional[str] = None
    resolucion: Optional[str] = None

    # Información del registro de campo
    registro_campo: Optional[str] = None

    # Información del custodio
    nombre_custodio: Optional[str] = None
    testimonio_custodio: Optional[str] = None
    fecha_entrevista: Optional[datetime] = None

    # Fotografías históricas
    es_fotografia_historica: bool = False
    fecha_historica: Optional[datetime] = None

    # Información geográfica
    latitud: Optional[float] = Field(
        default=None,
        ge=-90,
        le=90
    )

    longitud: Optional[float] = Field(
        default=None,
        ge=-180,
        le=180
    )

    descripcion_ubicacion: Optional[str] = None

    # Notas adicionales
    notas: Optional[str] = None

    @model_validator(mode="after")
    def validar_datos(self):

        caracteristicas = {
            "planta": [
                "altura",
                "numero_hojas",
                "diametro_tallo",
                "arquitectura",
                "coloracion",
                "vigor"
            ],
            "mazorca": [
                "longitud",
                "diametro",
                "numero_hileras",
                "forma",
                "color",
                "disposicion_granos"
            ],
            "grano": [
                "color",
                "forma",
                "tamano",
                "textura",
                "caracteristicas_observadas"
            ],
            "general": []
        }

        # Validar sección y característica
        if self.seccion is None and self.caracteristica is not None:
            raise ValueError(
                "Debe especificar una sección para indicar "
                "una característica."
            )

        if self.caracteristica is not None:
            permitidas = caracteristicas.get(self.seccion, [])

            if self.caracteristica not in permitidas:
                raise ValueError(
                    f"La característica '{self.caracteristica}' "
                    f"no corresponde a la sección '{self.seccion}'."
                )

        # Validar coordenadas
        if (
            self.latitud is None
        ) != (
            self.longitud is None
        ):
            raise ValueError(
                "Debe proporcionar latitud y longitud juntas."
            )

        # Validar fotografía histórica
        if (
            self.es_fotografia_historica
            and self.fecha_historica is None
        ):
            raise ValueError(
                "Una fotografía histórica debe incluir "
                "su fecha histórica."
            )

        # Validar entrevista
        if self.tipo_medio == "entrevista":

            if not self.nombre_custodio and not self.testimonio_custodio:
                raise ValueError(
                    "Una entrevista debe incluir el nombre del "
                    "custodio o su testimonio."
                )

        return self
