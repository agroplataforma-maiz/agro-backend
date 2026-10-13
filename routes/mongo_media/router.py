from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db
from bson import ObjectId
from bson.errors import InvalidId

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from core.security import get_usuario_actual

from database_mongo import multimedia_collection, medios_parcela_collection, medios_culturales_collection, evidencias_fenotipicas_collection, germoplasma_imagenes_collection

from storage_s3 import AWS_BUCKET, subir_archivo, generar_url_temporal, eliminar_archivo

from schemas.multimedia_trazabilidad import MultimediaCrear
from schemas.multimedia_parcela import MultimediaParcelaCrear
from schemas.multimedia_cultural import MultimediaCulturalCrear
from schemas.multimedia_fenotipica import MultimediaFenotipicaCrear


router = APIRouter()

def serializar(documento):
    if not documento:
        return None

    documento = dict(documento)

    documento["id"] = str(
        documento.pop("_id")
    )

    return documento


def crear_documento(
    coleccion,
    datos,
    usuario
):

    documento = datos.model_dump(
        exclude_none=True
    )

    ahora = datetime.now(
        timezone.utc
    )

    documento["registrado_por"] = str(
        usuario["id"]
    )

    documento["creado_en"] = ahora
    documento["actualizado_en"] = ahora

    resultado = coleccion.insert_one(
        documento
    )

    documento["_id"] = resultado.inserted_id

    return serializar(
        documento
    )


def listar_documentos(
    coleccion
):

    documentos = coleccion.find()

    return [
        serializar(documento)
        for documento in documentos
    ]


def obtener_documento(
    coleccion,
    mongo_id
):

    try:
        object_id = ObjectId(
            mongo_id
        )

    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="ID MongoDB inválido"
        )

    documento = coleccion.find_one(
        {
            "_id": object_id
        }
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Documento no encontrado"
        )

    return serializar(
        documento
    )


# ==========================================================
# MULTIMEDIA
# ==========================================================

# @router.post(
#     "/multimedia",
#     status_code=201
# )
# def crear_multimedia(
#     datos: MultimediaCrear,
#     usuario=Depends(get_usuario_actual)
# ):

#     return crear_documento(
#         multimedia_collection,
#         datos,
#         usuario
#     )


# @router.get("/multimedia")
# def listar_multimedia(
#     usuario=Depends(get_usuario_actual)
# ):

#     return listar_documentos(
#         multimedia_collection
#     )


# @router.get(
#     "/multimedia/{mongo_id}"
# )
# def obtener_multimedia(
#     mongo_id: str,
#     usuario=Depends(get_usuario_actual)
# ):

#     return obtener_documento(
#         multimedia_collection,
#         mongo_id
#     )


# MEDIOS PARCELA

@router.post(
    "/medios-parcela",
    status_code=201,
    tags=["Multimedia Parcela"]
)
def crear_medio_parcela(
    datos: MultimediaParcelaCrear,
    usuario=Depends(get_usuario_actual)
):

    return crear_documento(
        medios_parcela_collection,
        datos,
        usuario
    )

# CARGAR LAS IMAGENES

@router.post(
    "/medios-parcela/upload",
    status_code=201,
    tags=["Multimedia Parcela"]
)
def subir_foto_parcela(
    parcela_id: UUID = Form(...),
    archivo: UploadFile = File(...),

    subtipo: str | None = Form(None),
    descripcion: str | None = Form(None),
    uuid_envio: str | None = Form(None),

    # GPS
    latitud: float = Form(...),
    longitud: float = Form(...),
    altitud_m: float | None = Form(None),
    precision_gps: float | None = Form(None),

    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual)
):

    if not -90 <= latitud <= 90:
        raise HTTPException(
            status_code=400,
            detail="Latitud inválida"
        )

    if not -180 <= longitud <= 180:
        raise HTTPException(
            status_code=400,
            detail="Longitud inválida"
        )

    tipos_permitidos = {
        "image/jpeg",
        "image/png",
        "image/webp",
    }

    if archivo.content_type not in tipos_permitidos:
        raise HTTPException(
            status_code=400,
            detail="Solo se permiten imágenes JPG, PNG o WEBP"
        )

    archivo.file.seek(0, 2)
    peso_bytes = archivo.file.tell()
    archivo.file.seek(0)

    maximo_bytes = 20 * 1024 * 1024

    if peso_bytes > maximo_bytes:
        raise HTTPException(
            status_code=400,
            detail="La fotografía supera el límite de 20 MB"
        )

    extension = Path(
        archivo.filename or "foto.jpg"
    ).suffix.lower()

    if not extension:
        extension = ".jpg"

    nombre_guardado = f"{uuid4()}{extension}"

    object_key = (
        f"parcelas/"
        f"{parcela_id}/"
        f"{nombre_guardado}"
    )

    try:
        subir_archivo(
            archivo.file,
            object_key,
            archivo.content_type
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al subir fotografía: {str(e)}"
        )

    try:

        consulta = text("""
            INSERT INTO core.ubicacion (
                nombre,
                tipo_ubicacion,
                descripcion,
                latitud,
                longitud,
                altitud_m,
                precision_gps,
                sistema_referencia,
                geom
            )
            VALUES (
                :nombre,
                'foto_parcela',
                :descripcion,
                :latitud,
                :longitud,
                :altitud_m,
                :precision_gps,
                'WGS84',

                ST_SetSRID(
                    ST_MakePoint(
                        :longitud,
                        :latitud
                    ),
                    4326
                )
            )
            RETURNING id
        """)

        resultado_ubicacion = db.execute(
            consulta,
            {
                "nombre": archivo.filename,
                "descripcion": descripcion,
                "latitud": latitud,
                "longitud": longitud,
                "altitud_m": altitud_m,
                "precision_gps": precision_gps,
            }
        )

        ubicacion_id = resultado_ubicacion.scalar_one()

        db.commit()

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Error al guardar ubicación en PostGIS: {str(e)}"
        )

    ahora = datetime.now(timezone.utc)

    documento = {
        "parcela_id": str(parcela_id),

        "ubicacion_id": str(ubicacion_id),

        "ubicacion": {
            "latitud": latitud,
            "longitud": longitud,
            "altitud_m": altitud_m,
            "precision_gps": precision_gps,
        },

        "tipo_medio": "foto",
        "subtipo": subtipo,

        "nombre_archivo": archivo.filename,
        "nombre_guardado": nombre_guardado,

        "bucket": AWS_BUCKET,
        "object_key": object_key,

        "formato": archivo.content_type,
        "peso_kb": round(peso_bytes / 1024),

        "descripcion": descripcion,
        "uuid_envio": uuid_envio,

        "registrado_por": str(
            usuario["id"]
        ),

        "fecha_captura": ahora,
        "creado_en": ahora,
        "actualizado_en": ahora,
    }

    resultado = medios_parcela_collection.insert_one(
        documento
    )

    url_temporal = generar_url_temporal(
        object_key
    )

    return {
        "mensaje": "Fotografía y ubicación guardadas correctamente",

        "mongo_id": str(
            resultado.inserted_id
        ),

        "parcela_id": str(
            parcela_id
        ),

        "ubicacion_id": str(
            ubicacion_id
        ),

        "ubicacion": {
            "latitud": latitud,
            "longitud": longitud,
            "altitud_m": altitud_m,
            "precision_gps": precision_gps,
        },

        "nombre_archivo": archivo.filename,
        "object_key": object_key,
        "url_temporal": url_temporal,
    }

# MOSTRAR LAS IMAGENES DE LAS PARCELAS     

@router.get("/medios-parcela", tags=["Multimedia Parcela"])
def listar_medios_parcela(
    usuario=Depends(get_usuario_actual)
):

    documentos = listar_documentos(
        medios_parcela_collection
    )

    for documento in documentos:

        object_key = documento.get(
            "object_key"
        )

        if object_key:
            documento["url_temporal"] = (
                generar_url_temporal(
                    object_key
                )
            )

    return documentos

# POLIGONO DE LA PARCELA 

@router.post(
    "/medios-parcela/parcela/{parcela_id}/preview-poligono",
    tags=["Multimedia Parcela"]
)
def preview_poligono_parcela(
    parcela_id: UUID,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual)
):

    documentos = list(
        medios_parcela_collection.find(
            {
                "parcela_id": str(parcela_id),
                "orden_perimetro": {
                    "$ne": None
                }
            }
        ).sort(
            "orden_perimetro",
            1
        )
    )

    if len(documentos) < 3:
        raise HTTPException(
            status_code=400,
            detail="Se necesitan al menos 3 puntos"
        )

    puntos = []

    for documento in documentos:

        ubicacion = documento.get("ubicacion")

        if not ubicacion:
            continue

        latitud = ubicacion.get("latitud")
        longitud = ubicacion.get("longitud")

        if latitud is None or longitud is None:
            continue

        puntos.append(
            (
                float(longitud),
                float(latitud)
            )
        )

    if len(puntos) < 3:
        raise HTTPException(
            status_code=400,
            detail="No hay suficientes puntos GPS válidos"
        )

    if puntos[0] != puntos[-1]:
        puntos.append(puntos[0])

    coordenadas = ", ".join(
        f"{lon} {lat}"
        for lon, lat in puntos
    )

    poligono_wkt = (
        f"POLYGON(({coordenadas}))"
    )

    resultado = db.execute(
        text("""
            SELECT
                ST_IsValid(
                    ST_GeomFromText(
                        :poligono,
                        4326
                    )
                ) AS valido,

                ST_IsValidReason(
                    ST_GeomFromText(
                        :poligono,
                        4326
                    )
                ) AS razon,

                ST_AsGeoJSON(
                    ST_GeomFromText(
                        :poligono,
                        4326
                    )
                ) AS geojson,

                ST_Area(
                    ST_GeomFromText(
                        :poligono,
                        4326
                    )::geography
                ) / 10000 AS superficie_ha
        """),
        {
            "poligono": poligono_wkt
        }
    ).mappings().one()

    return {
        "parcela_id": str(parcela_id),
        "valido": resultado["valido"],
        "razon": resultado["razon"],
        "numero_puntos": len(puntos) - 1,
        "superficie_ha": float(
            resultado["superficie_ha"]
        ),
        "poligono": resultado["geojson"],
        "guardado": False
    }

# OBTENER LOS MEDIOS DE LA PARCELA   

@router.get(
    "/medios-parcela/{mongo_id}",
    tags=["Multimedia Parcela"]
)
def obtener_medio_parcela(
    mongo_id: str,
    usuario=Depends(get_usuario_actual)
):

    documento = obtener_documento(
        medios_parcela_collection,
        mongo_id
    )

    object_key = documento.get("object_key")

    if object_key:
        documento["url_temporal"] = generar_url_temporal(
            object_key
        )

    return documento

# ACTUALIZAR IMAGEN DE PARCELA

@router.patch(
    "/medios-parcela/{mongo_id}",
    tags=["Multimedia Parcela"],
)
def actualizar_imagen_parcela(
    mongo_id: str,
    archivo: UploadFile | None = File(None),
    subtipo: str | None = Form(None),
    descripcion: str | None = Form(None),
    usuario=Depends(get_usuario_actual),
):
    try:
        object_id = ObjectId(mongo_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="ID MongoDB inválido",
        )

    documento = medios_parcela_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Imagen de parcela no encontrada",
        )

    cambios = {
        "actualizado_en": datetime.now(timezone.utc),
    }

    if subtipo is not None:
        cambios["subtipo"] = subtipo

    if descripcion is not None:
        cambios["descripcion"] = descripcion

    nuevo_object_key = None
    object_key_anterior = documento.get("object_key")

    if archivo is not None:
        tipos_permitidos = {
            "image/jpeg": ".jpg",
            "image/png": ".png",
            "image/webp": ".webp",
        }

        if archivo.content_type not in tipos_permitidos:
            raise HTTPException(
                status_code=400,
                detail="Solo se permiten imágenes JPG, PNG o WEBP",
            )

        archivo.file.seek(0, 2)
        peso_bytes = archivo.file.tell()
        archivo.file.seek(0)

        if peso_bytes == 0:
            raise HTTPException(
                status_code=400,
                detail="El archivo está vacío",
            )

        if peso_bytes > 20 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="La imagen supera el límite de 20 MB",
            )

        parcela_id = documento.get("parcela_id")

        if not parcela_id:
            raise HTTPException(
                status_code=500,
                detail="La imagen no tiene una parcela asociada",
            )

        extension = tipos_permitidos[archivo.content_type]
        nombre_guardado = f"{uuid4()}{extension}"

        nuevo_object_key = (
            f"parcelas/{parcela_id}/{nombre_guardado}"
        )

        try:
            subir_archivo(
                archivo.file,
                nuevo_object_key,
                archivo.content_type,
            )
        except Exception:
            raise HTTPException(
                status_code=500,
                detail="No se pudo subir la nueva imagen",
            )

        cambios.update({
            "nombre_archivo": archivo.filename or nombre_guardado,
            "nombre_guardado": nombre_guardado,
            "formato": archivo.content_type,
            "peso_kb": round(peso_bytes / 1024, 2),
            "bucket": AWS_BUCKET,
            "object_key": nuevo_object_key,
        })

    try:
        medios_parcela_collection.update_one(
            {"_id": object_id},
            {"$set": cambios},
        )
    except Exception:
        if nuevo_object_key:
            try:
                eliminar_archivo(nuevo_object_key)
            except Exception:
                pass

        raise HTTPException(
            status_code=500,
            detail="No se pudieron actualizar los metadatos de la imagen",
        )

    if nuevo_object_key and object_key_anterior:
        try:
            eliminar_archivo(object_key_anterior)
        except Exception:
            raise HTTPException(
                status_code=500,
                detail=(
                    "La imagen nueva quedó registrada, pero no se "
                    "pudo eliminar el archivo anterior"
                ),
            )

    documento_actualizado = medios_parcela_collection.find_one(
        {"_id": object_id}
    )

    if not documento_actualizado:
        raise HTTPException(
            status_code=500,
            detail="No se pudo recuperar la imagen actualizada",
        )

    documento_actualizado["id"] = str(
        documento_actualizado.pop("_id")
    )

    object_key = documento_actualizado.get("object_key")

    if object_key:
        try:
            documento_actualizado["url_temporal"] = (
                generar_url_temporal(object_key)
            )
        except Exception:
            documento_actualizado["url_temporal"] = None

    return {
        "mensaje": "Imagen de parcela actualizada correctamente",
        "imagen": documento_actualizado,
    }

# ELIMINAR IMAGEN DE PARCELA

@router.delete(
    "/medios-parcela/{mongo_id}",
    tags=["Multimedia Parcela"],
)
def eliminar_imagen_parcela(
    mongo_id: str,
    usuario=Depends(get_usuario_actual),
):
    try:
        object_id = ObjectId(mongo_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="ID MongoDB inválido",
        )

    documento = medios_parcela_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Imagen de parcela no encontrada",
        )

    object_key = documento.get("object_key")

    if object_key:
        try:
            eliminar_archivo(object_key)
        except Exception:
            raise HTTPException(
                status_code=500,
                detail=(
                    "No se pudo eliminar el archivo del almacenamiento. "
                    "El registro se conserva."
                ),
            )

    try:
        resultado = medios_parcela_collection.delete_one(
            {"_id": object_id}
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail=(
                "El archivo se eliminó, pero falló la eliminación "
                "de sus metadatos en MongoDB"
            ),
        )

    if resultado.deleted_count != 1:
        raise HTTPException(
            status_code=500,
            detail="No se pudo eliminar el registro de la imagen",
        )

    return {
        "mensaje": "Imagen de parcela eliminada correctamente",
        "mongo_id": mongo_id,
        "parcela_id": documento.get("parcela_id"),
    }


# ==========================================================
# MEDIOS CULTURALES
# ==========================================================

# @router.post(
#     "/medios-culturales",
#     status_code=201
# )
# def crear_medio_cultural(
#     datos: MultimediaCulturalCrear,
#     usuario=Depends(get_usuario_actual)
# ):

#     return crear_documento(
#         medios_culturales_collection,
#         datos,
#         usuario
#     )


# @router.get("/medios-culturales")
# def listar_medios_culturales(
#     usuario=Depends(get_usuario_actual)
# ):

#     return listar_documentos(
#         medios_culturales_collection
#     )


# @router.get(
#     "/medios-culturales/{mongo_id}"
# )
# def obtener_medio_cultural(
#     mongo_id: str,
#     usuario=Depends(get_usuario_actual)
# ):

#     return obtener_documento(
#         medios_culturales_collection,
#         mongo_id
#     )

# ==========================================================
# EVIDENCIAS FENOTÍPICAS
# ==========================================================

# @router.post(
#     "/evidencias-fenotipicas",
#     status_code=201
# )
# def crear_evidencia(
#     datos: MultimediaFenotipicaCrear,
#     usuario=Depends(get_usuario_actual)
# ):

#     return crear_documento(
#         evidencias_fenotipicas_collection,
#         datos,
#         usuario
#     )


# @router.get(
#     "/evidencias-fenotipicas"
# )
# def listar_evidencias(
#     usuario=Depends(get_usuario_actual)
# ):

#     return listar_documentos(
#         evidencias_fenotipicas_collection
#     )


# @router.get(
#     "/evidencias-fenotipicas/{mongo_id}"
# )
# def obtener_evidencia(
#     mongo_id: str,
#     usuario=Depends(get_usuario_actual)
# ):

#     return obtener_documento(
#         evidencias_fenotipicas_collection,
#         mongo_id
#     )



# ============================================================
# IMÁGENES DE GERMOPLASMA
# MongoDB + PostgreSQL + S3/R2
# ============================================================


# ------------------------------------------------------------
# SUBIR IMAGEN DE GERMOPLASMA
# ------------------------------------------------------------

@router.post(
    "/germoplasma/{germoplasma_id}/imagenes",
    status_code=201,
    tags=["Multimedia Germoplasma"]
)
def subir_imagen_germoplasma(
    germoplasma_id: UUID,
    archivo: UploadFile = File(...),
    subtipo: str = Form("mazorca"),
    descripcion: str | None = Form(None),
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual)
):
    germoplasma = db.execute(
        text("""
            SELECT id, codigo_accesion, nombre_local
            FROM core.germoplasma
            WHERE id = :germoplasma_id
        """),
        {"germoplasma_id": germoplasma_id}
    ).mappings().first()

    if not germoplasma:
        raise HTTPException(
            status_code=404,
            detail="Germoplasma no encontrado"
        )

    tipos_permitidos = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp"
    }

    if archivo.content_type not in tipos_permitidos:
        raise HTTPException(
            status_code=400,
            detail="Solo se permiten imágenes JPG, PNG o WEBP"
        )

    archivo.file.seek(0, 2)
    peso_bytes = archivo.file.tell()
    archivo.file.seek(0)

    if peso_bytes == 0:
        raise HTTPException(
            status_code=400,
            detail="El archivo está vacío"
        )

    if peso_bytes > 20 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="La imagen supera el límite de 20 MB"
        )

    extension = tipos_permitidos[archivo.content_type]
    nombre_guardado = f"{uuid4()}{extension}"

    object_key = (
        f"germoplasma/{germoplasma_id}/{nombre_guardado}"
    )

    try:
        subir_archivo(
            archivo.file,
            object_key,
            archivo.content_type
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="No se pudo subir la imagen al almacenamiento"
        )

    ahora = datetime.now(timezone.utc)

    documento = {
        "germoplasma_id": str(germoplasma_id),
        "codigo_accesion": germoplasma["codigo_accesion"],
        "nombre_local": germoplasma["nombre_local"],
        "tipo_medio": "imagen",
        "subtipo": subtipo,
        "nombre_archivo": archivo.filename or nombre_guardado,
        "nombre_guardado": nombre_guardado,
        "formato": archivo.content_type,
        "peso_kb": round(peso_bytes / 1024, 2),
        "bucket": AWS_BUCKET,
        "object_key": object_key,
        "descripcion": descripcion,
        "registrado_por": str(usuario["id"]),
        "creado_en": ahora,
        "actualizado_en": ahora
    }

    try:
        resultado = germoplasma_imagenes_collection.insert_one(
            documento
        )
    except Exception:
        raise HTTPException(
            status_code=500,
            detail=(
                "La imagen se subió, pero no se pudieron "
                "guardar sus metadatos en MongoDB"
            )
        )

    try:
        url_temporal = generar_url_temporal(object_key)
    except Exception:
        url_temporal = None

    return {
        "mensaje": "Imagen de germoplasma registrada correctamente",
        "mongo_id": str(resultado.inserted_id),
        "germoplasma_id": str(germoplasma_id),
        "codigo_accesion": germoplasma["codigo_accesion"],
        "nombre_archivo": documento["nombre_archivo"],
        "subtipo": subtipo,
        "object_key": object_key,
        "url_temporal": url_temporal
    }



# LISTAR IMAGENES DE UN GERMOPLASMA

@router.get(
    "/germoplasma/{germoplasma_id}/imagenes",
    tags=["Multimedia Germoplasma"]
)
def listar_imagenes_germoplasma(
    germoplasma_id: UUID,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual)
):
    existe = db.execute(
        text("""
            SELECT id
            FROM core.germoplasma
            WHERE id = :germoplasma_id
        """),
        {"germoplasma_id": germoplasma_id}
    ).first()

    if not existe:
        raise HTTPException(
            status_code=404,
            detail="Germoplasma no encontrado"
        )

    documentos = germoplasma_imagenes_collection.find(
        {"germoplasma_id": str(germoplasma_id)}
    ).sort("creado_en", -1)

    respuesta = []

    for documento in documentos:
        object_key = documento.get("object_key")

        documento["id"] = str(documento.pop("_id"))

        if object_key:
            try:
                documento["url_temporal"] = generar_url_temporal(
                    object_key
                )
            except Exception:
                documento["url_temporal"] = None

        respuesta.append(documento)

    return respuesta



# OBTENER UNA IMAGEN POR SU ID DE MONGODB

@router.get(
    "/germoplasma/imagenes/{mongo_id}",
    tags=["Multimedia Germoplasma"]
)
def obtener_imagen_germoplasma(
    mongo_id: str,
    usuario=Depends(get_usuario_actual)
):
    try:
        object_id = ObjectId(mongo_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="ID MongoDB inválido"
        )

    documento = germoplasma_imagenes_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Imagen de germoplasma no encontrada"
        )

    object_key = documento.get("object_key")
    documento["id"] = str(documento.pop("_id"))

    if object_key:
        try:
            documento["url_temporal"] = generar_url_temporal(
                object_key
            )
        except Exception:
            documento["url_temporal"] = None

    return documento

# ACTUALIZAR IMAGEN DE GERMOPLASMA

@router.patch(
    "/germoplasma/imagenes/{mongo_id}",
    tags=["Multimedia Germoplasma"],
)
def actualizar_imagen_germoplasma(
    mongo_id: str,
    archivo: UploadFile | None = File(None),
    subtipo: str | None = Form(None),
    descripcion: str | None = Form(None),
    usuario=Depends(get_usuario_actual),
):
    try:
        object_id = ObjectId(mongo_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="ID MongoDB inválido",
        )

    documento = germoplasma_imagenes_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Imagen de germoplasma no encontrada",
        )

    cambios = {
        "actualizado_en": datetime.now(timezone.utc),
    }

    if subtipo is not None:
        cambios["subtipo"] = subtipo

    if descripcion is not None:
        cambios["descripcion"] = descripcion

    nuevo_object_key = None
    object_key_anterior = documento.get("object_key")

    if archivo is not None:
        tipos_permitidos = {
            "image/jpeg": ".jpg",
            "image/png": ".png",
            "image/webp": ".webp",
        }

        if archivo.content_type not in tipos_permitidos:
            raise HTTPException(
                status_code=400,
                detail="Solo se permiten imágenes JPG, PNG o WEBP",
            )

        archivo.file.seek(0, 2)
        peso_bytes = archivo.file.tell()
        archivo.file.seek(0)

        if peso_bytes == 0:
            raise HTTPException(
                status_code=400,
                detail="El archivo está vacío",
            )

        if peso_bytes > 20 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="La imagen supera el límite de 20 MB",
            )

        extension = tipos_permitidos[archivo.content_type]

        nombre_guardado = f"{uuid4()}{extension}"

        germoplasma_id = documento.get("germoplasma_id")

        nuevo_object_key = (
            f"germoplasma/{germoplasma_id}/{nombre_guardado}"
        )

        try:
            subir_archivo(
                archivo.file,
                nuevo_object_key,
                archivo.content_type,
            )
        except Exception:
            raise HTTPException(
                status_code=500,
                detail="No se pudo subir la nueva imagen",
            )

        cambios.update({
            "nombre_archivo": archivo.filename or nombre_guardado,
            "nombre_guardado": nombre_guardado,
            "formato": archivo.content_type,
            "peso_kb": round(peso_bytes / 1024, 2),
            "bucket": AWS_BUCKET,
            "object_key": nuevo_object_key,
        })

    try:
        resultado = germoplasma_imagenes_collection.update_one(
            {"_id": object_id},
            {"$set": cambios},
        )
    except Exception:
        if nuevo_object_key:
            try:
                eliminar_archivo(nuevo_object_key)
            except Exception:
                pass

        raise HTTPException(
            status_code=500,
            detail="No se pudieron actualizar los metadatos",
        )

    if nuevo_object_key and object_key_anterior:
        try:
            eliminar_archivo(object_key_anterior)
        except Exception:
            raise HTTPException(
                status_code=500,
                detail=(
                    "La imagen se actualizó, pero no se pudo eliminar "
                    "el archivo anterior del almacenamiento"
                ),
            )

    documento_actualizado = germoplasma_imagenes_collection.find_one(
        {"_id": object_id}
    )

    respuesta = serializar(documento_actualizado)

    if respuesta.get("object_key"):
        try:
            respuesta["url_temporal"] = generar_url_temporal(
                respuesta["object_key"]
            )
        except Exception:
            respuesta["url_temporal"] = None

    return {
        "mensaje": "Imagen de germoplasma actualizada correctamente",
        "imagen": respuesta,
    }

# ELIMINAR IMAGEN DE GERMOPLASMA

@router.delete(
    "/germoplasma/imagenes/{mongo_id}",
    tags=["Multimedia Germoplasma"],
)
def eliminar_imagen_germoplasma(
    mongo_id: str,
    usuario=Depends(get_usuario_actual),
):
    try:
        object_id = ObjectId(mongo_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="ID MongoDB inválido",
        )

    documento = germoplasma_imagenes_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Imagen de germoplasma no encontrada",
        )

    object_key = documento.get("object_key")

    if object_key:
        try:
            eliminar_archivo(object_key)
        except Exception:
            raise HTTPException(
                status_code=500,
                detail="No se pudo eliminar la imagen del almacenamiento",
            )

    resultado = germoplasma_imagenes_collection.delete_one(
        {"_id": object_id}
    )

    if resultado.deleted_count != 1:
        raise HTTPException(
            status_code=500,
            detail="El archivo se eliminó, pero no se pudo eliminar su registro",
        )

    return {
        "mensaje": "Imagen de germoplasma eliminada correctamente",
        "mongo_id": mongo_id,
        "germoplasma_id": documento.get("germoplasma_id"),
    }