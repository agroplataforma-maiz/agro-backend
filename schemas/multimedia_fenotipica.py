"""
Esquemas Pydantic: Multimedia Fenotípica

Descripción:
Define el esquema para registrar evidencias multimedia asociadas a las
caracterizaciones fenotípicas del maíz. Permite vincular fotografías,
videos, audios, documentos y productos geoespaciales con una caracterización
específica, incorporando información de captura, ubicación, custodios,
testimonios y fotografías históricas.

==================== MODELOS ====================

1. MULTIMEDIA FENOTÍPICA - CREACIÓN
   - MultimediaFenotipicaCrear
     * caracterizacion_id
     * seccion
     * caracteristica
     * tipo_medio
     * subtipo
     * ruta_archivo
     * nombre_archivo
     * campo_origen
     * uuid_envio
     * fecha_captura
     * modelo_captura
     * resolucion
     * registro_campo
     * nombre_custodio
     * testimonio_custodio
     * fecha_entrevista
     * es_fotografia_historica
     * fecha_historica
     * latitud
     * longitud
     * descripcion_ubicacion
     * notas

==================== FUNCIONALIDAD ====================

- Asociación con caracterizaciones: utiliza caracterizacion_id para vincular
  la evidencia con un registro de caracterización fenotípica.
- Secciones del maíz: permite clasificar las evidencias en planta, mazorca,
  grano o general.
- Características fenotípicas: permite asociar evidencias con características
  específicas:
  * Planta: altura, numero_hojas, diametro_tallo, arquitectura, coloracion
    y vigor.
  * Mazorca: longitud, diametro, numero_hileras, forma, color y
    disposicion_granos.
  * Grano: color, forma, tamano, textura y caracteristicas_observadas.
- Tipos de evidencia: admite fotografía, video, audio, documento,
  fotografía de dron, ortomosaico, modelo 3D, resultado de laboratorio
  y entrevista.
- Información del archivo: permite registrar ruta, nombre, subtipo,
  campo de origen e identificador de envío.
- Información de captura: almacena fecha, modelo de captura y resolución.
- Registro de campo: permite asociar una referencia al registro de campo.
- Custodia y testimonios: permite documentar el nombre del custodio,
  su testimonio y la fecha de entrevista.
- Fotografías históricas: identifica fotografías históricas mediante
  es_fotografia_historica y exige fecha_historica cuando está activado.
- Información geográfica: permite registrar latitud, longitud y descripción
  de ubicación.
- Validación del identificador: exige que caracterizacion_id tenga
  exactamente 24 caracteres.
- Validación de características: exige una sección cuando se especifica
  una característica y comprueba que corresponda a las permitidas
  para dicha sección.
- Validación de coordenadas: exige proporcionar latitud y longitud juntas.
  Los valores deben encontrarse dentro de los rangos geográficos válidos.
- Validación de entrevistas: exige el nombre del custodio o su testimonio
  cuando el tipo de medio es entrevista.
"""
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
