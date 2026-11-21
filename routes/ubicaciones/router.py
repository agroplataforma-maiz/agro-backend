"""
Router: Ubicaciones geoespaciales
Descripción:
    Gestiona el registro, consulta, actualización y eliminación de ubicaciones
    geográficas dentro de la Agroplataforma. Utiliza PostgreSQL/PostGIS para
    generar y almacenar geometrías de tipo POINT con SRID 4326, a partir de
    coordenadas de latitud y longitud.

==================== UBICACIONES ====================

1. GESTIÓN DE UBICACIONES

   POST    /                       → Registra una ubicación con sus datos
                                     descriptivos, coordenadas y geometría.
   GET     /                       → Lista todas las ubicaciones ordenadas
                                     por fecha de creación.
   GET     /{ubicacion_id}          → Obtiene una ubicación por su identificador.
   PATCH   /{ubicacion_id}          → Actualiza parcialmente los datos de una
                                     ubicación y su geometría si cambian
                                     las coordenadas.
   DELETE  /{ubicacion_id}          → Elimina una ubicación, siempre que no
                                     esté siendo utilizada por otros registros.

==================== FUNCIONAMIENTO ====================

- Base de datos: PostgreSQL.
- Extensión geoespacial: PostGIS.
- Tabla principal: core.ubicacion.
- Modelo ORM: models.core.Ubicacion.
- Esquemas: schemas.geoespacial.
- Tipo de geometría: POINT.
- Sistema de referencia espacial: SRID 4326.
- Generación de geometría mediante ST_MakePoint().
- Conversión de geometría a texto mediante ST_AsText().
- Actualización de geometría cuando cambian las coordenadas.

==================== RESUMEN ====================

Total de endpoints: 5
Rutas GET:          2
Rutas POST:         1
Rutas PATCH:        1
Rutas DELETE:       1

Total de rutas únicas: 5
Duplicados:            0

Operaciones:
- Registro de ubicaciones.
- Consulta general de ubicaciones.
- Consulta individual por identificador.
- Actualización parcial de información y coordenadas.
- Eliminación de ubicaciones.

==================== OBSERVACIONES ====================

- El listado general utiliza SQL directo y devuelve la geometría en formato WKT.
- La creación genera la geometría a partir de longitud y latitud.
- La actualización recalcula la geometría cuando cambia cualquiera de las
  coordenadas.
- La eliminación es física; si existen registros relacionados, la operación
  puede fallar por restricciones de integridad referencial.
- Las rutas no muestran dependencias de autenticación o autorización.
- Se recomienda validar que latitud y longitud estén dentro de sus rangos
  geográficos permitidos.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import text
from sqlalchemy.orm import Session

from database import get_db
from models.core import Ubicacion
from schemas.geoespacial import UbicacionCreate, UbicacionRespuesta


router = APIRouter()

# CREAR UBICACION

@router.post(
    "",
    response_model=UbicacionRespuesta,
    status_code=status.HTTP_201_CREATED
)
def crear_ubicacion(
    datos: UbicacionCreate,
    db: Session = Depends(get_db)
):

    try:
        geom = db.execute(
            text(
                """
                SELECT ST_SetSRID(
                    ST_MakePoint(:longitud, :latitud),
                    4326
                )
                """
            ),
            {
                "longitud": datos.longitud,
                "latitud": datos.latitud
            }
        ).scalar()

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo crear la geometría de ubicación"
        )

    if geom is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Coordenadas inválidas"
        )

    ubicacion = Ubicacion(
        nombre=datos.nombre,
        tipo_ubicacion=datos.tipo_ubicacion,
        descripcion=datos.descripcion,
        latitud=datos.latitud,
        longitud=datos.longitud,
        altitud_m=datos.altitud_m,
        altitud_fuente=datos.altitud_fuente,
        precision_gps=datos.precision_gps,
        municipio_id=datos.municipio_id,
        sistema_referencia=datos.sistema_referencia,
        fuente_captura_id=datos.fuente_captura_id,
        tags=datos.tags,
        geom=geom,
    )

    try:
        db.add(ubicacion)
        db.commit()
        db.refresh(ubicacion)

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo registrar la ubicación"
        )

    return ubicacion


# LISTAR UBICACIONES

@router.get("")
def listar_ubicaciones(
    db: Session = Depends(get_db)
):
    ubicaciones = db.execute(
        text("""
            SELECT
                id,
                nombre,
                tipo_ubicacion,
                descripcion,
                latitud,
                longitud,
                altitud_m,
                altitud_fuente,
                precision_gps,
                municipio_id,
                sistema_referencia,
                fuente_captura_id,
                tags,
                activo,
                creado_en,
                actualizado_en,
                ST_AsText(geom) AS geom
            FROM core.ubicacion
            ORDER BY creado_en DESC
        """)
    ).mappings().all()

    return {
        "count": len(ubicaciones),
        "results": [dict(ubicacion) for ubicacion in ubicaciones]
    }


# OBTENER UBICACION

@router.get(
    "/{ubicacion_id}",
    response_model=UbicacionRespuesta
)
def obtener_ubicacion(
    ubicacion_id,
    db: Session = Depends(get_db)
):

    ubicacion = (
        db.query(Ubicacion)
        .filter(Ubicacion.id == ubicacion_id)
        .first()
    )

    if not ubicacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ubicación no encontrada"
        )

    return ubicacion

# ACTUALIZAR UBICACION

@router.patch(
    "/{ubicacion_id}",
    response_model=UbicacionRespuesta,
    status_code=status.HTTP_200_OK
)
def actualizar_ubicacion(
    ubicacion_id,
    datos: dict,
    db: Session = Depends(get_db)
):

    ubicacion = (
        db.query(Ubicacion)
        .filter(Ubicacion.id == ubicacion_id)
        .first()
    )

    if not ubicacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ubicación no encontrada"
        )

    campos_permitidos = {
        "nombre",
        "tipo_ubicacion",
        "descripcion",
        "latitud",
        "longitud",
        "altitud_m",
        "altitud_fuente",
        "precision_gps",
        "municipio_id",
        "sistema_referencia",
        "fuente_captura_id",
        "tags"
    }

    cambios = {
        campo: valor
        for campo, valor in datos.items()
        if campo in campos_permitidos
    }

    if not cambios:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se proporcionaron campos válidos para actualizar"
        )

    try:

        for campo, valor in cambios.items():
            setattr(ubicacion, campo, valor)

        # Actualizar geometría si cambia alguna coordenada
        if "latitud" in cambios or "longitud" in cambios:

            db.execute(
                text("""
                    UPDATE core.ubicacion
                    SET geom = ST_SetSRID(
                        ST_MakePoint(longitud, latitud),
                        4326
                    )
                    WHERE id = :ubicacion_id
                """),
                {"ubicacion_id": ubicacion_id}
            )

        db.commit()
        db.refresh(ubicacion)

    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No se pudo actualizar la ubicación: {str(e)}"
        )

    return ubicacion
    
# ELIMINAR UBICACION

@router.delete(
    "/{ubicacion_id}",
    status_code=status.HTTP_200_OK
)
def eliminar_ubicacion(
    ubicacion_id,
    db: Session = Depends(get_db)
):

    ubicacion = (
        db.query(Ubicacion)
        .filter(Ubicacion.id == ubicacion_id)
        .first()
    )

    if not ubicacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Ubicación no encontrada"
        )

    try:
        db.delete(ubicacion)
        db.commit()

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se puede eliminar la ubicación porque está siendo utilizada"
        )

    return {
        "ok": True,
        "mensaje": "Ubicación eliminada correctamente"
    }