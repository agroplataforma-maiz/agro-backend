"""
Router: Información fenotípica, agronómica, ambiental y geoespacial
Descripción: Gestiona muestras nutrimentales, caracterizaciones morfológicas
              del maíz, información agronómica y ambiental, levantamientos
              geoespaciales, historial temporal de parcelas, observaciones
              fenológicas y sus archivos multimedia.
              Utiliza PostgreSQL y MongoDB, además de almacenamiento externo
              para los archivos multimedia.

==================== MUESTRAS NUTRIMENTALES ====================

1. MUESTRAS NUTRIMENTALES
   POST    /muestras-nutrimentales  → Registra una muestra nutrimental y sus submuestras.
   GET     /muestras-nutrimentales  → Lista las muestras nutrimentales con sus submuestras.

==================== CARACTERIZACIÓN DEL MAÍZ ====================

2. CARACTERIZACIÓN MORFOLÓGICA
   POST    /caracterizaciones  → Registra una caracterización morfológica del maíz.
   GET     /caracterizaciones  → Lista caracterizaciones con filtros por parcela y germoplasma.
   GET     /caracterizaciones/{mongo_id}  → Consulta una caracterización.
   PATCH   /caracterizaciones/{mongo_id}  → Actualiza una caracterización.
   DELETE  /caracterizaciones/{mongo_id}  → Elimina una caracterización.

==================== INFORMACIÓN AGRONÓMICA ====================

3. ETAPAS FENOLÓGICAS
   GET     /etapas-fenologicas → Lista las etapas fenológicas disponibles.

4. INFORMACIÓN AGRONÓMICA
   POST    /informacion-agronomica             → Registra información agronómica.
   GET     /informacion-agronomica             → Lista registros con filtrospor parcela, variable y ciclo.
   GET     /informacion-agronomica/{mongo_id}  → Consulta un registro agronómico.
   PATCH   /informacion-agronomica/{mongo_id}  → Actualiza un registro agronómico.
   DELETE  /informacion-agronomica/{mongo_id}  → Elimina un registro agronómico.

==================== INFORMACIÓN AMBIENTAL ====================

5. INFORMACIÓN AMBIENTAL
   POST    /informacion-ambiental              → Registra información ambiental de una parcela.
   GET     /informacion-ambiental              → Lista registros con filtros por parcela, fecha y fuente.
   GET     /informacion-ambiental/{mongo_id}   → Consulta un registro ambiental.
   PATCH   /informacion-ambiental/{mongo_id}   → Actualiza un registro ambiental.
   DELETE  /informacion-ambiental/{mongo_id}   → Elimina un registro ambiental.

==================== INFORMACIÓN GEOESPACIAL ====================

6. INFORMACIÓN GEOESPACIAL Y FOTOGRAMÉTRICA
   POST    /informacion-geoespacial            → Registra un levantamiento geoespacial de una parcela.
   GET     /informacion-geoespacial            → Lista levantamientos con filtros por parcela y fecha.
   GET     /informacion-geoespacial/{mongo_id} → Consulta un levantamiento.
   PATCH   /informacion-geoespacial/{mongo_id} → Actualiza un levantamiento.
   DELETE  /informacion-geoespacial/{mongo_id} → Elimina un levantamiento.

==================== HISTORIAL TEMPORAL ====================

7. HISTORIAL TEMPORAL DE PARCELAS
   POST    /historial-temporal                 → Registra un evento en el historial temporal de una parcela.
   GET     /historial-temporal                 → Lista eventos con filtros por parcela, fechas, tipo de evento y módulo de origen.
   GET     /historial-temporal/{mongo_id}      → Consulta un evento del historial.
   PATCH   /historial-temporal/{mongo_id}      → Actualiza un evento del historial.
   DELETE  /historial-temporal/{mongo_id}      → Elimina un evento del historial.

==================== OBSERVACIONES FENOLÓGICAS ====================

8. OBSERVACIONES FENOLÓGICAS
   POST    /observaciones-fenologicas               → Registra una observación fenológica.
   GET     /observaciones-fenologicas               → Lista observaciones con filtros por parcela, germoplasma y etapa.
   GET     /observaciones-fenologicas/con-imagenes  → Lista observaciones incluyendo sus imágenes relacionadas.
   GET     /observaciones-fenologicas/{mongo_id}    → Consulta una observación fenológica.
   PATCH   /observaciones-fenologicas/{mongo_id}    → Actualiza una observación fenológica.
   DELETE  /observaciones-fenologicas/{mongo_id}    → Desactiva una observación fenológica.

==================== MULTIMEDIA FENOLÓGICA ====================

9. MULTIMEDIA DE OBSERVACIONES
   POST    /observaciones-fenologicas/{mongo_id}/multimedia  → Sube imágenes, videos, audios o documentos asociados a una observación fenológica.
   GET     /observaciones-fenologicas/{mongo_id}/multimedia  → Lista los archivos multimedia de una observación.
   GET     /observaciones-fenologicas/{mongo_id}/multimedia/{media_id}  → Consulta un archivo multimedia.
   DELETE  /observaciones-fenologicas/{mongo_id}/multimedia/{media_id}  → Elimina un archivo multimedia de la observación.

==================== ALMACENAMIENTO ====================

- PostgreSQL: Muestras nutrimentales, submuestras y etapas fenológicas.
- MongoDB: Caracterizaciones, información agronómica, ambiental,
           geoespacial, historial temporal, observaciones fenológicas
           y metadatos multimedia.
- Almacenamiento externo: Archivos multimedia mediante servicios S3.

==================== RESUMEN ====================

Total de declaraciones de endpoints: 39
Rutas únicas: 38
Módulos funcionales: 9
Métodos HTTP: GET, POST, PATCH y DELETE

"""
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File, Form

from datetime import datetime, timezone, date
from uuid import UUID, uuid4

from io import BytesIO

from bson import ObjectId
from bson.errors import InvalidId
from pymongo import ReturnDocument

from sqlalchemy.orm import Session
from database import get_db
from database_mongo import caracterizacion_maiz_collection, informacion_agronomica_collection, informacion_ambiental_collection, informacion_geoespacial_collection, historial_temporal_collection, contadores_collection,  multimedia_fenotipica_collection, observaciones_fenologicas_collection, multimedia_observaciones_fenologicas_collection

from core.security import get_usuario_actual

from models.fenotipo import TipoFenotipo, EtapaFenologica, MuestraNutrimental, SubmuestraNutrimental
from models.core import Parcela, Siembra
from models.germoplasma import Germoplasma

from schemas.caracterizacion_maiz import CaracterizacionMaizCreate, CaracterizacionMaizUpdate
from schemas.informacion_agronomica import InformacionAgronomicaCreate, InformacionAgronomicaUpdate, VariableAgronomica
from schemas.informacion_ambiental import InformacionAmbientalCreate, InformacionAmbientalUpdate, FuenteDatosAmbientales
from schemas.informacion_geoespacial import InformacionGeoespacialCreate, InformacionGeoespacialUpdate
from schemas.historial_temporal import HistorialTemporalCreate, HistorialTemporalUpdate, HistorialTemporalRespuesta, TipoEvento, ModuloOrigen
from storage_s3 import subir_archivo, generar_url_temporal, eliminar_archivo

import schemas.fenotipo as schemes
import os

router = APIRouter()

def generar_event_id():
    """Genera identificadores consecutivos para los eventos de parcelas."""
    contador = contadores_collection.find_one_and_update(
        {"_id": "eventos_parcela"},
        {"$inc": {"secuencia": 1}},
        upsert=True,
        return_document=ReturnDocument.AFTER,
    )

    return f"EVT-{contador['secuencia']:05d}"


# ==========================================================
# MUESTRAS NUTRIMENTALES - POSTGRESQL
# ==========================================================

@router.post(
    "/muestras-nutrimentales",
    response_model=schemes.MuestraNutrimentalResponse,
    status_code=201,
    tags=["Muestra Nutrimental"]
)
def crear_muestra_nutrimental(
    muestra: schemes.MuestraNutrimentalCreate,
    db: Session = Depends(get_db)
):
    existente = (
        db.query(MuestraNutrimental)
        .filter(
            MuestraNutrimental.codigo_muestra == muestra.codigo_muestra
        )
        .first()
    )

    if existente:
        raise HTTPException(
            status_code=409,
            detail="El código de muestra ya está registrado"
        )

    try:

        db_muestra = MuestraNutrimental(
            codigo_muestra=muestra.codigo_muestra,
            germoplasma_id=muestra.germoplasma_id,
            parcela_id=muestra.parcela_id,
            comunidad_id=muestra.comunidad_id,
            fecha_colecta=muestra.fecha_colecta,
            peso_muestra_g=muestra.peso_muestra_g,
            condicion_muestra=muestra.condicion_muestra,
            laboratorio=muestra.laboratorio,
            fecha_analisis=muestra.fecha_analisis,
            notas=muestra.notas
        )

        db.add(db_muestra)

        db.flush()

        for submuestra in muestra.submuestras:

            db_submuestra = SubmuestraNutrimental(
                muestra_id=db_muestra.id,
                numero_submuestra=submuestra.numero_submuestra,
                color_mazorca=submuestra.color_mazorca,
                color_olote=submuestra.color_olote,
                largo_cm=submuestra.largo_cm,
                diametro_cm=submuestra.diametro_cm,
                peso_mazorca_g=submuestra.peso_mazorca_g,
                numero_hileras=submuestra.numero_hileras
            )

            db.add(db_submuestra)


        db.commit()

        db.refresh(db_muestra)

        submuestras = (
            db.query(SubmuestraNutrimental)
            .filter(
                SubmuestraNutrimental.muestra_id == db_muestra.id
            )
            .order_by(
                SubmuestraNutrimental.numero_submuestra
            )
            .all()
        )


        return {
            "id": db_muestra.id,
            "codigo_muestra": db_muestra.codigo_muestra,
            "germoplasma_id": db_muestra.germoplasma_id,
            "parcela_id": db_muestra.parcela_id,
            "comunidad_id": db_muestra.comunidad_id,
            "fecha_colecta": db_muestra.fecha_colecta,
            "peso_muestra_g": db_muestra.peso_muestra_g,
            "condicion_muestra": db_muestra.condicion_muestra,
            "laboratorio": db_muestra.laboratorio,
            "fecha_analisis": db_muestra.fecha_analisis,
            "notas": db_muestra.notas,
            "submuestras": submuestras,
            "created_at": db_muestra.created_at,
            "updated_at": db_muestra.updated_at
        }

    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=f"No se pudo registrar la muestra nutrimental: {str(e)}"
        )


@router.get(
    "/muestras-nutrimentales",
    response_model=list[schemes.MuestraNutrimentalResponse],
    tags=["Muestra Nutrimental"]
)
def listar_muestras_nutrimentales(
    db: Session = Depends(get_db)
):
    muestras = (
        db.query(MuestraNutrimental)
        .order_by(MuestraNutrimental.id.desc())
        .all()
    )

    resultados = []

    for muestra in muestras:

        submuestras = (
            db.query(SubmuestraNutrimental)
            .filter(
                SubmuestraNutrimental.muestra_id == muestra.id
            )
            .order_by(
                SubmuestraNutrimental.numero_submuestra
            )
            .all()
        )

        resultados.append({
            "id": muestra.id,
            "codigo_muestra": muestra.codigo_muestra,
            "germoplasma_id": muestra.germoplasma_id,
            "parcela_id": muestra.parcela_id,
            "comunidad_id": muestra.comunidad_id,
            "fecha_colecta": muestra.fecha_colecta,
            "peso_muestra_g": muestra.peso_muestra_g,
            "condicion_muestra": muestra.condicion_muestra,
            "laboratorio": muestra.laboratorio,
            "fecha_analisis": muestra.fecha_analisis,
            "notas": muestra.notas,
            "submuestras": submuestras,
            "created_at": muestra.created_at,
            "updated_at": muestra.updated_at
        })

    return resultados

@router.put(
    "/muestras-nutrimentales/{muestra_id}",
    response_model=schemes.MuestraNutrimentalResponse,
    tags=["Muestra Nutrimental"]
)
def actualizar_muestra_nutrimental(
    muestra_id: int,
    muestra: schemes.MuestraNutrimentalCreate,
    db: Session = Depends(get_db)
):
    db_muestra = (
        db.query(MuestraNutrimental)
        .filter(MuestraNutrimental.id == muestra_id)
        .first()
    )

    if not db_muestra:
        raise HTTPException(
            status_code=404,
            detail="La muestra nutrimental no existe"
        )

    existente = (
        db.query(MuestraNutrimental)
        .filter(
            MuestraNutrimental.codigo_muestra == muestra.codigo_muestra,
            MuestraNutrimental.id != muestra_id
        )
        .first()
    )

    if existente:
        raise HTTPException(
            status_code=409,
            detail="El código de muestra ya está registrado"
        )

    try:
        db_muestra.codigo_muestra = muestra.codigo_muestra
        db_muestra.germoplasma_id = muestra.germoplasma_id
        db_muestra.parcela_id = muestra.parcela_id
        db_muestra.comunidad_id = muestra.comunidad_id
        db_muestra.fecha_colecta = muestra.fecha_colecta
        db_muestra.peso_muestra_g = muestra.peso_muestra_g
        db_muestra.condicion_muestra = muestra.condicion_muestra
        db_muestra.laboratorio = muestra.laboratorio
        db_muestra.fecha_analisis = muestra.fecha_analisis
        db_muestra.notas = muestra.notas

        db.query(SubmuestraNutrimental).filter(
            SubmuestraNutrimental.muestra_id == muestra_id
        ).delete(synchronize_session=False)

        for submuestra in muestra.submuestras:

            db_submuestra = SubmuestraNutrimental(
                muestra_id=muestra_id,
                numero_submuestra=submuestra.numero_submuestra,
                color_mazorca=submuestra.color_mazorca,
                color_olote=submuestra.color_olote,
                largo_cm=submuestra.largo_cm,
                diametro_cm=submuestra.diametro_cm,
                peso_mazorca_g=submuestra.peso_mazorca_g,
                numero_hileras=submuestra.numero_hileras
            )

            db.add(db_submuestra)

        db.commit()
        db.refresh(db_muestra)

        submuestras = (
            db.query(SubmuestraNutrimental)
            .filter(
                SubmuestraNutrimental.muestra_id == muestra_id
            )
            .order_by(
                SubmuestraNutrimental.numero_submuestra
            )
            .all()
        )

        return {
            "id": db_muestra.id,
            "codigo_muestra": db_muestra.codigo_muestra,
            "germoplasma_id": db_muestra.germoplasma_id,
            "parcela_id": db_muestra.parcela_id,
            "comunidad_id": db_muestra.comunidad_id,
            "fecha_colecta": db_muestra.fecha_colecta,
            "peso_muestra_g": db_muestra.peso_muestra_g,
            "condicion_muestra": db_muestra.condicion_muestra,
            "laboratorio": db_muestra.laboratorio,
            "fecha_analisis": db_muestra.fecha_analisis,
            "notas": db_muestra.notas,
            "submuestras": submuestras,
            "created_at": db_muestra.created_at,
            "updated_at": db_muestra.updated_at
        }

    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=f"No se pudo actualizar la muestra nutrimental: {str(e)}"
        )

@router.delete(
    "/muestras-nutrimentales/{muestra_id}",
    tags=["Muestra Nutrimental"]
)
def eliminar_muestra_nutrimental(
    muestra_id: int,
    db: Session = Depends(get_db)
):
    db_muestra = (
        db.query(MuestraNutrimental)
        .filter(MuestraNutrimental.id == muestra_id)
        .first()
    )

    if not db_muestra:
        raise HTTPException(
            status_code=404,
            detail="La muestra nutrimental no existe"
        )

    try:
        db.query(SubmuestraNutrimental).filter(
            SubmuestraNutrimental.muestra_id == muestra_id
        ).delete(synchronize_session=False)

        db.delete(db_muestra)

        db.commit()

        return {
            "mensaje": "Muestra nutrimental eliminada correctamente",
            "id": muestra_id
        }

    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=f"No se pudo eliminar la muestra nutrimental: {str(e)}"
        )

# =================== CATALOGO:TIPO FENOTIPO ===================
# @router.get("/tipo_fenotipo")
# def listar_tipo_fenotipo(
#     limit: int = Query(100, ge=1, le=1000),
#     offset: int = Query(0, ge=0),
#     db: Session = Depends(get_db)
# ):
#     query = db.query(TipoFenotipo)
#     total = query.count()
#     tipos = query.offset(offset).limit(limit).all()
#     return {"count": total, "results": tipos}

# @router.get("/tipo_fenotipo/{fenotipo_id}", response_model=schemes.TipoFenotipo)
# def obtener_tipo_fenotipo(fenotipo_id: int, db: Session = Depends(get_db)):
#     fenotipo = db.query(TipoFenotipo).filter(TipoFenotipo.id == fenotipo_id).first()
#     if not fenotipo:
#         raise HTTPException(status_code=404, detail="Tipo de fenotipo no encontrado")
#     return fenotipo

# @router.post("/tipo_fenotipo", response_model=schemes.TipoFenotipo)
# def crear_tipo_fenotipo(fenotipo: schemes.TipoFenotipoCreate, db: Session = Depends(get_db)):
#     db_fenotipo = TipoFenotipo(**fenotipo.dict())
#     db.add(db_fenotipo)
#     db.commit()
#     db.refresh(db_fenotipo)
#     return db_fenotipo

# @router.put("/tipo_fenotipo/{fenotipo_id}", response_model=schemes.TipoFenotipo)
# def actualizar_tipo_fenotipo(fenotipo_id: int, fenotipo: schemes.TipoFenotipoCreate, db: Session = Depends(get_db)):
#     db_fenotipo = db.query(TipoFenotipo).filter(TipoFenotipo.id == fenotipo_id).first()
#     if not db_fenotipo:
#         raise HTTPException(status_code=404, detail="Tipo de fenotipo no encontrado")
#     for key, value in fenotipo.dict().items():
#         setattr(db_fenotipo, key, value)
#     db.commit()
#     db.refresh(db_fenotipo)
#     return db_fenotipo

# @router.delete("/tipo_fenotipo/{fenotipo_id}")
# def eliminar_tipo_fenotipo(fenotipo_id: int, db: Session = Depends(get_db)):
#     db_fenotipo = db.query(TipoFenotipo).filter(TipoFenotipo.id == fenotipo_id).first()
#     if not db_fenotipo:
#         raise HTTPException(status_code=404, detail="Tipo de fenotipo no encontrado")
#     db.delete(db_fenotipo)
#     db.commit()
#     return {"ok": True}

# # =================== CATALOGO: ETAPA FENOLÓGICA ===================
# @router.get("/etapa_fenologica")
# def listar_etapa_fenologica(
#     limit: int = Query(100, ge=1, le=1000),
#     offset: int = Query(0, ge=0),
#     db: Session = Depends(get_db)
# ):
#     query = db.query(EtapaFenologica)
#     total = query.count()
#     etapas = query.offset(offset).limit(limit).all()
#     return {"count": total, "results": etapas}

# @router.get("/etapa_fenologica/{etapa_id}", response_model=schemes.EtapaFenologica)
# def obtener_etapa_fenologica(etapa_id: int, db: Session = Depends(get_db)):
#     etapa = db.query(EtapaFenologica).filter(EtapaFenologica.id == etapa_id).first()
#     if not etapa:
#         raise HTTPException(status_code=404, detail="Etapa fenológica no encontrada")
#     return etapa

# @router.post("/etapa_fenologica", response_model=schemes.EtapaFenologica)
# def crear_etapa_fenologica(etapa: schemes.EtapaFenologicaCreate, db: Session = Depends(get_db)):
#     db_etapa = EtapaFenologica(**etapa.dict())
#     db.add(db_etapa)
#     db.commit()
#     db.refresh(db_etapa)
#     return db_etapa

# @router.put("/etapa_fenologica/{etapa_id}", response_model=schemes.EtapaFenologica)
# def actualizar_etapa_fenologica(etapa_id: int, etapa: schemes.EtapaFenologicaCreate, db: Session = Depends(get_db)):
#     db_etapa = db.query(EtapaFenologica).filter(EtapaFenologica.id == etapa_id).first()
#     if not db_etapa:
#         raise HTTPException(status_code=404, detail="Etapa fenológica no encontrada")
#     for key, value in etapa.dict().items():
#         setattr(db_etapa, key, value)
#     db.commit()
#     db.refresh(db_etapa)
#     return db_etapa

# @router.delete("/etapa_fenologica/{etapa_id}")
# def eliminar_etapa_fenologica(etapa_id: int, db: Session = Depends(get_db)):
#     db_etapa = db.query(EtapaFenologica).filter(EtapaFenologica.id == etapa_id).first()
#     if not db_etapa:
#         raise HTTPException(status_code=404, detail="Etapa fenológica no encontrada")
#     db.delete(db_etapa)
#     db.commit()
#     return {"ok": True}


# ==========================================================
# CARACTERIZACION MORFOLOGICA DEL MAIZ - MONGODB
# ==========================================================

def serializar_caracterizacion(documento):
    if not documento:
        return None

    documento = dict(documento)
    documento["id"] = str(documento.pop("_id"))

    for campo in ("parcela_id", "germoplasma_id"):
        if campo in documento:
            documento[campo] = str(documento[campo])

    return documento


def obtener_caracterizacion(mongo_id: str):
    try:
        object_id = ObjectId(mongo_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="ID de caracterización inválido",
        )

    documento = caracterizacion_maiz_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Caracterización no encontrada",
        )

    return documento


@router.post(
    "/caracterizaciones",
    status_code=201,
    tags=["Caracterización del maíz"],
)
def crear_caracterizacion_maiz(
    datos: CaracterizacionMaizCreate,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual),
):
    parcela = (
        db.query(Parcela)
        .filter(Parcela.id == datos.parcela_id)
        .first()
    )

    if not parcela:
        raise HTTPException(
            status_code=404,
            detail="La parcela indicada no existe",
        )

    germoplasma = (
        db.query(Germoplasma)
        .filter(Germoplasma.id == datos.germoplasma_id)
        .first()
    )

    if not germoplasma:
        raise HTTPException(
            status_code=404,
            detail="El germoplasma indicado no existe",
        )

    ahora = datetime.now(timezone.utc)

    documento = datos.model_dump(mode="json")
    documento["registrado_por"] = str(usuario["id"])
    documento["creado_en"] = ahora
    documento["actualizado_en"] = ahora

    try:
        resultado = caracterizacion_maiz_collection.insert_one(
            documento
        )

        documento["_id"] = resultado.inserted_id

        return serializar_caracterizacion(documento)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="No se pudo registrar la caracterización",
        )


@router.get(
    "/caracterizaciones",
    tags=["Caracterización del maíz"],
)
def listar_caracterizaciones_maiz(
    parcela_id: UUID | None = None,
    germoplasma_id: UUID | None = None,
    usuario=Depends(get_usuario_actual),
):
    filtros = {}

    if parcela_id is not None:
        filtros["parcela_id"] = str(parcela_id)

    if germoplasma_id is not None:
        filtros["germoplasma_id"] = str(germoplasma_id)

    documentos = caracterizacion_maiz_collection.find(
        filtros
    ).sort("creado_en", -1)

    return [
        serializar_caracterizacion(documento)
        for documento in documentos
    ]


@router.get(
    "/caracterizaciones/{mongo_id}",
    tags=["Caracterización del maíz"],
)
def consultar_caracterizacion_maiz(
    mongo_id: str,
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_caracterizacion(mongo_id)

    return serializar_caracterizacion(documento)


@router.patch(
    "/caracterizaciones/{mongo_id}",
    tags=["Caracterización del maíz"],
)
def actualizar_caracterizacion_maiz(
    mongo_id: str,
    datos: CaracterizacionMaizUpdate,
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_caracterizacion(mongo_id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json",
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron campos para actualizar",
        )

    for grupo in ("planta", "mazorca", "grano"):
        if grupo in cambios and cambios[grupo] is None:
            raise HTTPException(
                status_code=422,
                detail=f"El grupo '{grupo}' no puede ser null",
            )

    cambios["actualizado_en"] = datetime.now(timezone.utc)

    caracterizacion_maiz_collection.update_one(
        {"_id": documento["_id"]},
        {"$set": cambios},
    )

    actualizado = obtener_caracterizacion(mongo_id)

    return serializar_caracterizacion(actualizado)


@router.delete(
    "/caracterizaciones/{mongo_id}",
    tags=["Caracterización del maíz"],
)
def eliminar_caracterizacion_maiz(
    mongo_id: str,
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_caracterizacion(mongo_id)

    caracterizacion_maiz_collection.delete_one(
        {"_id": documento["_id"]}
    )

    return {
        "mensaje": "Caracterización eliminada correctamente",
        "id": mongo_id,
    }

# ==========================================================
# INFORMACION AGRONOMICA - MONGODB
# ==========================================================

def serializar_informacion_agronomica(documento):

    return {
        "id": str(documento["_id"]),
        "parcela_id": documento["parcela_id"],
        "variable": documento["variable"],
        "valor": documento["valor"],
        "unidad": documento.get("unidad"),
        "fecha": documento["fecha"],
        "metodo_medicion": documento["metodo_medicion"],
        "responsable": documento["responsable"],
        "ciclo": documento.get("ciclo"),
        "etapa_fenologica_id": documento.get("etapa_fenologica_id"),
        "registrado_por": documento.get("registrado_por"),
        "creado_en": documento.get("creado_en"),
        "actualizado_en": documento.get("actualizado_en"),
    }


@router.get(
    "/etapas-fenologicas",
    tags=["Información agronómica"]
)
def listar_etapas_fenologicas(
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual),
):
    """
    Devuelve las etapas fenológicas disponibles para seleccionar.
    """
    etapas = (
        db.query(EtapaFenologica)
        .order_by(EtapaFenologica.id.asc())
        .all()
    )

    return [
        {
            "id": etapa.id,
            "codigo": etapa.codigo,
            "nombre": etapa.nombre,
            "descripcion": etapa.descripcion,
        }
        for etapa in etapas
    ]

def obtener_informacion_agronomica(mongo_id: str):
    """Busca un registro por su identificador de MongoDB."""

    try:
        object_id = ObjectId(mongo_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="El identificador de MongoDB no es válido",
        )

    documento = informacion_agronomica_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el registro de información agronómica",
        )

    return documento


def validar_referencias_agronomicas(datos, db: Session):
    """Valida que la parcela y la etapa fenológica existan."""

    parcela = (
        db.query(Parcela)
        .filter(Parcela.id == datos["parcela_id"])
        .first()
    )

    if not parcela:
        raise HTTPException(
            status_code=404,
            detail="La parcela indicada no existe",
        )

    etapa_id = datos.get("etapa_fenologica_id")

    if etapa_id is not None:
        etapa = (
            db.query(EtapaFenologica)
            .filter(EtapaFenologica.id == etapa_id)
            .first()
        )

        if not etapa:
            raise HTTPException(
                status_code=404,
                detail="La etapa fenológica indicada no existe",
            )

    if (
        datos.get("variable") == VariableAgronomica.ETAPA_FENOLOGICA.value
        and etapa_id is None
    ):
        raise HTTPException(
            status_code=422,
            detail="Debes indicar etapa_fenologica_id para esta variable",
        )


@router.post(
    "/informacion-agronomica",
    status_code=201,
    tags=["Información agronómica"],
)
def crear_informacion_agronomica(
    datos: InformacionAgronomicaCreate,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual),
):
    informacion = datos.model_dump(mode="json")

    validar_referencias_agronomicas(informacion, db)

    ahora = datetime.now(timezone.utc)

    informacion["registrado_por"] = str(usuario["id"])
    informacion["creado_en"] = ahora
    informacion["actualizado_en"] = ahora

    resultado = informacion_agronomica_collection.insert_one(
        informacion
    )

    documento = informacion_agronomica_collection.find_one(
        {"_id": resultado.inserted_id}
    )

    return serializar_informacion_agronomica(documento)


@router.get(
    "/informacion-agronomica",
    tags=["Información agronómica"],
)
def listar_informacion_agronomica(
    parcela_id: UUID | None = None,
    variable: VariableAgronomica | None = None,
    ciclo: str | None = None,
    usuario=Depends(get_usuario_actual),
):
    filtros = {}

    if parcela_id is not None:
        filtros["parcela_id"] = str(parcela_id)

    if variable is not None:
        filtros["variable"] = variable.value

    if ciclo is not None:
        filtros["ciclo"] = ciclo

    documentos = informacion_agronomica_collection.find(
        filtros
    ).sort("creado_en", -1)

    return [
        serializar_informacion_agronomica(documento)
        for documento in documentos
    ]


@router.get(
    "/informacion-agronomica/{mongo_id}",
    tags=["Información agronómica"],
)
def consultar_informacion_agronomica(
    mongo_id: str,
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_informacion_agronomica(mongo_id)

    return serializar_informacion_agronomica(documento)


@router.patch(
    "/informacion-agronomica/{mongo_id}",
    tags=["Información agronómica"],
)
def actualizar_informacion_agronomica(
    mongo_id: str,
    datos: InformacionAgronomicaUpdate,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_informacion_agronomica(mongo_id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json",
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron campos para actualizar",
        )

    for campo in ("valor", "fecha", "metodo_medicion", "responsable"):
        if campo in cambios and cambios[campo] is None:
            raise HTTPException(
                status_code=422,
                detail=f"El campo '{campo}' no puede ser null",
            )

    if "etapa_fenologica_id" in cambios:
        etapa_id = cambios["etapa_fenologica_id"]

        if etapa_id is not None:
            etapa = (
                db.query(EtapaFenologica)
                .filter(EtapaFenologica.id == etapa_id)
                .first()
            )

            if not etapa:
                raise HTTPException(
                    status_code=404,
                    detail="La etapa fenológica indicada no existe",
                )

        if (
            documento["variable"] == VariableAgronomica.ETAPA_FENOLOGICA.value
            and etapa_id is None
        ):
            raise HTTPException(
                status_code=422,
                detail="Este registro requiere una etapa fenológica",
            )

    cambios["actualizado_en"] = datetime.now(timezone.utc)

    informacion_agronomica_collection.update_one(
        {"_id": documento["_id"]},
        {"$set": cambios},
    )

    actualizado = obtener_informacion_agronomica(mongo_id)

    return serializar_informacion_agronomica(actualizado)


@router.delete(
    "/informacion-agronomica/{mongo_id}",
    tags=["Información agronómica"],
)
def eliminar_informacion_agronomica(
    mongo_id: str,
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_informacion_agronomica(mongo_id)

    informacion_agronomica_collection.delete_one(
        {"_id": documento["_id"]}
    )

    return {
        "mensaje": "Registro de información agronómica eliminado correctamente",
        "id": mongo_id,
    }


# ==========================================================
# INFORMACION AMBIENTAL - MONGODB
# ==========================================================


def serializar_informacion_ambiental(documento):
    """Convierte un documento ambiental de MongoDB en una respuesta JSON."""

    if not documento:
        return None

    return {
        "id": str(documento["_id"]),
        "parcela_id": documento["parcela_id"],
        "fecha": documento["fecha"],
        "mediciones": documento["mediciones"],
        "fuente_datos": documento.get("fuente_datos", "manual"),
        "identificador_fuente": documento.get("identificador_fuente"),
        "registrado_por": documento.get("registrado_por"),
        "creado_en": documento.get("creado_en"),
        "actualizado_en": documento.get("actualizado_en"),
    }


def obtener_informacion_ambiental(mongo_id: str):
    """Busca un registro ambiental por su identificador de MongoDB."""

    try:
        object_id = ObjectId(mongo_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="El identificador de MongoDB no es válido",
        )

    documento = informacion_ambiental_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el registro de información ambiental",
        )

    return documento


@router.post(
    "/informacion-ambiental",
    status_code=201,
    tags=["Información ambiental"],
)
def crear_informacion_ambiental(
    datos: InformacionAmbientalCreate,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual),
):
    parcela = (
        db.query(Parcela)
        .filter(Parcela.id == datos.parcela_id)
        .first()
    )

    if not parcela:
        raise HTTPException(
            status_code=404,
            detail="La parcela indicada no existe",
        )

    informacion = datos.model_dump(mode="json")

    ahora = datetime.now(timezone.utc)

    informacion["registrado_por"] = str(usuario["id"])
    informacion["creado_en"] = ahora
    informacion["actualizado_en"] = ahora

    try:
        resultado = informacion_ambiental_collection.insert_one(
            informacion
        )

        documento = informacion_ambiental_collection.find_one(
            {"_id": resultado.inserted_id}
        )

        return serializar_informacion_ambiental(documento)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="No se pudo registrar la información ambiental",
        )


@router.get(
    "/informacion-ambiental",
    tags=["Información ambiental"],
)
def listar_informacion_ambiental(
    parcela_id: UUID | None = None,
    fecha: str | None = None,
    fuente_datos: FuenteDatosAmbientales | None = None,
    usuario=Depends(get_usuario_actual),
):
    filtros = {}

    if parcela_id is not None:
        filtros["parcela_id"] = str(parcela_id)

    if fecha is not None:
        try:
            from datetime import date
            fecha_validada = date.fromisoformat(fecha)
            filtros["fecha"] = fecha_validada.isoformat()
        except ValueError:
            raise HTTPException(
                status_code=422,
                detail="La fecha debe tener el formato YYYY-MM-DD",
            )

    if fuente_datos is not None:
        filtros["fuente_datos"] = fuente_datos.value

    documentos = informacion_ambiental_collection.find(
        filtros
    ).sort("creado_en", -1)

    return [
        serializar_informacion_ambiental(documento)
        for documento in documentos
    ]


@router.get(
    "/informacion-ambiental/{mongo_id}",
    tags=["Información ambiental"],
)
def consultar_informacion_ambiental(
    mongo_id: str,
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_informacion_ambiental(mongo_id)

    return serializar_informacion_ambiental(documento)


@router.patch(
    "/informacion-ambiental/{mongo_id}",
    tags=["Información ambiental"],
)
def actualizar_informacion_ambiental(
    mongo_id: str,
    datos: InformacionAmbientalUpdate,
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_informacion_ambiental(mongo_id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json",
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron campos para actualizar",
        )

    if "fecha" in cambios and cambios["fecha"] is None:
        raise HTTPException(
            status_code=422,
            detail="La fecha no puede ser null",
        )

    if "mediciones" in cambios and not cambios["mediciones"]:
        raise HTTPException(
            status_code=422,
            detail="Debes proporcionar al menos una medición",
        )

    fuente_final = cambios.get(
        "fuente_datos",
        documento.get("fuente_datos", "manual"),
    )
    identificador_final = cambios.get(
        "identificador_fuente",
        documento.get("identificador_fuente"),
    )

    if (
        fuente_final == FuenteDatosAmbientales.SENSOR.value
        and not identificador_final
    ):
        raise HTTPException(
            status_code=422,
            detail="Los registros de sensores requieren identificador_fuente",
        )

    cambios["actualizado_en"] = datetime.now(timezone.utc)

    informacion_ambiental_collection.update_one(
        {"_id": documento["_id"]},
        {"$set": cambios},
    )

    actualizado = obtener_informacion_ambiental(mongo_id)

    return serializar_informacion_ambiental(actualizado)


@router.delete(
    "/informacion-ambiental/{mongo_id}",
    tags=["Información ambiental"],
)
def eliminar_informacion_ambiental(
    mongo_id: str,
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_informacion_ambiental(mongo_id)

    informacion_ambiental_collection.delete_one(
        {"_id": documento["_id"]}
    )

    return {
        "mensaje": "Registro de información ambiental eliminado correctamente",
        "id": mongo_id,
    }

# ==========================================================
# INFORMACION GEOESPACIAL Y FOTOGRAMETRICA - MONGODB
# ==========================================================


def serializar_informacion_geoespacial(documento):
    """Convierte un documento geoespacial de MongoDB en una respuesta JSON."""
    if not documento:
        return None

    return {
        "id": str(documento["_id"]),
        "parcela_id": documento["parcela_id"],
        "fecha_levantamiento": documento["fecha_levantamiento"],
        "dron": documento["dron"],
        "altura_vuelo_m": documento.get("altura_vuelo_m"),
        "gsd_cm_px": documento.get("gsd_cm_px"),
        "area_cubierta_ha": documento.get("area_cubierta_ha"),
        "productos": documento.get("productos", {}),
        "registrado_por": documento.get("registrado_por"),
        "creado_en": documento.get("creado_en"),
        "actualizado_en": documento.get("actualizado_en"),
    }


def obtener_informacion_geoespacial(mongo_id: str):
    """Busca un levantamiento geoespacial por su ID de MongoDB."""
    try:
        object_id = ObjectId(mongo_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="El identificador de MongoDB no es válido",
        )

    documento = informacion_geoespacial_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el registro de información geoespacial",
        )

    return documento


@router.post(
    "/informacion-geoespacial",
    status_code=201,
    tags=["Información geoespacial"],
)
def crear_informacion_geoespacial(
    datos: InformacionGeoespacialCreate,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual),
):
    parcela = (
        db.query(Parcela)
        .filter(Parcela.id == datos.parcela_id)
        .first()
    )

    if not parcela:
        raise HTTPException(
            status_code=404,
            detail="La parcela indicada no existe",
        )

    informacion = datos.model_dump(mode="json")

    ahora = datetime.now(timezone.utc)
    informacion["registrado_por"] = str(usuario["id"])
    informacion["creado_en"] = ahora
    informacion["actualizado_en"] = ahora

    try:
        resultado = informacion_geoespacial_collection.insert_one(
            informacion
        )

        documento = informacion_geoespacial_collection.find_one(
            {"_id": resultado.inserted_id}
        )

        return serializar_informacion_geoespacial(documento)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="No se pudo registrar la información geoespacial",
        )


@router.get(
    "/informacion-geoespacial",
    tags=["Información geoespacial"],
)
def listar_informacion_geoespacial(
    parcela_id: UUID | None = None,
    fecha_levantamiento: str | None = None,
    usuario=Depends(get_usuario_actual),
):
    filtros = {}

    if parcela_id is not None:
        filtros["parcela_id"] = str(parcela_id)

    if fecha_levantamiento is not None:
        try:
            from datetime import date

            fecha_validada = date.fromisoformat(fecha_levantamiento)
            filtros["fecha_levantamiento"] = fecha_validada.isoformat()
        except ValueError:
            raise HTTPException(
                status_code=422,
                detail="La fecha debe tener el formato YYYY-MM-DD",
            )

    documentos = informacion_geoespacial_collection.find(
        filtros
    ).sort("creado_en", -1)

    return [
        serializar_informacion_geoespacial(documento)
        for documento in documentos
    ]


@router.get(
    "/informacion-geoespacial/{mongo_id}",
    tags=["Información geoespacial"],
)
def consultar_informacion_geoespacial(
    mongo_id: str,
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_informacion_geoespacial(mongo_id)

    return serializar_informacion_geoespacial(documento)


@router.patch(
    "/informacion-geoespacial/{mongo_id}",
    tags=["Información geoespacial"],
)
def actualizar_informacion_geoespacial(
    mongo_id: str,
    datos: InformacionGeoespacialUpdate,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_informacion_geoespacial(mongo_id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json",
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron campos para actualizar",
        )

    for campo in (
        "fecha_levantamiento",
        "dron",
        "altura_vuelo_m",
        "gsd_cm_px",
        "area_cubierta_ha",
        "productos",
    ):
        if campo in cambios and cambios[campo] is None:
            raise HTTPException(
                status_code=422,
                detail=f"El campo '{campo}' no puede ser null",
            )

    if "dron" in cambios and not cambios["dron"].strip():
        raise HTTPException(
            status_code=422,
            detail="El modelo del dron no puede estar vacío",
        )

    if "parcela_id" in cambios:
        parcela = (
            db.query(Parcela)
            .filter(Parcela.id == UUID(cambios["parcela_id"]))
            .first()
        )

        if not parcela:
            raise HTTPException(
                status_code=404,
                detail="La parcela indicada no existe",
            )

    cambios["actualizado_en"] = datetime.now(timezone.utc)

    informacion_geoespacial_collection.update_one(
        {"_id": documento["_id"]},
        {"$set": cambios},
    )

    actualizado = obtener_informacion_geoespacial(mongo_id)

    return serializar_informacion_geoespacial(actualizado)



@router.delete(
    "/informacion-geoespacial/{mongo_id}",
    tags=["Información geoespacial"],
)
def eliminar_informacion_geoespacial(
    mongo_id: str,
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_informacion_geoespacial(mongo_id)

    informacion_geoespacial_collection.delete_one(
        {"_id": documento["_id"]}
    )

    return {
        "mensaje": "Registro de información geoespacial eliminado correctamente",
        "id": mongo_id,
    }

# ==========================================================
# HISTORIAL TEMPORAL DE PARCELAS - MONGODB
# ==========================================================


def serializar_historial_temporal(documento):
    """Convierte un documento del historial temporal en una respuesta JSON."""
    return {
        "id": str(documento["_id"]),
        "event_id": documento.get("event_id"),
        "parcela_id": documento["parcela_id"],
        "fecha_evento": documento["fecha_evento"],
        "tipo_evento": documento["tipo_evento"],
        "modulo_origen": documento["modulo_origen"],
        "ubicacion": documento.get("ubicacion"),
        "descripcion": documento["descripcion"],
        "evidencias": documento.get("evidencias", []),
        "datos": documento.get("datos", {}),
        "registrado_por": documento.get("registrado_por"),
        "creado_en": documento.get("creado_en"),
        "actualizado_en": documento.get("actualizado_en"),
    }


def obtener_historial_temporal(mongo_id: str):
    """Busca un evento del historial por su identificador de MongoDB."""
    try:
        object_id = ObjectId(mongo_id)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="El identificador del historial no es válido",
        )

    documento = historial_temporal_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="No se encontró el evento del historial temporal",
        )

    return documento


@router.post(
    "/historial-temporal",
    status_code=201,
    tags=["Historial temporal de parcelas"],
)
def crear_historial_temporal(
    datos: HistorialTemporalCreate,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual),
):
    parcela = (
        db.query(Parcela)
        .filter(Parcela.id == datos.parcela_id)
        .first()
    )

    if not parcela:
        raise HTTPException(
            status_code=404,
            detail="La parcela indicada no existe",
        )

    ahora = datetime.now(timezone.utc)

    documento = datos.model_dump(mode="json")
    documento["event_id"] = generar_event_id()
    documento["registrado_por"] = str(usuario["id"])
    documento["creado_en"] = ahora
    documento["actualizado_en"] = ahora

    resultado = historial_temporal_collection.insert_one(documento)

    documento["_id"] = resultado.inserted_id

    return serializar_historial_temporal(documento)


@router.get(
    "/historial-temporal",
    tags=["Historial temporal de parcelas"],
)
def listar_historial_temporal(
    parcela_id: UUID,
    fecha_desde: date | None = None,
    fecha_hasta: date | None = None,
    tipo_evento: TipoEvento | None = None,
    modulo_origen: ModuloOrigen | None = None,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual),
):
    parcela = (
        db.query(Parcela)
        .filter(Parcela.id == parcela_id)
        .first()
    )

    if not parcela:
        raise HTTPException(
            status_code=404,
            detail="La parcela indicada no existe",
        )

    if fecha_desde and fecha_hasta and fecha_desde > fecha_hasta:
        raise HTTPException(
            status_code=422,
            detail="La fecha inicial no puede ser posterior a la fecha final",
        )

    filtros = {
        "parcela_id": str(parcela_id),
    }

    if fecha_desde or fecha_hasta:
        filtro_fecha = {}

        if fecha_desde:
            filtro_fecha["$gte"] = fecha_desde.isoformat()

        if fecha_hasta:
            filtro_fecha["$lte"] = fecha_hasta.isoformat()

        filtros["fecha_evento"] = filtro_fecha

    if tipo_evento:
        filtros["tipo_evento"] = tipo_evento.value

    if modulo_origen:
        filtros["modulo_origen"] = modulo_origen.value

    documentos = historial_temporal_collection.find(
        filtros
    ).sort(
        [("fecha_evento", 1), ("creado_en", 1)]
    )

    return [
        serializar_historial_temporal(documento)
        for documento in documentos
    ]


@router.get(
    "/historial-temporal/{mongo_id}",
    tags=["Historial temporal de parcelas"],
)
def consultar_historial_temporal(
    mongo_id: str,
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_historial_temporal(mongo_id)

    return serializar_historial_temporal(documento)


@router.patch(
    "/historial-temporal/{mongo_id}",
    tags=["Historial temporal de parcelas"],
)
def actualizar_historial_temporal(
    mongo_id: str,
    datos: HistorialTemporalUpdate,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_historial_temporal(mongo_id)

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json",
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron campos para actualizar",
        )

    if "parcela_id" in cambios:
        parcela = (
            db.query(Parcela)
            .filter(Parcela.id == UUID(cambios["parcela_id"]))
            .first()
        )

        if not parcela:
            raise HTTPException(
                status_code=404,
                detail="La parcela indicada no existe",
            )

    cambios["actualizado_en"] = datetime.now(timezone.utc)

    historial_temporal_collection.update_one(
        {"_id": documento["_id"]},
        {"$set": cambios},
    )

    actualizado = obtener_historial_temporal(mongo_id)

    return serializar_historial_temporal(actualizado)



@router.delete(
    "/historial-temporal/{mongo_id}",
    tags=["Historial temporal de parcelas"],
)
def eliminar_historial_temporal(
    mongo_id: str,
    usuario=Depends(get_usuario_actual),
):
    documento = obtener_historial_temporal(mongo_id)

    historial_temporal_collection.delete_one(
        {"_id": documento["_id"]}
    )

    return {
        "mensaje": "Evento del historial temporal eliminado correctamente",
        "id": mongo_id,
    }


# ==========================================================
# OBSERVACIONES FENOLOGICAS - MONGODB
# ==========================================================

def serializar_observacion_fenologica(documento):
    if not documento:
        return None

    return {
        "id": str(documento["_id"]),
        "parcela_id": documento["parcela_id"],
        "germoplasma_id": documento["germoplasma_id"],
        "etapa_fenologica_id": documento.get("etapa_fenologica_id"),
        "parte_planta": documento.get("parte_planta"),
        "severidad": documento.get("severidad"),
        "diagnostico": documento.get("diagnostico"),
        "notas": documento.get("notas"),
        "capturista_id": documento.get("capturista_id"),
        "fotografias": [
            {
                **foto,
                "url": (
                    generar_url_temporal(foto["object_key"])
                    if foto.get("object_key")
                    else foto.get("url")
                )
            }
            for foto in documento.get("fotografias", [])
            if isinstance(foto, dict)
        ],
        "fecha_observacion": documento.get("fecha_observacion"),
        "estado": documento.get("estado", "activo"),
        "creado_en": documento.get("creado_en"),
        "actualizado_en": documento.get("actualizado_en")
    }

def obtener_observacion_fenologica(mongo_id: str):

    try:
        object_id = ObjectId(mongo_id)

    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="ID de observación fenológica inválido"
        )

    documento = observaciones_fenologicas_collection.find_one(
        {"_id": object_id}
    )

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Observación fenológica no encontrada"
        )

    return documento


def validar_etapa_fenologica(etapa_id, db):

    if etapa_id is None:
        return

    etapa = (
        db.query(EtapaFenologica)
        .filter(EtapaFenologica.id == etapa_id)
        .first()
    )

    if not etapa:
        raise HTTPException(
            status_code=404,
            detail="La etapa fenológica indicada no existe"
        )

@router.get(
    "/etapas-fenologicas",
    tags=["Información agronómica"]
)
def listar_etapas_fenologicas(
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual),
):
    """
    Devuelve las etapas fenológicas disponibles para seleccionar.
    """
    etapas = (
        db.query(EtapaFenologica)
        .order_by(EtapaFenologica.id.asc())
        .all()
    )

    return [
        {
            "id": etapa.id,
            "codigo": etapa.codigo,
            "nombre": etapa.nombre,
            "descripcion": etapa.descripcion,
        }
        for etapa in etapas
    ]

@router.post(
    "/observaciones-fenologicas",
    status_code=201,
    tags=["Observaciones fenológicas"]
)
def crear_observacion_fenologica(
    datos: schemes.ObservacionFenologicaCreate,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual)
):
    parcela = db.query(Parcela).filter(
        Parcela.id == datos.parcela_id
    ).first()

    if not parcela:
        raise HTTPException(
            status_code=404,
            detail="La parcela indicada no existe"
        )

    germoplasma = db.query(Germoplasma).filter(
        Germoplasma.id == datos.germoplasma_id
    ).first()

    if not germoplasma:
        raise HTTPException(
            status_code=404,
            detail="El germoplasma indicado no existe"
        )

    validar_etapa_fenologica(datos.etapa_fenologica_id, db)

    ahora = datetime.now(timezone.utc)

    documento = datos.model_dump(mode="json")

    documento["capturista_id"] = str(usuario["id"])
    documento["fecha_observacion"] = ahora
    documento["estado"] = "activo"
    documento["creado_en"] = ahora
    documento["actualizado_en"] = ahora

    try:
        resultado = observaciones_fenologicas_collection.insert_one(
            documento
        )

        documento["_id"] = resultado.inserted_id

        return serializar_observacion_fenologica(documento)

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="No se pudo registrar la observación fenológica"
        )

@router.get(
    "/observaciones-fenologicas",
    tags=["Observaciones fenológicas"]
)

def listar_observaciones_fenologicas(
    parcela_id: UUID | None = None,
    germoplasma_id: UUID | None = None,
    etapa_fenologica_id: int | None = None,
    usuario=Depends(get_usuario_actual)
):
    filtros = {"estado": "activo"}

    if parcela_id is not None:
        filtros["parcela_id"] = str(parcela_id)

    if germoplasma_id is not None:
        filtros["germoplasma_id"] = str(germoplasma_id)

    if etapa_fenologica_id is not None:
        filtros["etapa_fenologica_id"] = etapa_fenologica_id

    documentos = observaciones_fenologicas_collection.find(
        filtros
    ).sort("fecha_observacion", -1)

    return [
        serializar_observacion_fenologica(documento)
        for documento in documentos
    ]

@router.get(
    "/observaciones-fenologicas/con-imagenes",
    tags=["Observaciones fenológicas"]
)
def listar_observaciones_con_imagenes(
    parcela_id: UUID | None = None,
    germoplasma_id: UUID | None = None,
    etapa_fenologica_id: int | None = None,
    usuario=Depends(get_usuario_actual)
):
    filtros = {
        "estado": "activo"
    }

    if parcela_id is not None:
        filtros["parcela_id"] = str(parcela_id)

    if germoplasma_id is not None:
        filtros["germoplasma_id"] = str(germoplasma_id)

    if etapa_fenologica_id is not None:
        filtros["etapa_fenologica_id"] = etapa_fenologica_id

    observaciones = observaciones_fenologicas_collection.find(
        filtros
    ).sort("fecha_observacion", -1)

    resultado = []

    for observacion in observaciones:

        # Obtener las imágenes relacionadas con la observación
        imagenes = multimedia_observaciones_fenologicas_collection.find({
            "observacion_fenologica_id": observacion["_id"],
            "tipo_medio": "imagen"
        }).sort("creado_en", -1)

        datos_observacion = serializar_observacion_fenologica(
            observacion
        )

        # Agregar las imágenes de la colección multimedia
        datos_observacion["imagenes"] = [
            serializar_multimedia_observacion(imagen)
            for imagen in imagenes
        ]

        resultado.append(datos_observacion)

    return resultado

@router.get(
    "/observaciones-fenologicas/{mongo_id}",
    tags=["Observaciones fenológicas"]
)
def consultar_observacion_fenologica(
    mongo_id: str,
    usuario=Depends(get_usuario_actual)
):

    documento = obtener_observacion_fenologica(mongo_id)

    return serializar_observacion_fenologica(documento)

@router.patch(
    "/observaciones-fenologicas/{mongo_id}",
    tags=["Observaciones fenológicas"]
)
def actualizar_observacion_fenologica(
    mongo_id: str,
    datos: schemes.ObservacionFenologicaUpdate,
    db: Session = Depends(get_db),
    usuario=Depends(get_usuario_actual)
):

    documento = obtener_observacion_fenologica(mongo_id)

    if documento.get("estado") != "activo":
        raise HTTPException(
            status_code=409,
            detail="No se puede modificar una observación inactiva"
        )

    cambios = datos.model_dump(
        exclude_unset=True,
        mode="json"
    )

    if not cambios:
        raise HTTPException(
            status_code=400,
            detail="No se proporcionaron campos para actualizar"
        )

    if "etapa_fenologica_id" in cambios:
        validar_etapa_fenologica(
            cambios["etapa_fenologica_id"],
            db
        )

    if "estado" in cambios:
        if cambios["estado"] not in ("activo", "inactivo"):
            raise HTTPException(
                status_code=422,
                detail="El estado debe ser activo o inactivo"
            )

    cambios["actualizado_en"] = datetime.now(timezone.utc)

    observaciones_fenologicas_collection.update_one(
        {"_id": documento["_id"]},
        {"$set": cambios}
    )

    actualizado = obtener_observacion_fenologica(mongo_id)

    return serializar_observacion_fenologica(actualizado)


@router.delete(
    "/observaciones-fenologicas/{mongo_id}",
    tags=["Observaciones fenológicas"]
)
def eliminar_observacion_fenologica(
    mongo_id: str,
    usuario=Depends(get_usuario_actual)
):

    documento = obtener_observacion_fenologica(mongo_id)

    if documento.get("estado") != "activo":
        raise HTTPException(
            status_code=409,
            detail="La observación ya se encuentra inactiva"
        )

    observaciones_fenologicas_collection.update_one(
        {"_id": documento["_id"]},
        {
            "$set": {
                "estado": "inactivo",
                "actualizado_en": datetime.now(timezone.utc)
            }
        }
    )

    return {
        "mensaje": "Observación fenológica desactivada correctamente",
        "id": mongo_id
    }

# ==========================================================
# MULTIMEDIA PARA OBSERVACIONES FENOLOGICAS - MONGODB
# ==========================================================

SECCIONES_FENOTIPICAS = {
    "planta",
    "mazorca",
    "grano",
    "general"
}

TIPOS_MEDIO_FENOTIPICOS = {
    "imagen",
    "video",
    "audio",
    "documento"
}

MIME_PERMITIDOS_FENOTIPICOS = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/heic",
    "video/mp4",
    "video/quicktime",
    "audio/mpeg",
    "audio/wav",
    "audio/mp4",
    "application/pdf"
}

TAMANO_MAXIMO_MULTIMEDIA = 50 * 1024 * 1024


def obtener_observacion_multimedia(mongo_id: str):

    try:
        object_id = ObjectId(mongo_id)

    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="ID de observación fenológica inválido"
        )

    observacion = observaciones_fenologicas_collection.find_one(
        {"_id": object_id}
    )

    if not observacion:
        raise HTTPException(
            status_code=404,
            detail="Observación fenológica no encontrada"
        )

    if observacion.get("estado") != "activo":
        raise HTTPException(
            status_code=409,
            detail="La observación fenológica está inactiva"
        )

    return observacion


def serializar_multimedia_observacion(documento):

    return {
        "id": str(documento["_id"]),
        "observacion_fenologica_id": str(
            documento["observacion_fenologica_id"]
        ),
        "parcela_id": documento.get("parcela_id"),
        "germoplasma_id": documento.get("germoplasma_id"),
        "seccion": documento["seccion"],
        "subtipo": documento.get("subtipo"),
        "tipo_medio": documento["tipo_medio"],
        "nombre_archivo": documento["nombre_archivo"],
        "extension": documento["extension"],
        "mime_type": documento["mime_type"],
        "tamano_bytes": documento["tamano_bytes"],
        "descripcion": documento.get("descripcion"),
        "fecha_captura": documento.get("fecha_captura"),
        "registrado_por": documento["registrado_por"],
        "url": generar_url_temporal(documento["storage_key"]),
        "creado_en": documento["creado_en"]
    }


@router.post(
    "/observaciones-fenologicas/{mongo_id}/multimedia",
    status_code=201,
    tags=["Observaciones fenológicas"]
)
def subir_multimedia_observacion(
    mongo_id: str,
    seccion: str = Form(...),
    tipo_medio: str = Form(...),
    subtipo: str | None = Form(None),
    descripcion: str | None = Form(None),
    fecha_captura: datetime | None = Form(None),
    archivo: UploadFile = File(...),
    usuario=Depends(get_usuario_actual)
):

    observacion = obtener_observacion_multimedia(mongo_id)

    seccion = seccion.lower().strip()

    if seccion not in SECCIONES_FENOTIPICAS:
        raise HTTPException(
            status_code=422,
            detail="Sección no válida: planta, mazorca, grano o general"
        )

    tipo_medio = tipo_medio.lower().strip()

    if tipo_medio not in TIPOS_MEDIO_FENOTIPICOS:
        raise HTTPException(
            status_code=422,
            detail="Tipo de medio no válido"
        )

    if not archivo.filename:
        raise HTTPException(
            status_code=422,
            detail="Debes seleccionar un archivo"
        )

    mime_type = archivo.content_type or ""

    if mime_type not in MIME_PERMITIDOS_FENOTIPICOS:
        raise HTTPException(
            status_code=415,
            detail="Formato de archivo no permitido"
        )

    contenido = archivo.file.read(
        TAMANO_MAXIMO_MULTIMEDIA + 1
    )

    if not contenido:
        raise HTTPException(
            status_code=422,
            detail="El archivo está vacío"
        )

    if len(contenido) > TAMANO_MAXIMO_MULTIMEDIA:
        raise HTTPException(
            status_code=413,
            detail="El archivo supera el límite de 50 MB"
        )

    extension = os.path.splitext(
        archivo.filename
    )[1].lower()

    nombre_unico = f"{uuid4().hex}{extension}"

    storage_key = (
        f"observaciones_fenologicas/"
        f"{mongo_id}/"
        f"{seccion}/"
        f"{nombre_unico}"
    )

    try:
        subir_archivo(
            archivo=BytesIO(contenido),
            object_key=storage_key,
            content_type=mime_type
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="No se pudo subir el archivo al almacenamiento"
        )

    ahora = datetime.now(timezone.utc)

    documento = {
        "observacion_fenologica_id": observacion["_id"],
        "parcela_id": observacion["parcela_id"],
        "germoplasma_id": observacion["germoplasma_id"],

        "seccion": seccion,
        "subtipo": subtipo,
        "tipo_medio": tipo_medio,

        "nombre_archivo": archivo.filename,
        "nombre_unico": nombre_unico,
        "extension": extension,
        "mime_type": mime_type,
        "tamano_bytes": len(contenido),

        "storage_key": storage_key,

        "descripcion": descripcion,
        "fecha_captura": fecha_captura,

        "registrado_por": str(usuario["id"]),

        "creado_en": ahora,
        "actualizado_en": ahora
    }

    try:
        resultado = multimedia_observaciones_fenologicas_collection.insert_one(
            documento
        )

        documento["_id"] = resultado.inserted_id

        return serializar_multimedia_observacion(documento)

    except Exception:
        try:
            eliminar_archivo(storage_key)
        except Exception:
            pass

        raise HTTPException(
            status_code=500,
            detail="No se pudieron registrar los metadatos multimedia"
        )

    finally:
        archivo.file.close()


@router.get(
    "/observaciones-fenologicas/{mongo_id}/multimedia",
    tags=["Observaciones fenológicas"]
)
def listar_multimedia_observacion(
    mongo_id: str,
    seccion: str | None = None,
    usuario=Depends(get_usuario_actual)
):

    observacion = obtener_observacion_multimedia(mongo_id)

    filtros = {
        "observacion_fenologica_id": observacion["_id"]
    }

    if seccion:
        seccion = seccion.lower().strip()

        if seccion not in SECCIONES_FENOTIPICAS:
            raise HTTPException(
                status_code=422,
                detail="Sección no válida"
            )

        filtros["seccion"] = seccion

    documentos = multimedia_observaciones_fenologicas_collection.find(
        filtros
    ).sort("creado_en", -1)

    return [
        serializar_multimedia_observacion(documento)
        for documento in documentos
    ]


@router.get(
    "/observaciones-fenologicas/{mongo_id}/multimedia/{media_id}",
    tags=["Observaciones fenológicas"]
)
def consultar_multimedia_observacion(
    mongo_id: str,
    media_id: str,
    usuario=Depends(get_usuario_actual)
):

    observacion = obtener_observacion_multimedia(mongo_id)

    try:
        media_object_id = ObjectId(media_id)

    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="ID multimedia inválido"
        )

    documento = multimedia_observaciones_fenologicas_collection.find_one({
        "_id": media_object_id,
        "observacion_fenologica_id": observacion["_id"]
    })

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Archivo multimedia no encontrado"
        )

    return serializar_multimedia_observacion(documento)


@router.delete(
    "/observaciones-fenologicas/{mongo_id}/multimedia/{media_id}",
    tags=["Observaciones fenológicas"]
)
def eliminar_multimedia_observacion(
    mongo_id: str,
    media_id: str,
    usuario=Depends(get_usuario_actual)
):

    observacion = obtener_observacion_multimedia(mongo_id)

    try:
        media_object_id = ObjectId(media_id)

    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="ID multimedia inválido"
        )

    documento = multimedia_observaciones_fenologicas_collection.find_one({
        "_id": media_object_id,
        "observacion_fenologica_id": observacion["_id"]
    })

    if not documento:
        raise HTTPException(
            status_code=404,
            detail="Archivo multimedia no encontrado"
        )

    try:
        eliminar_archivo(documento["storage_key"])

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="No se pudo eliminar el archivo del almacenamiento"
        )

    multimedia_observaciones_fenologicas_collection.delete_one({
        "_id": media_object_id
    })

    return {
        "mensaje": "Archivo multimedia eliminado correctamente",
        "id": media_id
    }