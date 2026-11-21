"""
Esquemas Pydantic: Multimedia de Parcelas

Descripción:
Define el esquema para registrar archivos multimedia asociados a parcelas
y ubicaciones geográficas. Permite almacenar fotografías y videos que
documentan las condiciones generales de la parcela, su entorno, suelo,
cultivo, amenazas y otros elementos relevantes.

==================== MODELOS ====================

1. MULTIMEDIA DE PARCELA - CREACIÓN
   - MultimediaParcelaCrear
     * parcela_id
     * ubicacion_id
     * tipo_medio
     * subtipo
     * nombre_archivo
     * campo_origen
     * descripcion
     * peso_kb
     * resolucion
     * formato
     * uuid_envio
     * fuente_informacion_id
     * fecha_captura

==================== FUNCIONALIDAD ====================

- Asociación con parcelas: utiliza parcela_id de tipo UUID para identificar
  la parcela a la que pertenece el archivo multimedia.
- Asociación con ubicaciones: permite vincular opcionalmente el archivo
  con una ubicación específica mediante ubicacion_id.
- Tipos de medios: admite fotografías y videos.
- Clasificación de evidencias: permite identificar el contenido mediante
  los siguientes subtipos:
  * parcela_general
  * entorno_colindancias
  * suelo
  * cultivo
  * amenaza
  * otro
- Información del archivo: registra el nombre del archivo, peso en KB,
  resolución y formato.
- Contexto del registro: permite incluir campo de origen y descripción
  para documentar la evidencia.
- Identificación de envíos: permite asociar un UUID de envío para identificar
  el proceso de transferencia del archivo.
- Fuente de información: permite relacionar opcionalmente el archivo con
  una fuente de información mediante fuente_informacion_id.
- Fecha de captura: permite registrar la fecha y hora en que se obtuvo
  la fotografía o video.
"""
from datetime import datetime
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel


class MultimediaParcelaCrear(BaseModel):
    parcela_id: UUID
    ubicacion_id: Optional[UUID] = None

    tipo_medio: Literal[
        "foto",
        "video"
    ]

    subtipo: Optional[
        Literal[
            "parcela_general",
            "entorno_colindancias",
            "suelo",
            "cultivo",
            "amenaza",
            "otro"
        ]
    ] = None

    nombre_archivo: str

    campo_origen: Optional[str] = None
    descripcion: Optional[str] = None

    peso_kb: Optional[int] = None
    resolucion: Optional[str] = None
    formato: Optional[str] = None

    uuid_envio: Optional[str] = None

    fuente_informacion_id: Optional[int] = None

    fecha_captura: Optional[datetime] = None
