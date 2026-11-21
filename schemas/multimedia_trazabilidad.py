"""
Esquemas Pydantic: Multimedia General

Descripción:
Define el esquema para registrar archivos multimedia asociados a diferentes
entidades de la plataforma. Permite almacenar fotografías, videos,
documentos, audios y otros tipos de archivos, conservando información
sobre su almacenamiento, formato, descripción, captura y fuente de origen.

==================== MODELOS ====================

1. MULTIMEDIA - CREACIÓN
   - MultimediaCrear
     * entidad_tipo
     * entidad_id
     * tipo_medio
     * subtipo
     * nombre_archivo
     * ruta_almacenamiento
     * formato_archivo_id
     * descripcion
     * peso_kb
     * resolucion
     * fecha_captura
     * uuid_envio
     * fuente_id

==================== FUNCIONALIDAD ====================

- Asociación con entidades: permite relacionar archivos multimedia con
  diferentes entidades de la plataforma mediante entidad_tipo y entidad_id.
- Tipos de medios: admite las siguientes categorías:
  * foto
  * video
  * documento
  * audio
  * otro
- Clasificación adicional: permite especificar un subtipo para identificar
  con mayor detalle el contenido del archivo.
- Información del archivo: registra el nombre y la ruta de almacenamiento.
- Formato: permite asociar opcionalmente un identificador de formato
  mediante formato_archivo_id.
- Metadatos: permite almacenar descripción, peso en KB y resolución.
- Fecha de captura: permite registrar la fecha y hora en que se obtuvo
  el archivo multimedia.
- Identificación de envíos: permite asociar un UUID de envío.
- Fuente de información: permite relacionar opcionalmente el archivo
  con una fuente mediante fuente_id.
"""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel


class MultimediaCrear(BaseModel):
    entidad_tipo: str
    entidad_id: str

    tipo_medio: Literal[
        "foto",
        "video",
        "documento",
        "audio",
        "otro"
    ]

    subtipo: Optional[str] = None
    nombre_archivo: str
    ruta_almacenamiento: str

    formato_archivo_id: Optional[int] = None

    descripcion: Optional[str] = None
    peso_kb: Optional[int] = None
    resolucion: Optional[str] = None

    fecha_captura: Optional[datetime] = None

    uuid_envio: Optional[str] = None
    fuente_id: Optional[int] = None
