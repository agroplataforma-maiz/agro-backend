"""
Esquemas Pydantic: Multimedia Cultural

Descripción:
Define el esquema para registrar archivos multimedia asociados a entidades
culturales de la plataforma. Permite almacenar información de fotografías,
audios y videos, identificar la entidad cultural relacionada y conservar
metadatos de captura, descripción, consentimiento y envío.

==================== MODELOS ====================

1. MULTIMEDIA CULTURAL - CREACIÓN
   - MultimediaCulturalCrear
     * entidad_tipo
     * entidad_id
     * tipo_medio
     * nombre_archivo
     * campo_origen
     * descripcion
     * consentimiento_verificado
     * productor_id
     * duracion_seg
     * resolucion
     * peso_kb
     * formato
     * uuid_envio
     * fecha_captura

==================== FUNCIONALIDAD ====================

- Entidades culturales: permite asociar archivos multimedia con:
  * saber_tradicional
  * ritual_agricola
  * narrativa_oral
  * gastronomia_tradicional
  * nombre_lengua_originaria
  * identidad_cultural
  * transmision_conocimiento
  * sesion_entrevista

- Tipos de medios: admite fotografías, audios y videos.
- Asociación de registros: utiliza entidad_tipo y entidad_id para identificar
  el registro cultural al que pertenece cada archivo.
- Información del archivo: almacena el nombre, formato y peso del archivo.
- Datos de captura: permite registrar la fecha de captura y la duración
  del medio en segundos.
- Características multimedia: permite indicar resolución y duración cuando
  corresponda.
- Contexto cultural: incluye campo de origen y descripción opcionales.
- Consentimiento: incorpora consentimiento_verificado, cuyo valor
  predeterminado es False.
- Asociación con productores: permite registrar productor_id de manera opcional.
- Identificación de envíos: permite incluir uuid_envio para relacionar
  el archivo con un proceso de envío.
"""
from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel


class MultimediaCulturalCrear(BaseModel):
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

    entidad_id: int

    tipo_medio: Literal[
        "foto",
        "audio",
        "video"
    ]

    nombre_archivo: str

    campo_origen: Optional[str] = None
    descripcion: Optional[str] = None

    consentimiento_verificado: bool = False

    productor_id: Optional[int] = None
    duracion_seg: Optional[int] = None

    resolucion: Optional[str] = None
    peso_kb: Optional[int] = None
    formato: Optional[str] = None

    uuid_envio: Optional[str] = None

    fecha_captura: Optional[datetime] = None
