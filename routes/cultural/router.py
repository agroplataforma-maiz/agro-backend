from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form, status

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import text
from database import get_db
from typing import List, Optional, Literal

import os
from pathlib import Path
from bson import ObjectId

from uuid import UUID
from uuid import uuid4
import uuid
from datetime import date, datetime, timezone
from sqlalchemy.exc import IntegrityError

from models.cultural import GastronomiaTradicional, IdentidadCultural, NarrativaOral, NombreLenguaOriginaria, RitualAgricola, SaberTradicional, TransmisionConocimiento
from models.core import Productor, Comunidad
from models.social import Lengua
from models.germoplasma import Germoplasma
from models.cultural import TipoRitualAgricola, NarrativaOral, CategoriaSaberAgricola, Ocasion, MecanismoTransmision, VinculoMaiz, NarrativaOral, GastronomiaTradicional, GastronomiaProductor

from schemas.usuarios import Rol
from schemas.cultural import SaberTradicionalCrear, SaberTradicionalActualizar, RitualAgricolaCrear, RitualAgricolaActualizar, NarrativaOralCrear, NarrativaOralActualizar, GastronomiaTradicionalCrear, GastronomiaTradicionalActualizar,  TransmisionConocimientoCrear, TransmisionConocimientoActualizar, IdentidadCulturalCrear, IdentidadCulturalActualizar, NombreLenguaOriginariaCrear, NombreLenguaOriginariaActualizar, MedioCulturalBase, MedioCulturalRespuesta, MedioCulturalActualizar, IdentidadCulturalActualizar, UsoMaizCrear, UsoMaizActualizar, UsoMaizRespuesta
from schemas.social import GastronomiaTradicionalCreate, GastronomiaTradicionalOut, GastronomiaTradicionalUpdate, NarrativaOralCreate, NarrativaOralOut, NarrativaOralUpdate, NombreLenguaOriginariaCreate, NombreLenguaOriginariaOut, NombreLenguaOriginariaUpdate, SaberTradicionalCreate, SaberTradicionalOut, SaberTradicionalUpdate
import schemas.cultural as schemes

from database_mongo import saber_tradicional_collection, rituales_agricolas_collection, narrativas_orales_collection, gastronomia_tradicional_collection, transmision_conocimiento_collection, identidad_cultural_collection, nombre_lengua_originaria_collection, medios_culturales_collection, usos_maiz_collection
from storage_s3 import subir_archivo, generar_url_temporal, eliminar_archivo


from core.security import get_usuario_actual, requiere_rol

router = APIRouter()

def validar_object_id(id: str):

    if not ObjectId.is_valid(id):
        raise HTTPException(
            status_code=400,
            detail="Identificador no válido"
        )

    return ObjectId(id)


def actualizar_indicadores(documento):

    archivos = documento.get("multimedia", [])

    documento["tiene_evidencia_foto"] = any(
        archivo["tipo_medio"] == "foto"
        for archivo in archivos
    )

    documento["tiene_evidencia_audio"] = any(
        archivo["tipo_medio"] == "audio"
        for archivo in archivos
    )

    documento["tiene_evidencia_video"] = any(
        archivo["tipo_medio"] == "video"
        for archivo in archivos
    )


def serializar_documento(documento):

    documento["id"] = str(documento.pop("_id"))

    return documento


def obtener_saber_tradicional(id: str):

    object_id = validar_object_id(id)

    documento = saber_tradicional_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Registro de saber tradicional no encontrado"
        )

    return documento

@router.post("/saber-tradicional", tags=["Saber Tradicional"])
def crear_saber_tradicional(
    datos: SaberTradicionalCrear
):

    ahora = datetime.now(timezone.utc)

    documento = datos.model_dump(mode="json")

    documento.update({
        "multimedia": [],

        "tiene_evidencia_audio": False,
        "tiene_evidencia_video": False,
        "tiene_evidencia_foto": False,

        "fecha_registro": date.today().isoformat(),

        "created_at": ahora,
        "updated_at": ahora
    })

    resultado = saber_tradicional_collection.insert_one(
        documento
    )

    documento["_id"] = resultado.inserted_id

    return serializar_documento(documento)

@router.get("/saber-tradicional", tags=["Saber Tradicional"])
def listar_saberes_tradicionales(
    productor_id: str = None,
    comunidad_id: str = None,
    categoria_saber_agricola_id: int = None
):

    filtros = {}

    if productor_id:
        filtros["productor_id"] = productor_id

    if comunidad_id:
        filtros["comunidad_id"] = comunidad_id

    if categoria_saber_agricola_id is not None:
        filtros["categoria_saber_agricola_id"] = (
            categoria_saber_agricola_id
        )

    documentos = saber_tradicional_collection.find(
        filtros
    ).sort("created_at", -1)

    return [
        serializar_documento(documento)
        for documento in documentos
    ]

@router.get("/saber-tradicional/{id}", tags=["Saber Tradicional"])
def consultar_saber_tradicional(id: str):

    documento = obtener_saber_tradicional(id)

    return serializar_documento(documento)

@router.patch("/saber-tradicional/{id}", tags=["Saber Tradicional"])
def actualizar_saber_tradicional(
    id: str,
    datos: SaberTradicionalActualizar
):

    object_id = validar_object_id(id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json"
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron datos para actualizar"
        )

    cambios["updated_at"] = datetime.now(timezone.utc)

    resultado = saber_tradicional_collection.update_one(
        {"_id": object_id},
        {"$set": cambios}
    )

    if resultado.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Registro no encontrado"
        )

    return consultar_saber_tradicional(id)

@router.delete("/saber-tradicional/{id}", tags=["Saber Tradicional"])
def eliminar_saber_tradicional(id: str):

    documento = obtener_saber_tradicional(id)

    # Eliminar primero los archivos del bucket
    for archivo in documento.get("multimedia", []):

        object_key = archivo.get("object_key")

        if object_key:
            eliminar_archivo(object_key)

    resultado = saber_tradicional_collection.delete_one(
        {"_id": documento["_id"]}
    )

    if resultado.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="No fue posible eliminar el registro"
        )

    return {
        "mensaje": "Saber tradicional eliminado correctamente"
    }

@router.post("/saber-tradicional/{id}/multimedia", tags=["Saber Tradicional"])
def subir_multimedia_saber(
    id: str,
    archivo: UploadFile = File(...),
    tipo_medio: str = Form(...),
    descripcion: str = Form(None),
    fecha_captura: datetime = Form(None)
):

    documento = obtener_saber_tradicional(id)

    tipos_permitidos = {
        "foto": ["image/"],
        "audio": ["audio/"],
        "video": ["video/"]
    }

    if tipo_medio not in tipos_permitidos:
        raise HTTPException(
            status_code=400,
            detail="Tipo de medio no permitido"
        )

    content_type = archivo.content_type or ""

    if not any(
        content_type.startswith(tipo)
        for tipo in tipos_permitidos[tipo_medio]
    ):
        raise HTTPException(
            status_code=400,
            detail="El formato del archivo no corresponde al tipo de medio"
        )

    extension = Path(archivo.filename or "").suffix.lower()

    if not extension:
        extension = ".bin"

    archivo_id = str(uuid.uuid4())

    object_key = (
        f"cultural/saber-tradicional/{id}/"
        f"{archivo_id}{extension}"
    )

    try:

        subir_archivo(
            archivo.file,
            object_key,
            content_type
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Error al subir el archivo: {str(error)}"
        )

    multimedia = {
        "archivo_id": archivo_id,
        "tipo_medio": tipo_medio,
        "nombre_archivo": archivo.filename,
        "content_type": content_type,
        "object_key": object_key,
        "descripcion": descripcion,
        "fecha_captura": (
            fecha_captura.isoformat()
            if fecha_captura else None
        ),
        "fecha_subida": datetime.now(timezone.utc)
    }

    try:

        saber_tradicional_collection.update_one(
            {"_id": documento["_id"]},
            {
                "$push": {
                    "multimedia": multimedia
                },
                "$set": {
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )

    except Exception as error:

        eliminar_archivo(object_key)

        raise HTTPException(
            status_code=500,
            detail=f"Error al registrar el archivo: {str(error)}"
        )

    documento = obtener_saber_tradicional(id)

    actualizar_indicadores(documento)

    saber_tradicional_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$set": {
                "tiene_evidencia_audio": documento["tiene_evidencia_audio"],
                "tiene_evidencia_video": documento["tiene_evidencia_video"],
                "tiene_evidencia_foto": documento["tiene_evidencia_foto"]
            }
        }
    )

    multimedia["url"] = generar_url_temporal(object_key)

    return {
        "mensaje": "Archivo multimedia registrado correctamente",
        "archivo": multimedia
    }

@router.get("/saber-tradicional/{id}/multimedia", tags=["Saber Tradicional"])
def consultar_multimedia_saber(id: str):

    documento = obtener_saber_tradicional(id)

    archivos = []

    for archivo in documento.get("multimedia", []):

        object_key = archivo.get("object_key")

        archivo["url"] = (
            generar_url_temporal(object_key)
            if object_key else None
        )

        archivos.append(archivo)

    return archivos

@router.delete("/saber-tradicional/{id}/multimedia/{archivo_id}", tags=["Saber Tradicional"])
def eliminar_multimedia_saber(
    id: str,
    archivo_id: str
):

    documento = obtener_saber_tradicional(id)

    archivo = next(
        (
            item for item in documento.get("multimedia", [])
            if item["archivo_id"] == archivo_id
        ),
        None
    )

    if not archivo:
        raise HTTPException(
            status_code=404,
            detail="Archivo multimedia no encontrado"
        )

    object_key = archivo.get("object_key")

    if object_key:
        eliminar_archivo(object_key)

    saber_tradicional_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$pull": {
                "multimedia": {
                    "archivo_id": archivo_id
                }
            },
            "$set": {
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    documento = obtener_saber_tradicional(id)

    actualizar_indicadores(documento)

    saber_tradicional_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$set": {
                "tiene_evidencia_audio": documento["tiene_evidencia_audio"],
                "tiene_evidencia_video": documento["tiene_evidencia_video"],
                "tiene_evidencia_foto": documento["tiene_evidencia_foto"]
            }
        }
    )

    return {
        "mensaje": "Archivo multimedia eliminado correctamente"
    }

def obtener_ritual_agricola(id: str):

    object_id = validar_object_id(id)

    documento = rituales_agricolas_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Ritual agrícola no encontrado"
        )

    return documento

@router.post(
    "/ritual-agricola",
    tags=["Ritual y Ceremonia Agrícola"]
)
def crear_ritual_agricola(
    datos: RitualAgricolaCrear
):

    ahora = datetime.now(timezone.utc)

    documento = datos.model_dump(mode="json")

    documento.update({
        "multimedia": [],

        "tiene_evidencia_audio": False,
        "tiene_evidencia_video": False,
        "tiene_evidencia_foto": False,

        "fecha_registro": date.today().isoformat(),

        "created_at": ahora,
        "updated_at": ahora
    })

    resultado = rituales_agricolas_collection.insert_one(
        documento
    )

    documento["_id"] = resultado.inserted_id

    return serializar_documento(documento)

@router.get(
    "/ritual-agricola",
    tags=["Ritual y Ceremonia Agrícola"]
)
def listar_rituales_agricolas(
    comunidad_id: str = None,
    tipo_ritual_agricola_id: int = None,
    mes_aproximado: int = None,
    esta_vigente: bool = None
):

    filtros = {}

    if comunidad_id:
        filtros["comunidad_id"] = comunidad_id

    if tipo_ritual_agricola_id is not None:
        filtros["tipo_ritual_agricola_id"] = tipo_ritual_agricola_id

    if mes_aproximado is not None:
        if mes_aproximado < 1 or mes_aproximado > 12:
            raise HTTPException(
                status_code=400,
                detail="El mes debe estar entre 1 y 12"
            )

        filtros["mes_aproximado"] = mes_aproximado

    if esta_vigente is not None:
        filtros["esta_vigente"] = esta_vigente

    documentos = rituales_agricolas_collection.find(
        filtros
    ).sort("created_at", -1)

    return [
        serializar_documento(documento)
        for documento in documentos
    ]

@router.get(
    "/ritual-agricola/{id}",
    tags=["Ritual y Ceremonia Agrícola"]
)
def consultar_ritual_agricola(id: str):

    documento = obtener_ritual_agricola(id)

    return serializar_documento(documento)
@router.patch(
    "/ritual-agricola/{id}",
    tags=["Ritual y Ceremonia Agrícola"]
)
def actualizar_ritual_agricola(
    id: str,
    datos: RitualAgricolaActualizar
):

    object_id = validar_object_id(id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json"
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron datos para actualizar"
        )

    cambios["updated_at"] = datetime.now(timezone.utc)

    resultado = rituales_agricolas_collection.update_one(
        {"_id": object_id},
        {"$set": cambios}
    )

    if resultado.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Ritual agrícola no encontrado"
        )

    return consultar_ritual_agricola(id)

@router.delete(
    "/ritual-agricola/{id}",
    tags=["Ritual y Ceremonia Agrícola"]
)
def eliminar_ritual_agricola(id: str):

    documento = obtener_ritual_agricola(id)

    for archivo in documento.get("multimedia", []):

        object_key = archivo.get("object_key")

        if object_key:
            eliminar_archivo(object_key)

    resultado = rituales_agricolas_collection.delete_one(
        {"_id": documento["_id"]}
    )

    if resultado.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="No fue posible eliminar el ritual agrícola"
        )

    return {
        "mensaje": "Ritual agrícola eliminado correctamente"
    }

@router.post(
    "/ritual-agricola/{id}/multimedia",
    tags=["Ritual y Ceremonia Agrícola"]
)
def subir_multimedia_ritual(
    id: str,
    archivo: UploadFile = File(...),
    tipo_medio: str = Form(...),
    descripcion: str = Form(None),
    fecha_captura: datetime = Form(None)
):

    documento = obtener_ritual_agricola(id)

    tipos_permitidos = {
        "foto": ["image/"],
        "audio": ["audio/"],
        "video": ["video/"]
    }

    if tipo_medio not in tipos_permitidos:
        raise HTTPException(
            status_code=400,
            detail="Tipo de medio no permitido"
        )

    content_type = archivo.content_type or ""

    if not any(
        content_type.startswith(tipo)
        for tipo in tipos_permitidos[tipo_medio]
    ):
        raise HTTPException(
            status_code=400,
            detail="El formato del archivo no corresponde al tipo de medio"
        )

    extension = Path(archivo.filename or "").suffix.lower() or ".bin"

    archivo_id = str(uuid.uuid4())

    object_key = (
        f"cultural/ritual-agricola/{id}/"
        f"{archivo_id}{extension}"
    )

    try:
        subir_archivo(
            archivo.file,
            object_key,
            content_type
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Error al subir el archivo: {str(error)}"
        )

    multimedia = {
        "archivo_id": archivo_id,
        "tipo_medio": tipo_medio,
        "nombre_archivo": archivo.filename,
        "content_type": content_type,
        "object_key": object_key,
        "descripcion": descripcion,
        "fecha_captura": (
            fecha_captura.isoformat()
            if fecha_captura else None
        ),
        "fecha_subida": datetime.now(timezone.utc)
    }

    try:
        rituales_agricolas_collection.update_one(
            {"_id": documento["_id"]},
            {
                "$push": {
                    "multimedia": multimedia
                },
                "$set": {
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )

    except Exception as error:

        eliminar_archivo(object_key)

        raise HTTPException(
            status_code=500,
            detail=f"Error al registrar el archivo: {str(error)}"
        )

    documento = obtener_ritual_agricola(id)

    actualizar_indicadores(documento)

    rituales_agricolas_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$set": {
                "tiene_evidencia_audio": documento["tiene_evidencia_audio"],
                "tiene_evidencia_video": documento["tiene_evidencia_video"],
                "tiene_evidencia_foto": documento["tiene_evidencia_foto"]
            }
        }
    )

    multimedia["url"] = generar_url_temporal(object_key)

    return {
        "mensaje": "Archivo multimedia registrado correctamente",
        "archivo": multimedia
    }

@router.get(
    "/ritual-agricola/{id}/multimedia",
    tags=["Ritual y Ceremonia Agrícola"]
)
def consultar_multimedia_ritual(id: str):

    documento = obtener_ritual_agricola(id)

    archivos = []

    for archivo in documento.get("multimedia", []):

        object_key = archivo.get("object_key")

        archivo["url"] = (
            generar_url_temporal(object_key)
            if object_key else None
        )

        archivos.append(archivo)

    return archivos

@router.delete(
    "/ritual-agricola/{id}/multimedia/{archivo_id}",
    tags=["Ritual y Ceremonia Agrícola"]
)
def eliminar_multimedia_ritual(
    id: str,
    archivo_id: str
):

    documento = obtener_ritual_agricola(id)

    archivo = next(
        (
            item for item in documento.get("multimedia", [])
            if item.get("archivo_id") == archivo_id
        ),
        None
    )

    if not archivo:
        raise HTTPException(
            status_code=404,
            detail="Archivo multimedia no encontrado"
        )

    object_key = archivo.get("object_key")

    if object_key:
        eliminar_archivo(object_key)

    rituales_agricolas_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$pull": {
                "multimedia": {
                    "archivo_id": archivo_id
                }
            },
            "$set": {
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    documento = obtener_ritual_agricola(id)

    actualizar_indicadores(documento)

    rituales_agricolas_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$set": {
                "tiene_evidencia_audio": documento["tiene_evidencia_audio"],
                "tiene_evidencia_video": documento["tiene_evidencia_video"],
                "tiene_evidencia_foto": documento["tiene_evidencia_foto"]
            }
        }
    )

    return {
        "mensaje": "Archivo multimedia eliminado correctamente"
    }

def obtener_narrativa_oral(id: str):

    object_id = validar_object_id(id)

    documento = narrativas_orales_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Narrativa oral no encontrada"
        )

    return documento


def actualizar_indicadores_narrativa(documento):

    archivos = documento.get("multimedia", [])

    documento["tiene_audio"] = any(
        archivo.get("tipo_medio") == "audio"
        for archivo in archivos
    )

    documento["tiene_video"] = any(
        archivo.get("tipo_medio") == "video"
        for archivo in archivos
    )

@router.post(
    "/narrativa-oral",
    tags=["Narrativa Oral"]
)
def crear_narrativa_oral(
    datos: NarrativaOralCrear
):

    ahora = datetime.now(timezone.utc)

    documento = datos.model_dump(mode="json")

    documento.update({

        "multimedia": [],

        "tiene_audio": False,
        "tiene_video": False,

        "fecha_registro": date.today().isoformat(),

        "created_at": ahora,
        "updated_at": ahora

    })

    resultado = narrativas_orales_collection.insert_one(
        documento
    )

    documento["_id"] = resultado.inserted_id

    return serializar_documento(documento)

@router.get(
    "/narrativa-oral",
    tags=["Narrativa Oral"]
)
def listar_narrativas_orales(

    comunidad_id: str = None,
    productor_id: str = None,
    tipo_narrativa_oral_id: int = None,
    lengua_id: int = None,
    vinculo_maiz_id: int = None,
    esta_vigente: bool = None

):

    filtros = {}

    if comunidad_id:
        filtros["comunidad_id"] = comunidad_id

    if productor_id:
        filtros["productor_id"] = productor_id

    if tipo_narrativa_oral_id is not None:
        filtros["tipo_narrativa_oral_id"] = (
            tipo_narrativa_oral_id
        )

    if lengua_id is not None:
        filtros["lengua_id"] = lengua_id

    if vinculo_maiz_id is not None:
        filtros["vinculo_maiz_id"] = vinculo_maiz_id

    if esta_vigente is not None:
        filtros["esta_vigente"] = esta_vigente

    documentos = narrativas_orales_collection.find(
        filtros
    ).sort("created_at", -1)

    return [
        serializar_documento(documento)
        for documento in documentos
    ]

@router.get(
    "/narrativa-oral/{id}",
    tags=["Narrativa Oral"]
)
def consultar_narrativa_oral(id: str):

    documento = obtener_narrativa_oral(id)

    return serializar_documento(documento)

@router.patch(
    "/narrativa-oral/{id}",
    tags=["Narrativa Oral"]
)
def actualizar_narrativa_oral(
    id: str,
    datos: NarrativaOralActualizar
):

    object_id = validar_object_id(id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json"
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron datos para actualizar"
        )

    cambios["updated_at"] = datetime.now(timezone.utc)

    resultado = narrativas_orales_collection.update_one(
        {"_id": object_id},
        {"$set": cambios}
    )

    if resultado.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Narrativa oral no encontrada"
        )

    return consultar_narrativa_oral(id)

@router.delete(
    "/narrativa-oral/{id}",
    tags=["Narrativa Oral"]
)
def eliminar_narrativa_oral(id: str):

    documento = obtener_narrativa_oral(id)

    # Eliminar archivos multimedia del bucket
    for archivo in documento.get("multimedia", []):

        object_key = archivo.get("object_key")

        if object_key:
            eliminar_archivo(object_key)

    resultado = narrativas_orales_collection.delete_one(
        {"_id": documento["_id"]}
    )

    if resultado.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="No fue posible eliminar la narrativa oral"
        )

    return {
        "mensaje": "Narrativa oral eliminada correctamente"
    }

@router.post(
    "/narrativa-oral/{id}/multimedia",
    tags=["Narrativa Oral"]
)
def subir_multimedia_narrativa(

    id: str,

    archivo: UploadFile = File(...),

    tipo_medio: str = Form(...),

    descripcion: str = Form(None),

    fecha_captura: datetime = Form(None)

):

    documento = obtener_narrativa_oral(id)

    tipos_permitidos = {
        "audio": ["audio/"],
        "video": ["video/"]
    }

    if tipo_medio not in tipos_permitidos:
        raise HTTPException(
            status_code=400,
            detail="Tipo de medio no permitido. Utiliza audio o video"
        )

    content_type = archivo.content_type or ""

    if not any(
        content_type.startswith(tipo)
        for tipo in tipos_permitidos[tipo_medio]
    ):
        raise HTTPException(
            status_code=400,
            detail="El formato del archivo no corresponde al tipo de medio"
        )

    extension = Path(archivo.filename or "").suffix.lower() or ".bin"

    archivo_id = str(uuid.uuid4())

    object_key = (
        f"cultural/narrativa-oral/{id}/"
        f"{archivo_id}{extension}"
    )

    try:

        subir_archivo(
            archivo.file,
            object_key,
            content_type
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Error al subir el archivo: {str(error)}"
        )

    multimedia = {

        "archivo_id": archivo_id,
        "tipo_medio": tipo_medio,
        "nombre_archivo": archivo.filename,
        "content_type": content_type,
        "object_key": object_key,
        "descripcion": descripcion,

        "fecha_captura": (
            fecha_captura.isoformat()
            if fecha_captura else None
        ),

        "fecha_subida": datetime.now(timezone.utc)

    }

    try:

        narrativas_orales_collection.update_one(
            {"_id": documento["_id"]},
            {
                "$push": {
                    "multimedia": multimedia
                },
                "$set": {
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )

    except Exception as error:

        eliminar_archivo(object_key)

        raise HTTPException(
            status_code=500,
            detail=f"Error al registrar el archivo: {str(error)}"
        )

    documento = obtener_narrativa_oral(id)

    actualizar_indicadores_narrativa(documento)

    narrativas_orales_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$set": {
                "tiene_audio": documento["tiene_audio"],
                "tiene_video": documento["tiene_video"]
            }
        }
    )

    multimedia["url"] = generar_url_temporal(object_key)

    return {
        "mensaje": "Archivo multimedia registrado correctamente",
        "archivo": multimedia
    }

@router.get(
    "/narrativa-oral/{id}/multimedia",
    tags=["Narrativa Oral"]
)
def consultar_multimedia_narrativa(id: str):

    documento = obtener_narrativa_oral(id)

    archivos = []

    for archivo in documento.get("multimedia", []):

        object_key = archivo.get("object_key")

        archivo["url"] = (
            generar_url_temporal(object_key)
            if object_key else None
        )

        archivos.append(archivo)

    return archivos

@router.delete(
    "/narrativa-oral/{id}/multimedia/{archivo_id}",
    tags=["Narrativa Oral"]
)
def eliminar_multimedia_narrativa(

    id: str,
    archivo_id: str

):

    documento = obtener_narrativa_oral(id)

    archivo = next(
        (
            item for item in documento.get("multimedia", [])
            if item.get("archivo_id") == archivo_id
        ),
        None
    )

    if not archivo:
        raise HTTPException(
            status_code=404,
            detail="Archivo multimedia no encontrado"
        )

    object_key = archivo.get("object_key")

    if object_key:
        eliminar_archivo(object_key)

    narrativas_orales_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$pull": {
                "multimedia": {
                    "archivo_id": archivo_id
                }
            },
            "$set": {
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    documento = obtener_narrativa_oral(id)

    actualizar_indicadores_narrativa(documento)

    narrativas_orales_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$set": {
                "tiene_audio": documento["tiene_audio"],
                "tiene_video": documento["tiene_video"]
            }
        }
    )

    return {
        "mensaje": "Archivo multimedia eliminado correctamente"
    }

def obtener_gastronomia_tradicional(id: str):

    object_id = validar_object_id(id)

    documento = gastronomia_tradicional_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Registro de gastronomía tradicional no encontrado"
        )

    return documento


def actualizar_indicadores_gastronomia(documento):

    archivos = documento.get("multimedia", [])

    documento["tiene_foto"] = any(
        archivo.get("tipo_medio") == "foto"
        for archivo in archivos
    )

    documento["tiene_video"] = any(
        archivo.get("tipo_medio") == "video"
        for archivo in archivos
    )

@router.post(
    "/gastronomia-tradicional",
    tags=["Gastronomía Tradicional"]
)
def crear_gastronomia_tradicional(
    datos: GastronomiaTradicionalCrear
):

    ahora = datetime.now(timezone.utc)

    documento = datos.model_dump(mode="json")

    documento.update({

        "multimedia": [],

        "tiene_foto": False,
        "tiene_video": False,

        "fecha_registro": date.today().isoformat(),

        "created_at": ahora,
        "updated_at": ahora

    })

    resultado = gastronomia_tradicional_collection.insert_one(
        documento
    )

    documento["_id"] = resultado.inserted_id

    return serializar_documento(documento)

@router.get(
    "/gastronomia-tradicional",
    tags=["Gastronomía Tradicional"]
)
def listar_gastronomia_tradicional(

    comunidad_id: str = None,
    lengua_id: int = None,
    uso_maiz_id: int = None,
    ocasion_id: int = None,
    frecuencia_preparacion: str = None,
    esta_vigente: bool = None

):

    filtros = {}

    if comunidad_id:
        filtros["comunidad_id"] = comunidad_id

    if lengua_id is not None:
        filtros["lengua_id"] = lengua_id

    if uso_maiz_id is not None:
        filtros["uso_maiz_id"] = uso_maiz_id

    if ocasion_id is not None:
        filtros["ocasion_id"] = ocasion_id

    if frecuencia_preparacion is not None:

        frecuencias_permitidas = [
            "diaria",
            "semanal",
            "mensual",
            "estacional",
            "festiva",
            "en_desuso"
        ]

        if frecuencia_preparacion not in frecuencias_permitidas:
            raise HTTPException(
                status_code=400,
                detail="Frecuencia de preparación no válida"
            )

        filtros["frecuencia_preparacion"] = frecuencia_preparacion

    if esta_vigente is not None:
        filtros["esta_vigente"] = esta_vigente

    documentos = gastronomia_tradicional_collection.find(
        filtros
    ).sort("created_at", -1)

    return [
        serializar_documento(documento)
        for documento in documentos
    ]

@router.get(
    "/gastronomia-tradicional/{id}",
    tags=["Gastronomía Tradicional"]
)
def consultar_gastronomia_tradicional(id: str):

    documento = obtener_gastronomia_tradicional(id)

    return serializar_documento(documento)

@router.patch(
    "/gastronomia-tradicional/{id}",
    tags=["Gastronomía Tradicional"]
)
def actualizar_gastronomia_tradicional(
    id: str,
    datos: GastronomiaTradicionalActualizar
):

    object_id = validar_object_id(id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json"
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron datos para actualizar"
        )

    cambios["updated_at"] = datetime.now(timezone.utc)

    resultado = gastronomia_tradicional_collection.update_one(
        {"_id": object_id},
        {"$set": cambios}
    )

    if resultado.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Gastronomía tradicional no encontrada"
        )

    return consultar_gastronomia_tradicional(id)

@router.delete(
    "/gastronomia-tradicional/{id}",
    tags=["Gastronomía Tradicional"]
)
def eliminar_gastronomia_tradicional(id: str):

    documento = obtener_gastronomia_tradicional(id)

    for archivo in documento.get("multimedia", []):

        object_key = archivo.get("object_key")

        if object_key:
            eliminar_archivo(object_key)

    resultado = gastronomia_tradicional_collection.delete_one(
        {"_id": documento["_id"]}
    )

    if resultado.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="No fue posible eliminar el registro gastronómico"
        )

    return {
        "mensaje": "Registro de gastronomía tradicional eliminado correctamente"
    }

@router.post(
    "/gastronomia-tradicional/{id}/multimedia",
    tags=["Gastronomía Tradicional"]
)
def subir_multimedia_gastronomia(

    id: str,

    archivo: UploadFile = File(...),

    tipo_medio: str = Form(...),

    descripcion: str = Form(None),

    fecha_captura: datetime = Form(None)

):

    documento = obtener_gastronomia_tradicional(id)

    tipos_permitidos = {
        "foto": ["image/"],
        "video": ["video/"]
    }

    if tipo_medio not in tipos_permitidos:
        raise HTTPException(
            status_code=400,
            detail="Tipo de medio no permitido. Utiliza foto o video"
        )

    content_type = archivo.content_type or ""

    if not any(
        content_type.startswith(tipo)
        for tipo in tipos_permitidos[tipo_medio]
    ):
        raise HTTPException(
            status_code=400,
            detail="El formato del archivo no corresponde al tipo de medio"
        )

    extension = Path(archivo.filename or "").suffix.lower() or ".bin"

    archivo_id = str(uuid.uuid4())

    object_key = (
        f"cultural/gastronomia-tradicional/{id}/"
        f"{archivo_id}{extension}"
    )

    try:

        subir_archivo(
            archivo.file,
            object_key,
            content_type
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Error al subir el archivo: {str(error)}"
        )

    multimedia = {

        "archivo_id": archivo_id,
        "tipo_medio": tipo_medio,
        "nombre_archivo": archivo.filename,
        "content_type": content_type,
        "object_key": object_key,
        "descripcion": descripcion,

        "fecha_captura": (
            fecha_captura.isoformat()
            if fecha_captura else None
        ),

        "fecha_subida": datetime.now(timezone.utc)

    }

    try:

        gastronomia_tradicional_collection.update_one(
            {"_id": documento["_id"]},
            {
                "$push": {
                    "multimedia": multimedia
                },
                "$set": {
                    "updated_at": datetime.now(timezone.utc)
                }
            }
        )

    except Exception as error:

        eliminar_archivo(object_key)

        raise HTTPException(
            status_code=500,
            detail=f"Error al registrar el archivo: {str(error)}"
        )

    documento = obtener_gastronomia_tradicional(id)

    actualizar_indicadores_gastronomia(documento)

    gastronomia_tradicional_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$set": {
                "tiene_foto": documento["tiene_foto"],
                "tiene_video": documento["tiene_video"]
            }
        }
    )

    multimedia["url"] = generar_url_temporal(object_key)

    return {
        "mensaje": "Archivo multimedia registrado correctamente",
        "archivo": multimedia
    }

@router.get(
    "/gastronomia-tradicional/{id}/multimedia",
    tags=["Gastronomía Tradicional"]
)
def consultar_multimedia_gastronomia(id: str):

    documento = obtener_gastronomia_tradicional(id)

    archivos = []

    for archivo in documento.get("multimedia", []):

        object_key = archivo.get("object_key")

        archivo["url"] = (
            generar_url_temporal(object_key)
            if object_key else None
        )

        archivos.append(archivo)

    return archivos

@router.delete(
    "/gastronomia-tradicional/{id}/multimedia/{archivo_id}",
    tags=["Gastronomía Tradicional"]
)
def eliminar_multimedia_gastronomia(

    id: str,
    archivo_id: str

):

    documento = obtener_gastronomia_tradicional(id)

    archivo = next(
        (
            item for item in documento.get("multimedia", [])
            if item.get("archivo_id") == archivo_id
        ),
        None
    )

    if not archivo:
        raise HTTPException(
            status_code=404,
            detail="Archivo multimedia no encontrado"
        )

    object_key = archivo.get("object_key")

    if object_key:
        eliminar_archivo(object_key)

    gastronomia_tradicional_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$pull": {
                "multimedia": {
                    "archivo_id": archivo_id
                }
            },
            "$set": {
                "updated_at": datetime.now(timezone.utc)
            }
        }
    )

    documento = obtener_gastronomia_tradicional(id)

    actualizar_indicadores_gastronomia(documento)

    gastronomia_tradicional_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$set": {
                "tiene_foto": documento["tiene_foto"],
                "tiene_video": documento["tiene_video"]
            }
        }
    )

    return {
        "mensaje": "Archivo multimedia eliminado correctamente"
    }

# ============================================================
# TRANSMISIÓN INTERGENERACIONAL
# ============================================================

@router.post(
    "/transmision-conocimiento",
    tags=["Transmisión Intergeneracional"]
)
async def crear_transmision_conocimiento(
    datos: TransmisionConocimientoCrear
):
    documento = datos.model_dump(mode="json")

    documento["fecha_registro"] = date.today().isoformat()

    ahora = datetime.now(timezone.utc)
    documento["created_at"] = ahora
    documento["updated_at"] = ahora

    resultado = await transmision_conocimiento_collection.insert_one(
        documento
    )

    return {
        "mensaje": "Registro de transmisión de conocimiento creado correctamente",
        "id": str(resultado.inserted_id)
    }


@router.get(
    "/transmision-conocimiento",
    tags=["Transmisión Intergeneracional"]
)
async def listar_transmisiones_conocimiento(
    productor_id: Optional[UUID] = None
):
    filtro = {}

    if productor_id:
        filtro["productor_id"] = str(productor_id)

    registros = await transmision_conocimiento_collection.find(
        filtro
    ).sort("created_at", -1).to_list(length=None)

    return [
        serializar_documento(registro)
        for registro in registros
    ]


@router.get(
    "/transmision-conocimiento/{id}",
    tags=["Transmisión Intergeneracional"]
)
async def obtener_transmision_conocimiento(id: str):

    validar_object_id(id)

    registro = await transmision_conocimiento_collection.find_one(
        {"_id": ObjectId(id)}
    )

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Registro de transmisión de conocimiento no encontrado"
        )

    return serializar_documento(registro)


@router.patch(
    "/transmision-conocimiento/{id}",
    tags=["Transmisión Intergeneracional"]
)
async def actualizar_transmision_conocimiento(
    id: str,
    datos: TransmisionConocimientoActualizar
):

    validar_object_id(id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json"
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron campos para actualizar"
        )

    cambios["updated_at"] = datetime.now(timezone.utc)

    resultado = await transmision_conocimiento_collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": cambios}
    )

    if resultado.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Registro de transmisión de conocimiento no encontrado"
        )

    return {
        "mensaje": "Registro de transmisión de conocimiento actualizado correctamente"
    }


@router.delete(
    "/transmision-conocimiento/{id}",
    tags=["Transmisión Intergeneracional"]
)
async def eliminar_transmision_conocimiento(id: str):

    validar_object_id(id)

    resultado = await transmision_conocimiento_collection.delete_one(
        {"_id": ObjectId(id)}
    )

    if resultado.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Registro de transmisión de conocimiento no encontrado"
        )

    return {
        "mensaje": "Registro de transmisión de conocimiento eliminado correctamente"
    }


@router.post(
    "/identidad-cultural",
    tags=["Identidad Cultural"]
)
async def crear_identidad_cultural(
    datos: IdentidadCulturalCrear
):
    documento = datos.model_dump(mode="json")

    documento["fecha_registro"] = date.today().isoformat()

    ahora = datetime.now(timezone.utc)
    documento["created_at"] = ahora
    documento["updated_at"] = ahora

    resultado = await identidad_cultural_collection.insert_one(
        documento
    )

    return {
        "mensaje": "Registro de identidad cultural creado correctamente",
        "id": str(resultado.inserted_id)
    }


@router.get(
    "/identidad-cultural",
    tags=["Identidad Cultural"]
)
async def listar_identidades_culturales(
    productor_id: Optional[UUID] = None
):
    filtro = {}

    if productor_id:
        filtro["productor_id"] = str(productor_id)

    registros = await identidad_cultural_collection.find(
        filtro
    ).sort("created_at", -1).to_list(length=None)

    return [
        serializar_documento(registro)
        for registro in registros
    ]


@router.get(
    "/identidad-cultural/{id}",
    tags=["Identidad Cultural"]
)
async def obtener_identidad_cultural(id: str):

    validar_object_id(id)

    registro = await identidad_cultural_collection.find_one(
        {"_id": ObjectId(id)}
    )

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Registro de identidad cultural no encontrado"
        )

    return serializar_documento(registro)


@router.patch(
    "/identidad-cultural/{id}",
    tags=["Identidad Cultural"]
)
async def actualizar_identidad_cultural(
    id: str,
    datos: IdentidadCulturalActualizar
):

    validar_object_id(id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json"
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron campos para actualizar"
        )

    cambios["updated_at"] = datetime.now(timezone.utc)

    resultado = await identidad_cultural_collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": cambios}
    )

    if resultado.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Registro de identidad cultural no encontrado"
        )

    return {
        "mensaje": "Registro de identidad cultural actualizado correctamente"
    }


@router.delete(
    "/identidad-cultural/{id}",
    tags=["Identidad Cultural"]
)
async def eliminar_identidad_cultural(id: str):

    validar_object_id(id)

    resultado = await identidad_cultural_collection.delete_one(
        {"_id": ObjectId(id)}
    )

    if resultado.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Registro de identidad cultural no encontrado"
        )

    return {
        "mensaje": "Registro de identidad cultural eliminado correctamente"
    }

# ============================================================
# NOMBRE EN LENGUA ORIGINARIA
# ============================================================

@router.post(
    "/nombre-lengua-originaria",
    tags=["Nombre en Lengua Originaria"]
)
async def crear_nombre_lengua_originaria(
    datos: NombreLenguaOriginariaCrear
):
    documento = datos.model_dump(mode="json")

    documento["fecha_registro"] = date.today().isoformat()

    ahora = datetime.now(timezone.utc)
    documento["created_at"] = ahora
    documento["updated_at"] = ahora

    resultado = await nombre_lengua_originaria_collection.insert_one(
        documento
    )

    return {
        "mensaje": "Nombre en lengua originaria registrado correctamente",
        "id": str(resultado.inserted_id)
    }


@router.get(
    "/nombre-lengua-originaria",
    tags=["Nombre en Lengua Originaria"]
)
async def listar_nombres_lengua_originaria(
    germoplasma_id: Optional[UUID] = None,
    lengua_id: Optional[int] = None,
    comunidad_id: Optional[UUID] = None,
    informante_id: Optional[UUID] = None
):
    filtro = {}

    if germoplasma_id:
        filtro["germoplasma_id"] = str(germoplasma_id)

    if lengua_id is not None:
        filtro["lengua_id"] = lengua_id

    if comunidad_id:
        filtro["comunidad_id"] = str(comunidad_id)

    if informante_id:
        filtro["informante_id"] = str(informante_id)

    registros = await nombre_lengua_originaria_collection.find(
        filtro
    ).sort("created_at", -1).to_list(length=None)

    return [
        serializar_documento(registro)
        for registro in registros
    ]


@router.get(
    "/nombre-lengua-originaria/{id}",
    tags=["Nombre en Lengua Originaria"]
)
async def obtener_nombre_lengua_originaria(id: str):

    validar_object_id(id)

    registro = await nombre_lengua_originaria_collection.find_one(
        {"_id": ObjectId(id)}
    )

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Nombre en lengua originaria no encontrado"
        )

    return serializar_documento(registro)


@router.patch(
    "/nombre-lengua-originaria/{id}",
    tags=["Nombre en Lengua Originaria"]
)
async def actualizar_nombre_lengua_originaria(
    id: str,
    datos: NombreLenguaOriginariaActualizar
):

    validar_object_id(id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json"
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron campos para actualizar"
        )

    cambios["updated_at"] = datetime.now(timezone.utc)

    resultado = await nombre_lengua_originaria_collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": cambios}
    )

    if resultado.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Nombre en lengua originaria no encontrado"
        )

    return {
        "mensaje": "Nombre en lengua originaria actualizado correctamente"
    }


@router.delete(
    "/nombre-lengua-originaria/{id}",
    tags=["Nombre en Lengua Originaria"]
)
async def eliminar_nombre_lengua_originaria(id: str):

    validar_object_id(id)

    resultado = await nombre_lengua_originaria_collection.delete_one(
        {"_id": ObjectId(id)}
    )

    if resultado.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Nombre en lengua originaria no encontrado"
        )

    return {
        "mensaje": "Nombre en lengua originaria eliminado correctamente"
    }

@router.post(
    "/medio-cultural",
    tags=["Medios Culturales"]
)
async def crear_medio_cultural(
    entidad_tipo: Literal[
        "saber_tradicional",
        "ritual_agricola",
        "narrativa_oral",
        "gastronomia_tradicional",
        "nombre_lengua_originaria",
        "identidad_cultural",
        "transmision_conocimiento",
        "sesion_entrevista"
    ] = Form(...),

    entidad_id: str = Form(...),

    tipo_medio: Literal[
        "foto",
        "audio",
        "video"
    ] = Form(...),

    archivo: UploadFile = File(...),

    campo_origen: Optional[str] = Form(None),
    descripcion: Optional[str] = Form(None),

    consentimiento_verificado: bool = Form(False),
    productor_id: Optional[UUID] = Form(None),

    duracion_seg: Optional[int] = Form(None),
    resolucion: Optional[str] = Form(None),

    uuid_envio: Optional[str] = Form(None),
    fecha_captura: Optional[date] = Form(None)
):

    # Identificador único del archivo
    archivo_id = str(uuid4())

    extension = Path(archivo.filename).suffix.lower()

    object_key = (
        f"cultural/medio-cultural/"
        f"{entidad_tipo}/{entidad_id}/"
        f"{archivo_id}{extension}"
    )

    # Obtener tamaño del archivo
    archivo.file.seek(0, 2)
    peso_bytes = archivo.file.tell()
    archivo.file.seek(0)

    peso_kb = round(peso_bytes / 1024)

    # Subir archivo a S3/R2
    subir_archivo(
        archivo.file,
        object_key,
        archivo.content_type
    )

    ahora = datetime.now(timezone.utc)

    documento = {
        "entidad_tipo": entidad_tipo,
        "entidad_id": entidad_id,

        "tipo_medio": tipo_medio,
        "nombre_archivo": archivo.filename,

        "campo_origen": campo_origen,
        "descripcion": descripcion,

        "consentimiento_verificado": consentimiento_verificado,
        "productor_id": str(productor_id) if productor_id else None,

        "duracion_seg": duracion_seg,
        "resolucion": resolucion,
        "peso_kb": peso_kb,
        "formato": extension.lstrip(".") or None,

        "uuid_envio": uuid_envio,
        "fecha_captura": (
            fecha_captura.isoformat()
            if fecha_captura
            else date.today().isoformat()
        ),

        "object_key": object_key,

        "created_at": ahora,
        "updated_at": ahora
    }

    resultado = await medios_culturales_collection.insert_one(
        documento
    )

    return {
        "mensaje": "Medio cultural registrado correctamente",
        "id": str(resultado.inserted_id),
        "nombre_archivo": archivo.filename,
        "object_key": object_key,
        "url_temporal": generar_url_temporal(object_key)
    }

@router.get(
    "/medio-cultural",
    tags=["Medios Culturales"]
)
async def listar_medios_culturales(
    entidad_tipo: Optional[str] = None,
    entidad_id: Optional[str] = None,
    productor_id: Optional[UUID] = None,
    tipo_medio: Optional[str] = None
):

    filtro = {}

    if entidad_tipo:
        filtro["entidad_tipo"] = entidad_tipo

    if entidad_id:
        filtro["entidad_id"] = entidad_id

    if productor_id:
        filtro["productor_id"] = str(productor_id)

    if tipo_medio:
        filtro["tipo_medio"] = tipo_medio

    registros = await medios_culturales_collection.find(
        filtro
    ).sort("created_at", -1).to_list(length=None)

    respuesta = []

    for registro in registros:

        registro["id"] = str(registro.pop("_id"))

        registro["url_temporal"] = generar_url_temporal(
            registro["object_key"]
        )

        respuesta.append(registro)

    return respuesta

@router.get(
    "/medio-cultural/{id}",
    tags=["Medios Culturales"]
)
async def obtener_medio_cultural(id: str):

    validar_object_id(id)

    registro = await medios_culturales_collection.find_one(
        {"_id": ObjectId(id)}
    )

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Medio cultural no encontrado"
        )

    registro["id"] = str(registro.pop("_id"))

    registro["url_temporal"] = generar_url_temporal(
        registro["object_key"]
    )

    return registro

@router.patch(
    "/medio-cultural/{id}",
    tags=["Medios Culturales"]
)
async def actualizar_medio_cultural(
    id: str,
    datos: MedioCulturalActualizar
):

    validar_object_id(id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json"
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron campos para actualizar"
        )

    cambios["updated_at"] = datetime.now(timezone.utc)

    resultado = await medios_culturales_collection.update_one(
        {"_id": ObjectId(id)},
        {"$set": cambios}
    )

    if resultado.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Medio cultural no encontrado"
        )

    return {
        "mensaje": "Metadatos del medio cultural actualizados correctamente"
    }

@router.delete(
    "/medio-cultural/{id}",
    tags=["Medios Culturales"]
)
async def eliminar_medio_cultural(id: str):

    validar_object_id(id)

    registro = await medios_culturales_collection.find_one(
        {"_id": ObjectId(id)}
    )

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Medio cultural no encontrado"
        )

    # Eliminar archivo de S3/R2
    eliminar_archivo(registro["object_key"])

    # Eliminar metadatos de MongoDB
    await medios_culturales_collection.delete_one(
        {"_id": ObjectId(id)}
    )

    return {
        "mensaje": "Medio cultural eliminado correctamente"
    }

# ============================================================
# MÓDULO 10: USOS DEL MAÍZ COSECHADO
# ============================================================

from fastapi import APIRouter, HTTPException, status

def validar_porcentajes_uso(datos: dict):
    campos = [
        "pct_autoconsumo",
        "pct_venta",
        "pct_semilla",
        "pct_forraje",
        "pct_otro"
    ]

    total = sum(datos.get(campo) or 0 for campo in campos)

    if total > 100:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"La suma de los porcentajes no puede superar 100%. Total recibido: {total}%."
        )

@router.post(
    "/uso-maiz",
    response_model=UsoMaizRespuesta,
    status_code=status.HTTP_201_CREATED,
    tags=["Usos del Maíz Cosechado"]
)
async def crear_uso_maiz(datos: UsoMaizCrear):

    datos_dict = datos.model_dump(mode="json")

    validar_porcentajes_uso(datos_dict)

    fecha_actual = datetime.now(timezone.utc)

    documento = {
        **datos_dict,
        "created_at": fecha_actual,
        "updated_at": fecha_actual
    }

    resultado = usos_maiz_collection.insert_one(documento)

    documento["id"] = str(resultado.inserted_id)

    return serializar_documento(documento)

@router.get(
    "/uso-maiz",
    response_model=list[UsoMaizRespuesta],
    tags=["Usos del Maíz Cosechado"]
)
async def listar_usos_maiz(
    cultivo_id: Optional[UUID] = None,
    sistema_cultivo_id: Optional[int] = None
):

    filtros = {}

    if cultivo_id is not None:
        filtros["cultivo_id"] = str(cultivo_id)

    if sistema_cultivo_id is not None:
        filtros["sistema_cultivo_id"] = sistema_cultivo_id

    documentos = list(
        usos_maiz_collection.find(filtros).sort("created_at", -1)
    )

    return [
        serializar_documento(documento)
        for documento in documentos
    ]

@router.get(
    "/uso-maiz/{id}",
    response_model=UsoMaizRespuesta,
    tags=["Usos del Maíz Cosechado"]
)
async def obtener_uso_maiz(id: str):

    documento = validar_object_id(
        usos_maiz_collection,
        id
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Registro de uso del maíz no encontrado."
        )

    return serializar_documento(documento)

@router.patch(
    "/uso-maiz/{id}",
    response_model=UsoMaizRespuesta,
    tags=["Usos del Maíz Cosechado"]
)
async def actualizar_uso_maiz(
    id: str,
    datos: UsoMaizActualizar
):

    documento = validar_object_id(
        usos_maiz_collection,
        id
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Registro de uso del maíz no encontrado."
        )

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json"
    )

    datos_finales = {
        **documento,
        **cambios
    }

    validar_porcentajes_uso(datos_finales)

    if cambios:
        cambios["updated_at"] = datetime.now(timezone.utc)

        usos_maiz_collection.update_one(
            {"_id": documento["_id"]},
            {"$set": cambios}
        )

    documento_actualizado = usos_maiz_collection.find_one(
        {"_id": documento["_id"]}
    )

    return serializar_documento(documento_actualizado)

@router.delete(
    "/uso-maiz/{id}",
    status_code=status.HTTP_200_OK,
    tags=["Usos del Maíz Cosechado"]
)
async def eliminar_uso_maiz(id: str):

    documento = validar_object_id(
        usos_maiz_collection,
        id
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Registro de uso del maíz no encontrado."
        )

    usos_maiz_collection.delete_one(
        {"_id": documento["_id"]}
    )

    return {
        "mensaje": "Registro de uso del maíz eliminado correctamente.",
        "id": id
    }                                        