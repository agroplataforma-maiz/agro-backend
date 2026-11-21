"""
Router: Multimedia y Evidencias
Descripción: Gestión de archivos multimedia, fotografías de parcelas,
evidencias fenotípicas e imágenes de germoplasma.
Permite cargar, consultar, actualizar y eliminar archivos, así como
administrar sus metadatos y generar enlaces temporales de acceso.

==================== MULTIMEDIA DE PARCELAS ====================

1. REGISTRO Y CARGA
   POST    /medios-parcela         → Registra los metadatos de un medio asociado a una parcela.
   POST    /medios-parcela/upload  → Sube una fotografía de parcela, registra sus coordenadas GPS en PostGIS y guarda sus metadatos en MongoDB.

2. CONSULTA
   GET     /medios-parcela             → Lista los medios registrados y genera sus URL temporales.
   GET     /medios-parcela/{mongo_id}  → Obtiene un medio por su ID de MongoDB.

3. POLÍGONO DE PARCELA
   POST    /medios-parcela/parcela/{parcela_id}/preview-poligono → Construye y valida un polígono a partir de puntos GPS. Calcula su superficie y devuelve el resultado en GeoJSON. No guarda el polígono.

4. ACTUALIZACIÓN Y ELIMINACIÓN
   PATCH   /medios-parcela/{mongo_id}  → Actualiza los metadatos o reemplaza la imagen.
   DELETE  /medios-parcela/{mongo_id}  → Elimina el archivo del almacenamiento y sus metadatos de MongoDB.

==================== EVIDENCIAS FENOTÍPICAS ====================

1. REGISTRO
   POST    /evidencias-fenotipicas/upload  → Sube evidencias asociadas a una caracterización de maíz. Admite fotografías, videos, audios, documentos PDF, modelos 3D y otros archivos permitidos.

2. CONSULTA
   GET     /evidencias-fenotipicas             → Lista evidencias con filtros por caracterización, parcela, germoplasma, sección, característica y tipo de medio.
   GET     /evidencias-fenotipicas/{mongo_id}  → Obtiene una evidencia fenotípica por su ID.

3. ACTUALIZACIÓN Y ELIMINACIÓN
   PATCH   /evidencias-fenotipicas/{mongo_id}  → Actualiza los metadatos o reemplaza el archivo de evidencia.
   DELETE  /evidencias-fenotipicas/{mongo_id}  → Elimina el archivo del almacenamiento y sus metadatos de MongoDB.

==================== IMÁGENES DE GERMOPLASMA ====================

1. REGISTRO
   POST    /germoplasma/{germoplasma_id}/imagenes  → Sube y registra una imagen asociada a un germoplasma.

2. CONSULTA
   GET     /germoplasma/{germoplasma_id}/imagenes  → Lista las imágenes asociadas a un germoplasma.
   GET     /germoplasma/imagenes/{mongo_id}        → Obtiene una imagen por su ID de MongoDB.

3. ACTUALIZACIÓN Y ELIMINACIÓN
   PATCH   /germoplasma/imagenes/{mongo_id}  → Actualiza los metadatos o reemplaza una imagen.
   DELETE  /germoplasma/imagenes/{mongo_id}  → Elimina la imagen del almacenamiento y su registro en MongoDB.

==================== FUNCIONES AUXILIARES ====================

- serializar()
  → Convierte el identificador ObjectId de MongoDB a texto.

- crear_documento()
  → Registra documentos y agrega información de auditoría.

- listar_documentos()
  → Obtiene los documentos de una colección MongoDB.

- obtener_documento()
  → Busca un documento por su identificador MongoDB.

==================== ALMACENAMIENTO Y BASES DE DATOS ====================

- PostgreSQL/PostGIS:
  → Registra ubicaciones GPS de fotografías de parcelas.
  → Consulta información de germoplasma.

- MongoDB:
  → Almacena metadatos de medios de parcelas.
  → Almacena evidencias fenotípicas.
  → Almacena imágenes de germoplasma.

- AWS S3 / Cloudflare R2:
  → Almacena físicamente los archivos multimedia.
  → Genera URL temporales para consultar los archivos.
  → Permite reemplazar y eliminar archivos.

==================== RESUMEN ====================

Total de módulos funcionales: 3
Total de endpoints activos: 17

Distribución:
- Multimedia de parcelas: 7 endpoints.
- Evidencias fenotípicas: 5 endpoints.
- Imágenes de germoplasma: 5 endpoints.

Operaciones:
- POST: 5
- GET: 6
- PATCH: 3
- DELETE: 3

Nota:
- Las rutas de multimedia general y medios culturales están comentadas,
  por lo que no se consideran endpoints activos.
- El endpoint de vista previa del polígono solamente valida y genera
  el resultado; no guarda el polígono.
- Los endpoints activos requieren autenticación mediante
  get_usuario_actual.
- No se identificaron rutas activas duplicadas.
"""
from datetime import datetime, timezone
from pathlib import Path
from pydantic import ValidationError
from uuid import UUID, uuid4
from sqlalchemy.orm import Session
from sqlalchemy import text

from database import get_db
from bson import ObjectId
from bson.errors import InvalidId

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from core.security import get_usuario_actual

from database_mongo import multimedia_collection, medios_parcela_collection, medios_culturales_collection, evidencias_fenotipicas_collection, germoplasma_imagenes_collection, caracterizacion_maiz_collection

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
# MongoDB + S3/R2
# ==========================================================

@router.post(
    "/evidencias-fenotipicas/upload",
    status_code=201,
    tags=["Evidencias Fenotípicas"]
)
def subir_evidencia_fenotipica(
    caracterizacion_id: str = Form(...),
    archivo: UploadFile = File(...),

    # Caracterización
    seccion: str | None = Form(None),
    caracteristica: str | None = Form(None),

    # Evidencia
    tipo_medio: str = Form(...),
    subtipo: str | None = Form(None),
    descripcion: str | None = Form(None),

    # Información del archivo
    fecha_captura: datetime | None = Form(None),
    modelo_captura: str | None = Form(None),
    resolucion: str | None = Form(None),

    # Registro de campo
    registro_campo: str | None = Form(None),
    campo_origen: str | None = Form(None),
    uuid_envio: str | None = Form(None),

    # Información del custodio
    nombre_custodio: str | None = Form(None),
    testimonio_custodio: str | None = Form(None),
    fecha_entrevista: datetime | None = Form(None),

    # Fotografía histórica
    es_fotografia_historica: bool = Form(False),
    fecha_historica: datetime | None = Form(None),

    # Ubicación
    latitud: float | None = Form(None),
    longitud: float | None = Form(None),
    descripcion_ubicacion: str | None = Form(None),

    # Observaciones
    notas: str | None = Form(None),

    usuario=Depends(get_usuario_actual)
):

    # ------------------------------------------------------
    # 1. VALIDAR IDENTIFICADOR DE CARACTERIZACIÓN
    # ------------------------------------------------------

    try:
        caracterizacion_object_id = ObjectId(caracterizacion_id)

    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="ID de caracterización inválido"
        )

    caracterizacion = caracterizacion_maiz_collection.find_one(
        {"_id": caracterizacion_object_id}
    )

    if not caracterizacion:
        raise HTTPException(
            status_code=404,
            detail="Caracterización de maíz no encontrada"
        )

    # ------------------------------------------------------
    # 2. VALIDAR DATOS CON PYDANTIC
    # ------------------------------------------------------

    try:
        datos = MultimediaFenotipicaCrear(
            caracterizacion_id=caracterizacion_id,
            seccion=seccion,
            caracteristica=caracteristica,
            tipo_medio=tipo_medio,
            subtipo=subtipo,
            nombre_archivo=archivo.filename,
            campo_origen=campo_origen,
            uuid_envio=uuid_envio,
            fecha_captura=fecha_captura,
            modelo_captura=modelo_captura,
            resolucion=resolucion,
            registro_campo=registro_campo,
            nombre_custodio=nombre_custodio,
            testimonio_custodio=testimonio_custodio,
            fecha_entrevista=fecha_entrevista,
            es_fotografia_historica=es_fotografia_historica,
            fecha_historica=fecha_historica,
            latitud=latitud,
            longitud=longitud,
            descripcion_ubicacion=descripcion_ubicacion,
            notas=notas
        )

    except ValidationError as e:
        raise HTTPException(
            status_code=422,
            detail=e.errors(include_url=False)
        )

    # ------------------------------------------------------
    # 3. VALIDAR TIPO DE EVIDENCIA Y ARCHIVO
    # ------------------------------------------------------

    tipos_permitidos = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
        "video/mp4": ".mp4",
        "audio/mpeg": ".mp3",
        "audio/mp4": ".m4a",
        "audio/wav": ".wav",
        "application/pdf": ".pdf",
        "model/gltf-binary": ".glb",
        "model/gltf+json": ".gltf",
        "application/zip": ".zip"
    }

    if archivo.content_type not in tipos_permitidos:
        raise HTTPException(
            status_code=400,
            detail="Formato de archivo no permitido"
        )

    if tipo_medio in ["fotografia", "fotografia_dron"]:
        if archivo.content_type not in [
            "image/jpeg",
            "image/png",
            "image/webp"
        ]:
            raise HTTPException(
                status_code=400,
                detail="Este tipo de evidencia requiere una imagen"
            )

    if tipo_medio == "video":
        if not archivo.content_type.startswith("video/"):
            raise HTTPException(
                status_code=400,
                detail="La evidencia debe ser un video"
            )

    if tipo_medio in ["audio", "entrevista"]:
        if not archivo.content_type.startswith("audio/"):
            raise HTTPException(
                status_code=400,
                detail="La evidencia debe ser un archivo de audio"
            )

    if tipo_medio in [
        "documento",
        "resultado_laboratorio"
    ]:
        if archivo.content_type != "application/pdf":
            raise HTTPException(
                status_code=400,
                detail="Esta evidencia debe estar en formato PDF"
            )

    if tipo_medio == "modelo_3d":
        if archivo.content_type not in [
            "model/gltf-binary",
            "model/gltf+json",
            "application/zip"
        ]:
            raise HTTPException(
                status_code=400,
                detail="Formato de modelo 3D no permitido"
            )

    if tipo_medio == "ortomosaico":
        if archivo.content_type not in [
            "image/jpeg",
            "image/png",
            "image/tiff",
            "application/zip"
        ]:
            raise HTTPException(
                status_code=400,
                detail="Formato de ortomosaico no permitido"
            )

    # ------------------------------------------------------
    # 4. VALIDAR TAMAÑO DEL ARCHIVO
    # ------------------------------------------------------

    archivo.file.seek(0, 2)
    peso_bytes = archivo.file.tell()
    archivo.file.seek(0)

    if peso_bytes == 0:
        raise HTTPException(
            status_code=400,
            detail="El archivo está vacío"
        )

    limite_bytes = 100 * 1024 * 1024

    if peso_bytes > limite_bytes:
        raise HTTPException(
            status_code=400,
            detail="El archivo supera el límite de 100 MB"
        )

    # ------------------------------------------------------
    # 5. GENERAR RUTA DE ALMACENAMIENTO
    # ------------------------------------------------------

    extension = tipos_permitidos.get(
        archivo.content_type
    )

    if extension is None and archivo.content_type == "image/tiff":
        extension = ".tiff"

    nombre_guardado = f"{uuid4()}{extension}"

    object_key = (
        f"evidencias-fenotipicas/"
        f"{caracterizacion_id}/"
        f"{nombre_guardado}"
    )

    # ------------------------------------------------------
    # 6. SUBIR ARCHIVO A S3/R2
    # ------------------------------------------------------

    try:
        subir_archivo(
            archivo.file,
            object_key,
            archivo.content_type
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="No se pudo subir el archivo al almacenamiento"
        )

    # ------------------------------------------------------
    # 7. CONSTRUIR METADATOS
    # ------------------------------------------------------

    ahora = datetime.now(timezone.utc)

    documento = {
        # Relaciones
        "caracterizacion_id": caracterizacion_id,
        "parcela_id": caracterizacion.get("parcela_id"),
        "germoplasma_id": caracterizacion.get("germoplasma_id"),

        # Caracterización fenotípica
        "seccion": datos.seccion,
        "caracteristica": datos.caracteristica,

        # Tipo de evidencia
        "tipo_medio": datos.tipo_medio,
        "subtipo": datos.subtipo,

        # Archivo
        "nombre_archivo": archivo.filename or nombre_guardado,
        "nombre_guardado": nombre_guardado,
        "formato": archivo.content_type,
        "peso_kb": round(peso_bytes / 1024, 2),

        # Almacenamiento
        "bucket": AWS_BUCKET,
        "object_key": object_key,

        # Registro de campo
        "registro_campo": datos.registro_campo,
        "campo_origen": datos.campo_origen,
        "uuid_envio": datos.uuid_envio,

        # Información de captura
        "fecha_captura": datos.fecha_captura,
        "modelo_captura": datos.modelo_captura,
        "resolucion": datos.resolucion,

        # Custodio y testimonio
        "nombre_custodio": datos.nombre_custodio,
        "testimonio_custodio": datos.testimonio_custodio,
        "fecha_entrevista": datos.fecha_entrevista,

        # Fotografía histórica
        "es_fotografia_historica": datos.es_fotografia_historica,
        "fecha_historica": datos.fecha_historica,

        # Ubicación geográfica
        "ubicacion": {
            "latitud": datos.latitud,
            "longitud": datos.longitud,
            "descripcion": datos.descripcion_ubicacion
        },

        # Descripción y notas
        "descripcion": descripcion,
        "notas": datos.notas,

        # Auditoría
        "registrado_por": str(usuario["id"]),
        "creado_en": ahora,
        "actualizado_en": ahora
    }

    # ------------------------------------------------------
    # 8. GUARDAR METADATOS EN MONGODB
    # ------------------------------------------------------

    try:
        resultado = evidencias_fenotipicas_collection.insert_one(
            documento
        )

    except Exception:
        try:
            eliminar_archivo(object_key)
        except Exception:
            pass

        raise HTTPException(
            status_code=500,
            detail="No se pudieron guardar los metadatos de la evidencia"
        )

    # ------------------------------------------------------
    # 9. GENERAR URL TEMPORAL
    # ------------------------------------------------------

    try:
        url_temporal = generar_url_temporal(object_key)

    except Exception:
        url_temporal = None

    # ------------------------------------------------------
    # 10. RESPUESTA
    # ------------------------------------------------------

    return {
        "mensaje": "Evidencia fenotípica registrada correctamente",
        "mongo_id": str(resultado.inserted_id),
        "caracterizacion_id": caracterizacion_id,
        "seccion": seccion,
        "caracteristica": caracteristica,
        "tipo_medio": tipo_medio,
        "nombre_archivo": documento["nombre_archivo"],
        "registro_campo": registro_campo,
        "nombre_custodio": nombre_custodio,
        "es_fotografia_historica": es_fotografia_historica,
        "ubicacion": documento["ubicacion"],
        "object_key": object_key,
        "url_temporal": url_temporal
    }

@router.get(
    "/evidencias-fenotipicas",
    tags=["Evidencias Fenotípicas"]
)
def listar_evidencias_fenotipicas(
    caracterizacion_id: str | None = None,
    parcela_id: str | None = None,
    germoplasma_id: str | None = None,
    seccion: str | None = None,
    caracteristica: str | None = None,
    tipo_medio: str | None = None,
    limite: int = 50,
    pagina: int = 1,
    usuario=Depends(get_usuario_actual)
):
    if limite < 1 or limite > 100:
        raise HTTPException(
            status_code=400,
            detail="El límite debe estar entre 1 y 100"
        )

    if pagina < 1:
        raise HTTPException(
            status_code=400,
            detail="La página debe ser mayor que cero"
        )

    filtros = {}

    if caracterizacion_id:
        try:
            ObjectId(caracterizacion_id)
        except (InvalidId, TypeError):
            raise HTTPException(
                status_code=400,
                detail="ID de caracterización inválido"
            )

        filtros["caracterizacion_id"] = caracterizacion_id

    if parcela_id:
        filtros["parcela_id"] = parcela_id

    if germoplasma_id:
        filtros["germoplasma_id"] = germoplasma_id

    if seccion:
        filtros["seccion"] = seccion

    if caracteristica:
        filtros["caracteristica"] = caracteristica

    if tipo_medio:
        filtros["tipo_medio"] = tipo_medio

    total = evidencias_fenotipicas_collection.count_documents(
        filtros
    )

    desplazamiento = (pagina - 1) * limite

    documentos = evidencias_fenotipicas_collection.find(
        filtros
    ).sort(
        "creado_en", -1
    ).skip(
        desplazamiento
    ).limit(
        limite
    )

    respuesta = []

    for documento in documentos:
        documento = serializar(documento)

        object_key = documento.get("object_key")

        if object_key:
            try:
                documento["url_temporal"] = generar_url_temporal(
                    object_key
                )
            except Exception:
                documento["url_temporal"] = None

        respuesta.append(documento)

    return {
        "total": total,
        "pagina": pagina,
        "limite": limite,
        "total_paginas": (total + limite - 1) // limite,
        "evidencias": respuesta
    }

@router.get(
    "/evidencias-fenotipicas/{mongo_id}",
    tags=["Evidencias Fenotípicas"]
)
def obtener_evidencia_fenotipica(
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

    documento = evidencias_fenotipicas_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Evidencia fenotípica no encontrada"
        )

    respuesta = serializar(documento)

    object_key = documento.get("object_key")

    if object_key:
        try:
            respuesta["url_temporal"] = generar_url_temporal(
                object_key
            )
        except Exception:
            respuesta["url_temporal"] = None

    return respuesta

@router.patch(
    "/evidencias-fenotipicas/{mongo_id}",
    tags=["Evidencias Fenotípicas"]
)
def actualizar_evidencia_fenotipica(
    mongo_id: str,

    archivo: UploadFile | None = File(None),

    seccion: str | None = Form(None),
    caracteristica: str | None = Form(None),
    tipo_medio: str | None = Form(None),
    subtipo: str | None = Form(None),
    descripcion: str | None = Form(None),

    fecha_captura: datetime | None = Form(None),
    modelo_captura: str | None = Form(None),
    resolucion: str | None = Form(None),

    registro_campo: str | None = Form(None),
    campo_origen: str | None = Form(None),
    uuid_envio: str | None = Form(None),

    nombre_custodio: str | None = Form(None),
    testimonio_custodio: str | None = Form(None),
    fecha_entrevista: datetime | None = Form(None),

    es_fotografia_historica: bool | None = Form(None),
    fecha_historica: datetime | None = Form(None),

    latitud: float | None = Form(None),
    longitud: float | None = Form(None),
    descripcion_ubicacion: str | None = Form(None),

    notas: str | None = Form(None),

    usuario=Depends(get_usuario_actual)
):
    try:
        object_id = ObjectId(mongo_id)

    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="ID MongoDB inválido"
        )

    documento = evidencias_fenotipicas_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Evidencia fenotípica no encontrada"
        )

    # Recuperar la ubicación existente
    ubicacion_actual = documento.get("ubicacion") or {}

    datos_actuales = {
        "caracterizacion_id": documento["caracterizacion_id"],
        "seccion": documento.get("seccion"),
        "caracteristica": documento.get("caracteristica"),
        "tipo_medio": documento["tipo_medio"],
        "subtipo": documento.get("subtipo"),
        "nombre_archivo": documento.get("nombre_archivo"),
        "campo_origen": documento.get("campo_origen"),
        "uuid_envio": documento.get("uuid_envio"),
        "fecha_captura": documento.get("fecha_captura"),
        "modelo_captura": documento.get("modelo_captura"),
        "resolucion": documento.get("resolucion"),
        "registro_campo": documento.get("registro_campo"),
        "nombre_custodio": documento.get("nombre_custodio"),
        "testimonio_custodio": documento.get("testimonio_custodio"),
        "fecha_entrevista": documento.get("fecha_entrevista"),
        "es_fotografia_historica": documento.get(
            "es_fotografia_historica", False
        ),
        "fecha_historica": documento.get("fecha_historica"),
        "latitud": ubicacion_actual.get("latitud"),
        "longitud": ubicacion_actual.get("longitud"),
        "descripcion_ubicacion": ubicacion_actual.get("descripcion"),
        "notas": documento.get("notas")
    }

    # Aplicar cambios recibidos
    campos = {
        "seccion": seccion,
        "caracteristica": caracteristica,
        "tipo_medio": tipo_medio,
        "subtipo": subtipo,
        "descripcion": descripcion,
        "fecha_captura": fecha_captura,
        "modelo_captura": modelo_captura,
        "resolucion": resolucion,
        "registro_campo": registro_campo,
        "campo_origen": campo_origen,
        "uuid_envio": uuid_envio,
        "nombre_custodio": nombre_custodio,
        "testimonio_custodio": testimonio_custodio,
        "fecha_entrevista": fecha_entrevista,
        "es_fotografia_historica": es_fotografia_historica,
        "fecha_historica": fecha_historica,
        "latitud": latitud,
        "longitud": longitud,
        "descripcion_ubicacion": descripcion_ubicacion,
        "notas": notas
    }

    for campo, valor in campos.items():
        if valor is not None:
            if campo in datos_actuales:
                datos_actuales[campo] = valor

    if archivo is not None:
        datos_actuales["nombre_archivo"] = (
            archivo.filename or documento.get("nombre_archivo")
        )

    # Validar nuevamente con Pydantic
    try:
        datos_validados = MultimediaFenotipicaCrear(
            **datos_actuales
        )

    except ValidationError as e:
        raise HTTPException(
            status_code=422,
            detail=e.errors(include_url=False)
        )

    cambios = {
        "seccion": datos_validados.seccion,
        "caracteristica": datos_validados.caracteristica,
        "tipo_medio": datos_validados.tipo_medio,
        "subtipo": datos_validados.subtipo,
        "campo_origen": datos_validados.campo_origen,
        "uuid_envio": datos_validados.uuid_envio,
        "fecha_captura": datos_validados.fecha_captura,
        "modelo_captura": datos_validados.modelo_captura,
        "resolucion": datos_validados.resolucion,
        "registro_campo": datos_validados.registro_campo,
        "nombre_custodio": datos_validados.nombre_custodio,
        "testimonio_custodio": datos_validados.testimonio_custodio,
        "fecha_entrevista": datos_validados.fecha_entrevista,
        "es_fotografia_historica": datos_validados.es_fotografia_historica,
        "fecha_historica": datos_validados.fecha_historica,
        "ubicacion": {
            "latitud": datos_validados.latitud,
            "longitud": datos_validados.longitud,
            "descripcion": datos_validados.descripcion_ubicacion
        },
        "notas": datos_validados.notas,
        "actualizado_en": datetime.now(timezone.utc)
    }

    if descripcion is not None:
        cambios["descripcion"] = descripcion

    nuevo_object_key = None
    object_key_anterior = documento.get("object_key")

    # Reemplazar archivo si se recibió uno nuevo
    if archivo is not None:
        tipos_permitidos = {
            "image/jpeg": ".jpg",
            "image/png": ".png",
            "image/webp": ".webp",
            "video/mp4": ".mp4",
            "audio/mpeg": ".mp3",
            "audio/mp4": ".m4a",
            "audio/wav": ".wav",
            "application/pdf": ".pdf",
            "model/gltf-binary": ".glb",
            "model/gltf+json": ".gltf",
            "application/zip": ".zip",
            "image/tiff": ".tiff"
        }

        if archivo.content_type not in tipos_permitidos:
            raise HTTPException(
                status_code=400,
                detail="Formato de archivo no permitido"
            )

        tipo = datos_validados.tipo_medio
        mime = archivo.content_type

        if tipo in ["fotografia", "fotografia_dron"]:
            if mime not in [
                "image/jpeg", "image/png", "image/webp"
            ]:
                raise HTTPException(
                    status_code=400,
                    detail="Este tipo de evidencia requiere una imagen"
                )

        if tipo == "video" and not mime.startswith("video/"):
            raise HTTPException(
                status_code=400,
                detail="La evidencia debe ser un video"
            )

        if tipo in ["audio", "entrevista"] and not mime.startswith("audio/"):
            raise HTTPException(
                status_code=400,
                detail="La evidencia debe ser un archivo de audio"
            )

        if tipo in ["documento", "resultado_laboratorio"]:
            if mime != "application/pdf":
                raise HTTPException(
                    status_code=400,
                    detail="Esta evidencia debe estar en formato PDF"
                )

        if tipo == "modelo_3d" and mime not in [
            "model/gltf-binary",
            "model/gltf+json",
            "application/zip"
        ]:
            raise HTTPException(
                status_code=400,
                detail="Formato de modelo 3D no permitido"
            )

        if tipo == "ortomosaico" and mime not in [
            "image/jpeg",
            "image/png",
            "image/tiff",
            "application/zip"
        ]:
            raise HTTPException(
                status_code=400,
                detail="Formato de ortomosaico no permitido"
            )

        archivo.file.seek(0, 2)
        peso_bytes = archivo.file.tell()
        archivo.file.seek(0)

        if peso_bytes == 0 or peso_bytes > 100 * 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="El archivo está vacío o supera los 100 MB"
            )

        extension = tipos_permitidos[mime]
        nombre_guardado = f"{uuid4()}{extension}"

        nuevo_object_key = (
            f"evidencias-fenotipicas/"
            f"{documento['caracterizacion_id']}/"
            f"{nombre_guardado}"
        )

        try:
            subir_archivo(
                archivo.file,
                nuevo_object_key,
                mime
            )

        except Exception:
            raise HTTPException(
                status_code=500,
                detail="No se pudo subir el nuevo archivo"
            )

        cambios.update({
            "nombre_archivo": archivo.filename or nombre_guardado,
            "nombre_guardado": nombre_guardado,
            "formato": mime,
            "peso_kb": round(peso_bytes / 1024, 2),
            "bucket": AWS_BUCKET,
            "object_key": nuevo_object_key
        })

    try:
        evidencias_fenotipicas_collection.update_one(
            {"_id": object_id},
            {"$set": cambios}
        )

    except Exception:
        if nuevo_object_key:
            try:
                eliminar_archivo(nuevo_object_key)
            except Exception:
                pass

        raise HTTPException(
            status_code=500,
            detail="No se pudieron actualizar los metadatos"
        )

    # Eliminar archivo anterior después de actualizar MongoDB
    if nuevo_object_key and object_key_anterior:
        try:
            eliminar_archivo(object_key_anterior)

        except Exception:
            raise HTTPException(
                status_code=500,
                detail=(
                    "La evidencia se actualizó, pero no se pudo "
                    "eliminar el archivo anterior"
                )
            )

    actualizado = evidencias_fenotipicas_collection.find_one(
        {"_id": object_id}
    )

    respuesta = serializar(actualizado)

    if respuesta.get("object_key"):
        try:
            respuesta["url_temporal"] = generar_url_temporal(
                respuesta["object_key"]
            )
        except Exception:
            respuesta["url_temporal"] = None

    return {
        "mensaje": "Evidencia fenotípica actualizada correctamente",
        "evidencia": respuesta
    }

@router.delete(
    "/evidencias-fenotipicas/{mongo_id}",
    tags=["Evidencias Fenotípicas"]
)
def eliminar_evidencia_fenotipica(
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

    documento = evidencias_fenotipicas_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Evidencia fenotípica no encontrada"
        )

    object_key = documento.get("object_key")

    # Primero eliminar archivo de S3/R2
    if object_key:
        try:
            eliminar_archivo(object_key)

        except Exception:
            raise HTTPException(
                status_code=500,
                detail=(
                    "No se pudo eliminar el archivo del almacenamiento. "
                    "El registro se conserva."
                )
            )

    # Después eliminar metadatos de MongoDB
    try:
        resultado = evidencias_fenotipicas_collection.delete_one(
            {"_id": object_id}
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail=(
                "El archivo se eliminó, pero falló la eliminación "
                "de sus metadatos en MongoDB"
            )
        )

    if resultado.deleted_count != 1:
        raise HTTPException(
            status_code=500,
            detail="No se pudo eliminar el registro"
        )

    return {
        "mensaje": "Evidencia fenotípica eliminada correctamente",
        "mongo_id": mongo_id,
        "caracterizacion_id": documento.get("caracterizacion_id"),
        "nombre_archivo": documento.get("nombre_archivo")
    }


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