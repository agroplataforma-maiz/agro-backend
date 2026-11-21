"""
Router: Organizaciones, Comunidades y API Keys
Descripción: Gestión de organizaciones, comunidades y claves de acceso
             a la API de Agroplataforma.

==================== ORGANIZACIONES ====================

1. INVESTIGADORES Y PROPIETARIOS
   GET     /organizaciones/investigadores-disponibles  → Listar investigadores disponibles para crear organizaciones.
   GET     /organizaciones/propietarios  → Listar organizaciones con sus respectivos propietarios.

2. GESTIÓN DE ORGANIZACIONES
   POST    /organizaciones  → Registrar una nueva organización.
   GET     /organizaciones  → Listar organizaciones activas.
   DELETE  /organizaciones/{organizacion_id}  → Desactivar una organización y sus membresías activas.

3. MIEMBROS DE ORGANIZACIONES
   POST    /organizaciones/{organizacion_id}/miembros  → Agregar un usuario como miembro de una organización.
   GET     /organizaciones/{organizacion_id}/miembros  → Listar los miembros activos de una organización.
   DELETE  /organizaciones/{organizacion_id}/miembros/{usuario_id}  → Desactivar la membresía de un usuario.

==================== COMUNIDADES ====================

1. CATÁLOGOS Y CONSULTAS
   GET     /comunidades/municipios  → Listar municipios disponibles.
   GET     /comunidades/tipos  → Consultar los tipos de comunidad disponibles.

2. GESTIÓN DE COMUNIDADES
   GET     /comunidades  → Listar comunidades registradas.
   GET     /comunidades/{comunidad_id}  → Consultar una comunidad por su identificador.
   POST    /comunidades  → Registrar una nueva comunidad.
   PUT     /comunidades/{comunidad_id}  → Actualizar la información de una comunidad.
   DELETE  /comunidades/{comunidad_id}  → Eliminar una comunidad.

==================== API KEYS ====================

1. GESTIÓN DE CLAVES DE ACCESO
   POST    /api-keys  → Generar y registrar una nueva API Key.
   GET     /api-keys  → Listar las API Keys del usuario autenticado.
   PATCH   /api-keys/{api_key_id}/desactivar  → Desactivar una API Key.
   PATCH   /api-keys/{api_key_id}/activar  → Activar nuevamente una API Key.

==================== RESUMEN ====================

Total de módulos: 3
Total de operaciones declaradas: 22

Módulos:
- Organizaciones.
- Comunidades.
- API Keys.

"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from uuid import UUID

from database import get_db

from models.core import Organizacion, OrganizacionMiembro, Comunidad
from models.sistema import Usuario, ApiKey
from models.territorio import Municipio

from schemas.core import OrganizacionCrear, OrganizacionRespuesta, OrganizacionMiembroCrear, OrganizacionMiembroRespuesta, OrganizacionPropietarioRespuesta, InvestigadorDisponibleRespuesta, ComunidadCrear, ComunidadRespuesta, ApiKeyCrear
from schemas.usuarios import Rol

from core.security import requiere_rol, get_usuario_actual

from pydantic import BaseModel, Field
import schemas.core as core_schemas
import hashlib
import secrets


router = APIRouter()

solo_admin = requiere_rol(Rol.administrador)

#===============================================
# ORGANIZACIONES
#===============================================

@router.get(
    "/organizaciones/investigadores-disponibles",
    response_model=list[InvestigadorDisponibleRespuesta],
    tags=["Organizaciones"],
    dependencies=[Depends(solo_admin)]
)
def listar_investigadores_disponibles(
    db: Session = Depends(get_db)
):
    investigadores = (
        db.query(Usuario)
        .filter(
            Usuario.rol == Rol.investigador,
            Usuario.activo.is_(True),

            ~db.query(Organizacion)
            .filter(
                Organizacion.propietario_id == Usuario.id,
                Organizacion.activo.is_(True)
            )
            .exists(),

            ~db.query(OrganizacionMiembro)
            .filter(
                OrganizacionMiembro.usuario_id == Usuario.id,
                OrganizacionMiembro.activo.is_(True)
            )
            .exists()
        )
        .order_by(Usuario.nombre_completo)
        .all()
    )

    return investigadores

@router.get(
    "/organizaciones/propietarios",
    response_model=list[OrganizacionPropietarioRespuesta],
    tags=["Organizaciones"]
)
def listar_propietarios_organizaciones(
    db: Session = Depends(get_db)
):
    resultados = (
        db.query(
            Organizacion.id.label("organizacion_id"),
            Organizacion.nombre.label("organizacion_nombre"),
            Usuario.id.label("propietario_id"),
            Usuario.nombre_completo.label("propietario_nombre"),
            Usuario.email.label("propietario_email")
        )
        .join(
            Usuario,
            Usuario.id == Organizacion.propietario_id
        )
        .filter(
            Organizacion.activo.is_(True),
            Usuario.activo.is_(True)
        )
        .order_by(Organizacion.nombre)
        .all()
    )

    return resultados

def verificar_propietario(
    organizacion_id: UUID,
    usuario_actual,
    db: Session
):
    organizacion = (
        db.query(Organizacion)
        .filter(
            Organizacion.id == organizacion_id,
            Organizacion.activo.is_(True)
        )
        .first()
    )

    if not organizacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organización no encontrada"
        )

    if organizacion.propietario_id != usuario_actual["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo el propietario de la organización puede realizar esta acción"
        )

    return organizacion

@router.post(
    "/organizaciones",
    response_model=OrganizacionRespuesta,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(solo_admin)],
    tags=["Organizaciones"]
)
def crear_organizacion(
    datos: OrganizacionCrear,
    db: Session = Depends(get_db)
):
 
    propietario = (
        db.query(Usuario)
        .filter(
            Usuario.id == datos.propietario_id,
            Usuario.activo.is_(True)
        )
        .first()
    )

    if not propietario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El usuario seleccionado como propietario no existe o está inactivo"
        )

    if propietario.rol != Rol.investigador:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Solo los investigadores pueden ser propietarios de una organización"
        ) 
   
    existente = (
        db.query(Organizacion)
        .filter(Organizacion.nombre == datos.nombre)
        .first()
    )

    if existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya existe una organizacion con ese nombre"
        )
    
    organizacion_existente = (
        db.query(Organizacion)
        .filter(
            Organizacion.propietario_id == datos.propietario_id,
            Organizacion.activo.is_(True)
        )
        .first()
    )

    if organizacion_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El investigador ya es propietario de otra organización"
        )

    membresia_existente = (
        db.query(OrganizacionMiembro)
        .filter(
            OrganizacionMiembro.usuario_id == datos.propietario_id,
            OrganizacionMiembro.activo.is_(True)
        )
        .first()
    )

    if membresia_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El investigador ya pertenece a otra organización"
        )

    organizacion = Organizacion(
        nombre=datos.nombre,
        descripcion=datos.descripcion,
        propietario_id=datos.propietario_id
    )

    db.add(organizacion)
    db.commit()
    db.refresh(organizacion)

    return organizacion


@router.get(
    "/organizaciones",
    response_model=list[OrganizacionRespuesta],
    tags=["Organizaciones"]
)
def listar_organizaciones(
    db: Session = Depends(get_db)
):
    return (
        db.query(Organizacion)
        .filter(Organizacion.activo.is_(True))
        .order_by(Organizacion.nombre)
        .all()
    )


@router.post(
    "/organizaciones/{organizacion_id}/miembros",
    response_model=OrganizacionMiembroRespuesta,
    status_code=status.HTTP_201_CREATED,
    tags=["Organizaciones"]
)
def agregar_miembro(
    organizacion_id: UUID,
    datos: OrganizacionMiembroCrear,
    usuario_actual=Depends(get_usuario_actual),
    db: Session = Depends(get_db)
):
    organizacion = verificar_propietario(
        organizacion_id,
        usuario_actual,
        db
    )

    usuario = (
        db.query(Usuario)
        .filter(
            Usuario.id == datos.usuario_id,
            Usuario.activo.is_(True)
        )
        .first()
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado o inactivo"
        )

    otra_membresia = (
        db.query(OrganizacionMiembro)
        .filter(
            OrganizacionMiembro.usuario_id == datos.usuario_id,
            OrganizacionMiembro.activo.is_(True),
            OrganizacionMiembro.organizacion_id != organizacion_id
        )
        .first()
    )

    if otra_membresia:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El usuario ya pertenece a otra organización"
        )

    es_propietario = (
        db.query(Organizacion)
        .filter(
            Organizacion.propietario_id == datos.usuario_id,
            Organizacion.activo.is_(True),
            Organizacion.id != organizacion_id
        )
        .first()
    )

    if es_propietario:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El usuario ya es propietario de otra organización"
        )        

    roles_permitidos = {
        Rol.administrador,
        Rol.investigador,
        Rol.tecnico_campo,
        Rol.productor
    }

    if usuario.rol not in roles_permitidos:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="El rol del usuario no puede pertenecer a una organización"
        )

    existente = (
        db.query(OrganizacionMiembro)
        .filter(
            OrganizacionMiembro.organizacion_id == organizacion_id,
            OrganizacionMiembro.usuario_id == datos.usuario_id
        )
        .first()
    )

    if existente:
        if existente.activo:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El usuario ya pertenece a esta organización"
            )

        existente.activo = True
        db.commit()
        db.refresh(existente)

        return existente

    miembro = OrganizacionMiembro(
        organizacion_id=organizacion_id,
        usuario_id=datos.usuario_id
    )

    db.add(miembro)
    db.commit()
    db.refresh(miembro)

    return miembro

@router.get(
    "/organizaciones/{organizacion_id}/miembros",
    response_model=list[OrganizacionMiembroRespuesta],
    tags=["Organizaciones"]
)
def listar_miembros(
    organizacion_id: UUID,
    db: Session = Depends(get_db)
):
    organizacion = (
        db.query(Organizacion)
        .filter(Organizacion.id == organizacion_id)
        .first()
    )

    if not organizacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organización no encontrada"
        )

    return (
        db.query(OrganizacionMiembro)
        .filter(
            OrganizacionMiembro.organizacion_id == organizacion_id,
            OrganizacionMiembro.activo.is_(True)
        )
        .all()
    )

@router.delete(
    "/organizaciones/{organizacion_id}/miembros/{usuario_id}",
    response_model=OrganizacionMiembroRespuesta,
    tags=["Organizaciones"]
)
def eliminar_miembro(
    organizacion_id: UUID,
    usuario_id: UUID,
    usuario_actual=Depends(get_usuario_actual),
    db: Session = Depends(get_db)
):
    organizacion = verificar_propietario(
        organizacion_id,
        usuario_actual,
        db
    )

    miembro = (
        db.query(OrganizacionMiembro)
        .filter(
            OrganizacionMiembro.organizacion_id == organizacion_id,
            OrganizacionMiembro.usuario_id == usuario_id,
            OrganizacionMiembro.activo.is_(True)
        )
        .first()
    )

    if not miembro:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El usuario no es miembro activo de esta organización"
        )

    if usuario_id == organizacion.propietario_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El propietario no puede ser eliminado de su propia organización"
        )

    miembro.activo = False

    db.commit()
    db.refresh(miembro)

    return miembro
    
@router.delete(
    "/organizaciones/{organizacion_id}",
    response_model=OrganizacionRespuesta,
    tags=["Organizaciones"],
    dependencies=[Depends(solo_admin)]
)
def desactivar_organizacion(
    organizacion_id: UUID,
    db: Session = Depends(get_db)
):
    organizacion = (
        db.query(Organizacion)
        .filter(
            Organizacion.id == organizacion_id,
            Organizacion.activo.is_(True)
        )
        .first()
    )

    if not organizacion:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organización no encontrada o ya está inactiva"
        )

    organizacion.activo = False

    db.query(OrganizacionMiembro).filter(
        OrganizacionMiembro.organizacion_id == organizacion_id,
        OrganizacionMiembro.activo.is_(True)
    ).update(
        {
            OrganizacionMiembro.activo: False
        },
        synchronize_session=False
    )

    db.commit()
    db.refresh(organizacion)

    return organizacion

# ============================================================
# COMUNIDADES
# ============================================================

@router.get("/comunidades/municipios",
tags=["Comunidades"])
def listar_municipios(
    db: Session = Depends(get_db)
):
    municipios = (
        db.query(Municipio)
        .order_by(Municipio.nombre)
        .all()
    )

    return [
        {
            "id": municipio.id,
            "nombre": municipio.nombre
        }
        for municipio in municipios
    ]

@router.get("/comunidades", tags=["Comunidades"])
def listar_comunidades(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(Comunidad)

    total = query.count()

    comunidades = (
        query
        .order_by(Comunidad.nombre.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "count": total,
        "results": comunidades
    }

@router.get(
    "/comunidades/tipos",
    tags=["Comunidades"]
)
def listar_tipos_comunidad():
    return [
        "indigena",
        "campesina",
        "ejidal",
        "mestiza",
        "mixta",
        "urbana",
        "rancheria",
        "otro"
    ]

@router.get(
    "/comunidades/{comunidad_id}",
    tags=["Comunidades"]
)
def obtener_comunidad(
    comunidad_id: UUID,
    db: Session = Depends(get_db)
):
    comunidad = (
        db.query(Comunidad)
        .filter(Comunidad.id == comunidad_id)
        .first()
    )

    if not comunidad:
        raise HTTPException(
            status_code=404,
            detail="Comunidad no encontrada"
        )

    return comunidad


@router.post(
    "/comunidades",
    tags=["Comunidades"],
    status_code=201
)
def crear_comunidad(
    comunidad: ComunidadCrear,
    db: Session = Depends(get_db)
):
    existente = (
        db.query(Comunidad)
        .filter(
            Comunidad.nombre == comunidad.nombre,
            Comunidad.municipio_id == comunidad.municipio_id
        )
        .first()
    )

    if existente:
        raise HTTPException(
            status_code=409,
            detail="Ya existe una comunidad con ese nombre en ese municipio"
        )

    nueva_comunidad = Comunidad(
        **comunidad.dict()
    )

    db.add(nueva_comunidad)

    try:
        db.commit()
        db.refresh(nueva_comunidad)

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=f"No fue posible crear la comunidad: {str(e)}"
        )

    return nueva_comunidad


@router.put(
    "/comunidades/{comunidad_id}",
    tags=["Comunidades"]
)
def actualizar_comunidad(
    comunidad_id: UUID,
    comunidad: ComunidadCrear,
    db: Session = Depends(get_db)
):
    db_comunidad = (
        db.query(Comunidad)
        .filter(Comunidad.id == comunidad_id)
        .first()
    )

    if not db_comunidad:
        raise HTTPException(
            status_code=404,
            detail="Comunidad no encontrada"
        )

    for key, value in comunidad.dict().items():
        setattr(db_comunidad, key, value)

    try:
        db.commit()
        db.refresh(db_comunidad)

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=f"No fue posible actualizar la comunidad: {str(e)}"
        )

    return db_comunidad


@router.delete(
    "/comunidades/{comunidad_id}",
    tags=["Comunidades"]
)
def eliminar_comunidad(
    comunidad_id: UUID,
    db: Session = Depends(get_db)
):
    comunidad = (
        db.query(Comunidad)
        .filter(Comunidad.id == comunidad_id)
        .first()
    )

    if not comunidad:
        raise HTTPException(
            status_code=404,
            detail="Comunidad no encontrada"
        )

    try:
        db.delete(comunidad)
        db.commit()

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=f"No se puede eliminar la comunidad: {str(e)}"
        )

    return {
        "ok": True,
        "mensaje": "Comunidad eliminada correctamente"
    }
@router.post(
    "/comunidades",
    response_model=ComunidadRespuesta,
    status_code=status.HTTP_201_CREATED,
    tags=["Comunidades"]
)
def crear_comunidad(
    datos: ComunidadCrear,
    db: Session = Depends(get_db)
):
    existente = (
        db.query(Comunidad)
        .filter(
            Comunidad.nombre.ilike(datos.nombre),
            Comunidad.municipio_id == datos.municipio_id
        )
        .first()
    )

    if existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ya existe una comunidad con ese nombre en ese municipio"
        )

    comunidad = Comunidad(
        nombre=datos.nombre,
        nombre_lengua_orig=datos.nombre_lengua_orig,
        tipo=datos.tipo,
        municipio_id=datos.municipio_id,
        ubicacion_id=datos.ubicacion_id,
        presencia_maiz_nativo=datos.presencia_maiz_nativo,
        presencia_historica_maiz=datos.presencia_historica_maiz,
        diversidad_ecologica_score=datos.diversidad_ecologica_score,
        riqueza_cultural_score=datos.riqueza_cultural_score,
        prioridad_muestreo=datos.prioridad_muestreo,
        poblacion_total=datos.poblacion_total,
        num_localidades=datos.num_localidades,
        fuente=datos.fuente
    )

    db.add(comunidad)
    db.commit()
    db.refresh(comunidad)

    return comunidad

@router.get(
    "/comunidades",
    response_model=list[ComunidadRespuesta],
    tags=["Comunidades"]
)
def listar_comunidades(
    db: Session = Depends(get_db)
):
    return (
        db.query(Comunidad)
        .filter(Comunidad.activo.is_(True))
        .order_by(Comunidad.nombre)
        .all()
    )

@router.get(
    "/comunidades/{comunidad_id}",
    response_model=ComunidadRespuesta,
    tags=["Comunidades"]
)
def obtener_comunidad(
    comunidad_id: UUID,
    db: Session = Depends(get_db)
):
    comunidad = (
        db.query(Comunidad)
        .filter(
            Comunidad.id == comunidad_id,
            Comunidad.activo.is_(True)
        )
        .first()
    )

    if not comunidad:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Comunidad no encontrada"
        )

    return comunidad

# ============================================================
# API KEYS - AGROPLATAFORMA
# ============================================================

def generar_api_key():
    """
    Genera una API Key segura y aleatoria.
    """
    return "agro_" + secrets.token_urlsafe(48)


def generar_hash_api_key(api_key: str):
    """
    Genera el hash SHA-256 de la API Key.
    """
    return hashlib.sha256(
        api_key.encode("utf-8")
    ).hexdigest()


@router.post(
    "/api-keys",
    status_code=status.HTTP_201_CREATED,
    tags=["API Keys"]
)
def crear_api_key(
    datos: ApiKeyCrear,
    usuario=Depends(get_usuario_actual),
    db: Session = Depends(get_db)
):

    nombre = datos.nombre.strip()

    if not nombre:
        raise HTTPException(
            status_code=422,
            detail="El nombre de la API Key es obligatorio"
        )

    api_key_original = generar_api_key()

    api_key_hash = generar_hash_api_key(api_key_original)

    nueva_api_key = ApiKey(
        usuario_id=usuario["id"],
        nombre=nombre,
        api_key=api_key_hash,
        activo=True
    )

    try:
        db.add(nueva_api_key)
        db.commit()
        db.refresh(nueva_api_key)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="No se pudo crear la API Key"
        )

    return {
        "mensaje": "API Key creada correctamente",
        "id": str(nueva_api_key.id),
        "nombre": nueva_api_key.nombre,
        "api_key": api_key_original,
        "activo": nueva_api_key.activo,
        "creado_en": nueva_api_key.creado_en,
        "advertencia": "Guarda esta clave. No volverá a mostrarse."
    }


@router.get(
    "/api-keys",
    tags=["API Keys"]
)
def listar_api_keys(
    usuario=Depends(get_usuario_actual),
    db: Session = Depends(get_db)
):

    api_keys = (
        db.query(ApiKey)
        .filter(
            ApiKey.usuario_id == usuario["id"]
        )
        .order_by(ApiKey.creado_en.desc())
        .all()
    )

    return [
        {
            "id": str(api.id),
            "nombre": api.nombre,
            "activo": api.activo,
            "creado_en": api.creado_en,
            "actualizado_en": api.actualizado_en
        }
        for api in api_keys
    ]


@router.patch(
    "/api-keys/{api_key_id}/desactivar",
    tags=["API Keys"]
)
def desactivar_api_key(
    api_key_id: UUID,
    usuario=Depends(get_usuario_actual),
    db: Session = Depends(get_db)
):

    api = (
        db.query(ApiKey)
        .filter(
            ApiKey.id == api_key_id,
            ApiKey.usuario_id == usuario["id"]
        )
        .first()
    )

    if not api:
        raise HTTPException(
            status_code=404,
            detail="API Key no encontrada"
        )

    if not api.activo:
        raise HTTPException(
            status_code=409,
            detail="La API Key ya está desactivada"
        )

    api.activo = False
    api.actualizado_en = func.now()

    db.commit()

    return {
        "mensaje": "API Key desactivada correctamente",
        "id": str(api.id)
    }

@router.patch(
    "/api-keys/{api_key_id}/activar",
    tags=["API Keys"]
)
def activar_api_key(
    api_key_id: UUID,
    usuario=Depends(get_usuario_actual),
    db: Session = Depends(get_db)
):

    api = (
        db.query(ApiKey)
        .filter(
            ApiKey.id == api_key_id,
            ApiKey.usuario_id == usuario["id"]
        )
        .first()
    )

    if not api:
        raise HTTPException(
            status_code=404,
            detail="API Key no encontrada"
        )

    if api.activo:
        raise HTTPException(
            status_code=409,
            detail="La API Key ya está activa"
        )

    api.activo = True
    api.actualizado_en = func.now()

    db.commit()

    return {
        "mensaje": "API Key activada correctamente",
        "id": str(api.id)
    }    