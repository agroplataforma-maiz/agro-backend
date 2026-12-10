"""
Agroplataforma · Módulo de catálogos agro, germoplasma y actividades de campo
=============================================================================

Endpoints:

  CATÁLOGOS AGRO
  --------------
  GET  /raza_maiz                         → Listar razas de maíz
  GET  /raza_maiz/{raza_id}               → Consultar una raza de maíz

  GET  /color_grano                       → Listar colores de grano
  GET  /color_grano/{color_id}            → Consultar un color de grano

  GET  /estado_conservacion               → Listar estados de conservación
  GET  /estado_conservacion/{estado_id}   → Consultar un estado de conservación

  GET  /uso_maiz                          → Listar usos del maíz
  GET  /uso_maiz/{uso_id}                 → Consultar un uso del maíz

  GET  /tipo_practica                     → Listar tipos de práctica

  GET  /practica_agricola                 → Listar prácticas agrícolas

  GET  /sistema_manejo                    → Listar sistemas de manejo

  GET  /sistema_cultivo                   → Listar sistemas de cultivo

  GET  /metodo_almacenamiento             → Listar métodos de almacenamiento


  GERMOPLASMA
  -----------
  POST   /germoplasma                     → Registrar germoplasma
  GET    /germoplasma                     → Listar registros de germoplasma
  GET    /germoplasma/{germoplasma_id}    → Consultar un registro de germoplasma
  PATCH  /germoplasma/{germoplasma_id}    → Actualizar germoplasma
  DELETE /germoplasma/{germoplasma_id}    → Eliminar germoplasma


  SIEMBRA
  -------
  POST   /siembra                         → Registrar siembra
  GET    /siembra                         → Listar siembras
  GET    /siembra/{siembra_id}            → Consultar una siembra y calcular su edad
  PUT    /siembra/{siembra_id}            → Actualizar siembra
  DELETE /siembra/{siembra_id}            → Eliminar siembra


  ACTIVIDADES DE CAMPO
  --------------------
  POST   /visitas-campo/{visita_id}/actividades   → Registrar actividad de campo en una visita
  GET    /visitas-campo/{visita_id}/actividades   → Listar actividades de una visita
  GET    /actividad-campo/{actividad_id}   → Consultar una actividad de campo
  PUT    /actividad-campo/{actividad_id}   → Actualizar actividad de campo
  DELETE /actividad-campo/{actividad_id}   → Eliminar actividad de campo


Total: 28 endpoints activos.
"""
from fastapi import APIRouter, Depends, HTTPException, Query, status

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import text
from database import get_db
from uuid import UUID

from models.social import Consentimiento, GeolocalizacionProductor, Lengua, Notificacion, PerfilSocioeconomico, ProductorLengua, ProductorPractica, PuebloOriginario, RedIntercambio, SeguridadAlimentaria, TipoProductor, VulnerabilidadClimatica, TecnicoCampo, TecnicoProductor, Investigador, Informante
from models.core import Productor, Comunidad
from models.agronomico import PracticaAgricola, TipoPractica
from models.sistema import Usuario

import schemas.social as schemes
from schemas.social import ProductorPracticaCrear, ProductorPracticaActualizar, ProductorPracticaRespuesta
import schemas.agronomico as agronomico_schemes
from schemas.usuarios import Rol

from core.security import hash_password, requiere_rol, get_usuario_actual

router = APIRouter()

solo_admin = requiere_rol(Rol.administrador)
admin_o_investigador = requiere_rol(Rol.administrador, Rol.investigador)


@router.post(
    "/tecnicos",
    response_model=schemes.TecnicoCampoRespuesta,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(admin_o_investigador)],
    tags=["Tecnico de campo"]
)
def crear_tecnico(
    datos: schemes.TecnicoCampoCrear,
    db: Session = Depends(get_db)
):
    usuario_existente = db.query(Usuario).filter(
        (Usuario.username == datos.username) |
        (Usuario.email == datos.email)
    ).first()

    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El username o email ya está registrado"
        )

    nuevo_usuario = Usuario(
        username=datos.username,
        email=datos.email,
        hashed_password=hash_password(datos.password),
        nombre_completo=datos.nombre_completo,
        rol=Rol.tecnico_campo
    )

    db.add(nuevo_usuario)
    db.flush()

    nuevo_tecnico = TecnicoCampo(
        user_id=nuevo_usuario.id,
        institucion=datos.institucion,
        especialidad=datos.especialidad,
        notas=datos.notas
    )

    db.add(nuevo_tecnico)

    try:
        db.commit()

        db.refresh(nuevo_usuario)
        db.refresh(nuevo_tecnico)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fue posible crear el técnico de campo"
        )

    return {
        "id": nuevo_tecnico.id,
        "user_id": nuevo_usuario.id,
        "username": nuevo_usuario.username,
        "email": nuevo_usuario.email,
        "nombre_completo": nuevo_usuario.nombre_completo,
        "rol": (
            nuevo_usuario.rol.value
            if hasattr(nuevo_usuario.rol, "value")
            else nuevo_usuario.rol
        ),
        "activo": nuevo_usuario.activo,
        "institucion": nuevo_tecnico.institucion,
        "especialidad": nuevo_tecnico.especialidad,
        "notas": nuevo_tecnico.notas
    }
    

@router.get("/tecnicos", tags=["Tecnico de campo"])
def listar_tecnicos(
    db: Session = Depends(get_db)
):
    resultados = (
        db.query(TecnicoCampo, Usuario)
        .join(Usuario, TecnicoCampo.user_id == Usuario.id)
        .filter(Usuario.rol == Rol.tecnico_campo)
        .order_by(Usuario.nombre_completo)
        .all()
    )

    return [
        {
            "id": tecnico.id,
            "user_id": usuario.id,
            "username": usuario.username,
            "nombre_completo": usuario.nombre_completo,
            "email": usuario.email,
            "rol": (
                usuario.rol.value
                if hasattr(usuario.rol, "value")
                else usuario.rol
            ),
            "activo": usuario.activo,
            "institucion": tecnico.institucion,
            "especialidad": tecnico.especialidad,
            "notas": tecnico.notas,
            "creado_en": usuario.creado_en,
            "actualizado_en": usuario.actualizado_en,
            "ultimo_acceso": usuario.ultimo_acceso,
        }
        for tecnico, usuario in resultados
    ]


@router.patch(
    "/tecnicos/{tecnico_id}",
    dependencies=[Depends(admin_o_investigador)],
    tags=["Tecnico de campo"]
)
def actualizar_tecnico(
    tecnico_id: UUID,
    datos: dict,
    db: Session = Depends(get_db)
):
    tecnico = (
        db.query(TecnicoCampo)
        .filter(TecnicoCampo.id == tecnico_id)
        .first()
    )

    if not tecnico:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Técnico de campo no encontrado"
        )

    usuario = (
        db.query(Usuario)
        .filter(Usuario.id == tecnico.user_id)
        .first()
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario del técnico no encontrado"
        )

    campos_usuario = {
        "username",
        "email",
        "nombre_completo"
    }

    campos_tecnico = {
        "institucion",
        "especialidad",
        "notas"
    }

    cambios_usuario = {
        campo: valor
        for campo, valor in datos.items()
        if campo in campos_usuario
    }

    cambios_tecnico = {
        campo: valor
        for campo, valor in datos.items()
        if campo in campos_tecnico
    }

    if not cambios_usuario and not cambios_tecnico:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se proporcionaron campos válidos para actualizar"
        )

    if "username" in cambios_usuario:
        existente = db.query(Usuario).filter(
            Usuario.username == cambios_usuario["username"],
            Usuario.id != usuario.id
        ).first()

        if existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El username ya está registrado"
            )

    if "email" in cambios_usuario:
        existente = db.query(Usuario).filter(
            Usuario.email == cambios_usuario["email"],
            Usuario.id != usuario.id
        ).first()

        if existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El email ya está registrado"
            )

    try:
        for campo, valor in cambios_usuario.items():
            setattr(usuario, campo, valor)

        for campo, valor in cambios_tecnico.items():
            setattr(tecnico, campo, valor)

        db.commit()

        db.refresh(usuario)
        db.refresh(tecnico)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fue posible actualizar el técnico"
        )

    return {
        "mensaje": "Técnico actualizado correctamente",
        "id": tecnico.id,
        "user_id": usuario.id,
        "username": usuario.username,
        "email": usuario.email,
        "nombre_completo": usuario.nombre_completo,
        "activo": usuario.activo,
        "institucion": tecnico.institucion,
        "especialidad": tecnico.especialidad,
        "notas": tecnico.notas
    }


@router.patch(
    "/tecnicos/{tecnico_id}/desactivar",
    dependencies=[Depends(solo_admin)],
    tags=["Tecnico de campo"]
)
def desactivar_tecnico(
    tecnico_id: UUID,
    db: Session = Depends(get_db)
):
    tecnico = (
        db.query(TecnicoCampo)
        .filter(TecnicoCampo.id == tecnico_id)
        .first()
    )

    if not tecnico:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Técnico de campo no encontrado"
        )

    usuario = (
        db.query(Usuario)
        .filter(Usuario.id == tecnico.user_id)
        .first()
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario del técnico no encontrado"
        )

    if not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El técnico ya se encuentra desactivado"
        )

    try:
        usuario.activo = False

        db.commit()
        db.refresh(usuario)

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fue posible desactivar el técnico"
        )

    return {
        "ok": True,
        "mensaje": "Técnico desactivado correctamente",
        "tecnico_id": str(tecnico.id),
        "user_id": str(usuario.id),
        "activo": usuario.activo
    }


@router.post(
    "/usuarios/{usuario_id}/tecnico-campo",
    status_code=status.HTTP_201_CREATED,
    tags=["Tecnico de campo"]
)
def agregar_tecnico_campo(
    usuario_id: UUID,
    db: Session = Depends(get_db)
):
    usuario = (
        db.query(Usuario)
        .filter(Usuario.id == usuario_id)
        .first()
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario no encontrado"
        )

    tecnico_existente = (
        db.query(TecnicoCampo)
        .filter(TecnicoCampo.user_id == usuario_id)
        .first()
    )

    if tecnico_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El usuario ya tiene perfil de técnico de campo"
        )

    tecnico = TecnicoCampo(
        user_id=usuario_id
    )

    db.add(tecnico)
    db.commit()
    db.refresh(tecnico)

    return {
        "mensaje": "Perfil de técnico de campo agregado correctamente",
        "usuario_id": usuario.id,
        "rol_principal": (
            usuario.rol.value
            if hasattr(usuario.rol, "value")
            else usuario.rol
        ),
        "tecnico_campo_id": tecnico.id
    }


@router.post(
    "/tecnico-productor",
    response_model=schemes.TecnicoProductorOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Tecnico de campo"] 
)
def asignar_productor_tecnico(
    datos: schemes.TecnicoProductorCreate,
    db: Session = Depends(get_db)
):

    tecnico = (
        db.query(TecnicoCampo)
        .filter(TecnicoCampo.id == datos.tecnico_campo_id)
        .first()
    )

    if not tecnico:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Técnico de campo no encontrado"
        )

    productor = (
        db.query(Productor)
        .filter(Productor.id == datos.productor_id)
        .first()
    )

    if not productor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Productor no encontrado"
        )

    existente = (
        db.query(TecnicoProductor)
        .filter(
            TecnicoProductor.tecnico_campo_id == datos.tecnico_campo_id,
            TecnicoProductor.productor_id == datos.productor_id
        )
        .first()
    )

    if existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El productor ya está asignado a este técnico"
        )

    relacion = TecnicoProductor(
        tecnico_campo_id=datos.tecnico_campo_id,
        productor_id=datos.productor_id,
        estado=datos.estado or "activo",
        notas=datos.notas,
    )

    try:

        db.add(relacion)
        db.commit()
        db.refresh(relacion)

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    return relacion

@router.get(
    "/tecnico-productor",
    response_model=list[schemes.TecnicoProductorOut],
    tags=["Tecnico de campo"]
)
def listar_asignaciones(
    db: Session = Depends(get_db)
):

    return (
        db.query(TecnicoProductor)
        .order_by(TecnicoProductor.fecha_asignacion.desc())
        .all()
    )

@router.get(
    "/tecnico-productor/tecnico/{tecnico_id}",
    response_model=list[schemes.TecnicoProductorOut],
    tags=["Tecnico de campo"]
)
def listar_productores_tecnico(
    tecnico_id: UUID,
    db: Session = Depends(get_db)
):

    tecnico = (
        db.query(TecnicoCampo)
        .filter(TecnicoCampo.id == tecnico_id)
        .first()
    )

    if not tecnico:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Técnico de campo no encontrado"
        )

    return (
        db.query(TecnicoProductor)
        .filter(
            TecnicoProductor.tecnico_campo_id == tecnico_id,
            TecnicoProductor.estado == "activo"
        )
        .order_by(TecnicoProductor.fecha_asignacion.desc())
        .all()
    )

@router.get(
    "/tecnico-productor/productor/{productor_id}",
    response_model=list[schemes.TecnicoProductorOut],
    tags=["Tecnico de campo"]
)
def listar_tecnicos_productor(
    productor_id: UUID,
    db: Session = Depends(get_db)
):

    productor = (
        db.query(Productor)
        .filter(Productor.id == productor_id)
        .first()
    )

    if not productor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Productor no encontrado"
        )

    return (
        db.query(TecnicoProductor)
        .filter(
            TecnicoProductor.productor_id == productor_id,
            TecnicoProductor.estado == "activo"
        )
        .order_by(TecnicoProductor.fecha_asignacion.desc())
        .all()
    )

@router.post(
    "/investigadores",
    response_model=schemes.InvestigadorRespuesta,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(solo_admin)],
    tags=["Investigador"]
)
def crear_investigador(
    datos: schemes.InvestigadorCrear,
    db: Session = Depends(get_db)
):
    """
    Crea un usuario con rol investigador
    y su perfil en social.investigador.
    Solo administradores.
    """

    usuario_existente = db.query(Usuario).filter(
        (Usuario.username == datos.username) |
        (Usuario.email == datos.email)
    ).first()

    if usuario_existente:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El username o email ya está registrado"
        )

    nuevo_usuario = Usuario(
        username=datos.username,
        email=datos.email,
        hashed_password=hash_password(datos.password),
        nombre_completo=datos.nombre_completo,
        rol=Rol.investigador
    )

    db.add(nuevo_usuario)

    db.flush()

    nuevo_investigador = Investigador(
        user_id=nuevo_usuario.id,
        institucion=datos.institucion,
        especialidad=datos.especialidad,
        orcid=datos.orcid,
        pais=datos.pais,
        notas=datos.notas
    )

    db.add(nuevo_investigador)

    try:
        db.commit()

        db.refresh(nuevo_usuario)
        db.refresh(nuevo_investigador)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fue posible crear el investigador"
        )

    return {
        "id": nuevo_investigador.id,
        "user_id": nuevo_usuario.id,
        "username": nuevo_usuario.username,
        "email": nuevo_usuario.email,
        "nombre_completo": nuevo_usuario.nombre_completo,
        "rol": (
            nuevo_usuario.rol.value
            if hasattr(nuevo_usuario.rol, "value")
            else nuevo_usuario.rol
        ),
        "institucion": nuevo_investigador.institucion,
        "especialidad": nuevo_investigador.especialidad,
        "orcid": nuevo_investigador.orcid,
        "pais": nuevo_investigador.pais,
        "notas": nuevo_investigador.notas
    }

@router.get(
    "/investigadores",
    tags=["Investigador"]
)
def listar_investigadores(
    db: Session = Depends(get_db)
):
    resultados = (
        db.query(Investigador, Usuario)
        .join(
            Usuario,
            Investigador.user_id == Usuario.id
        )
        .filter(
            Usuario.rol == Rol.investigador
        )
        .order_by(Usuario.nombre_completo)
        .all()
    )

    return [
        {
            "id": investigador.id,
            "user_id": usuario.id,
            "username": usuario.username,
            "nombre_completo": usuario.nombre_completo,
            "email": usuario.email,
            "rol": (
                usuario.rol.value
                if hasattr(usuario.rol, "value")
                else usuario.rol
            ),
            "activo": usuario.activo,
            "institucion": investigador.institucion,
            "especialidad": investigador.especialidad,
            "orcid": investigador.orcid,
            "pais": investigador.pais,
            "notas": investigador.notas,
            "creado_en": usuario.creado_en,
            "actualizado_en": usuario.actualizado_en,
            "ultimo_acceso": usuario.ultimo_acceso,
        }
        for investigador, usuario in resultados
    ]

@router.delete(
    "/investigadores/{investigador_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(solo_admin)],
    tags=["Investigador"]
)
def eliminar_investigador(
    investigador_id: UUID,
    db: Session = Depends(get_db)
):
    investigador = (
        db.query(Investigador)
        .filter(Investigador.id == investigador_id)
        .first()
    )

    if not investigador:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigador no encontrado"
        )

    usuario = (
        db.query(Usuario)
        .filter(Usuario.id == investigador.user_id)
        .first()
    )

    try:
        db.delete(investigador)

        if usuario:
            db.delete(usuario)

        db.commit()

    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"No fue posible eliminar el investigador: {str(e)}"
        )

    return None

@router.patch(
    "/investigadores/{investigador_id}",
    dependencies=[Depends(solo_admin)],
    tags=["Investigador"]
)
def actualizar_investigador(
    investigador_id: UUID,
    datos: dict,
    db: Session = Depends(get_db)
):
    investigador = (
        db.query(Investigador)
        .filter(Investigador.id == investigador_id)
        .first()
    )

    if not investigador:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigador no encontrado"
        )

    usuario = (
        db.query(Usuario)
        .filter(Usuario.id == investigador.user_id)
        .first()
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario del investigador no encontrado"
        )

    campos_usuario = {
        "username",
        "email",
        "nombre_completo"
    }

    campos_investigador = {
        "institucion",
        "especialidad",
        "orcid",
        "pais",
        "notas"
    }

    cambios_usuario = {
        campo: valor
        for campo, valor in datos.items()
        if campo in campos_usuario
    }

    cambios_investigador = {
        campo: valor
        for campo, valor in datos.items()
        if campo in campos_investigador
    }

    if not cambios_usuario and not cambios_investigador:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se proporcionaron campos válidos para actualizar"
        )

    if "username" in cambios_usuario:
        existente = db.query(Usuario).filter(
            Usuario.username == cambios_usuario["username"],
            Usuario.id != usuario.id
        ).first()

        if existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El username ya está registrado"
            )

    if "email" in cambios_usuario:
        existente = db.query(Usuario).filter(
            Usuario.email == cambios_usuario["email"],
            Usuario.id != usuario.id
        ).first()

        if existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El email ya está registrado"
            )

    try:
        for campo, valor in cambios_usuario.items():
            setattr(usuario, campo, valor)

        for campo, valor in cambios_investigador.items():
            setattr(investigador, campo, valor)

        db.commit()

        db.refresh(usuario)
        db.refresh(investigador)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fue posible actualizar el investigador"
        )

    return {
        "mensaje": "Investigador actualizado correctamente",
        "id": investigador.id,
        "user_id": usuario.id,
        "username": usuario.username,
        "email": usuario.email,
        "nombre_completo": usuario.nombre_completo,
        "activo": usuario.activo,
        "institucion": investigador.institucion,
        "especialidad": investigador.especialidad,
        "orcid": investigador.orcid,
        "pais": investigador.pais,
        "notas": investigador.notas
    }    

@router.patch(
    "/investigadores/{investigador_id}/desactivar",
    dependencies=[Depends(solo_admin)],
    tags=["Investigador"]
)
def desactivar_investigador(
    investigador_id: UUID,
    db: Session = Depends(get_db)
):
    investigador = (
        db.query(Investigador)
        .filter(Investigador.id == investigador_id)
        .first()
    )

    if not investigador:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Investigador no encontrado"
        )

    usuario = (
        db.query(Usuario)
        .filter(Usuario.id == investigador.user_id)
        .first()
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Usuario del investigador no encontrado"
        )

    if not usuario.activo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El investigador ya se encuentra desactivado"
        )

    try:
        usuario.activo = False

        db.commit()
        db.refresh(usuario)

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fue posible desactivar el investigador"
        )

    return {
        "ok": True,
        "mensaje": "Investigador desactivado correctamente",
        "investigador_id": str(investigador.id),
        "user_id": str(usuario.id),
        "activo": usuario.activo
    }


# # =================== CATALOGO: TIPO PRODUCTOR ===================
# @router.get("/tipo_productor")
# def listar_tipo_productor(
#     limit: int = Query(100, ge=1, le=1000),
#     offset: int = Query(0, ge=0),
#     db: Session = Depends(get_db)
# ):
#     query = db.query(TipoProductor)
#     total = query.count()
#     tipos = query.offset(offset).limit(limit).all()
#     return {"count": total, "results": tipos}

# @router.get("/tipo_productor/{tipo_id}", response_model=schemes.TipoProductor)
# def obtener_tipo_productor(tipo_id: int, db: Session = Depends(get_db)):
#     tipo = db.query(TipoProductor).filter(TipoProductor.id == tipo_id).first()
#     if not tipo:
#         raise HTTPException(status_code=404, detail="Tipo de productor no encontrado")
#     return tipo

# @router.post("/tipo_productor", response_model=schemes.TipoProductor)
# def crear_tipo_productor(tipo: schemes.TipoProductorCreate, db: Session = Depends(get_db)):
#     db_tipo = TipoProductor(**tipo.dict())
#     db.add(db_tipo)
#     db.commit()
#     db.refresh(db_tipo)
#     return db_tipo

# @router.put("/tipo_productor/{tipo_id}", response_model=schemes.TipoProductor)
# def actualizar_tipo_productor(tipo_id: int, tipo: schemes.TipoProductorCreate, db: Session = Depends(get_db)):
#     db_tipo = db.query(TipoProductor).filter(TipoProductor.id == tipo_id).first()
#     if not db_tipo:
#         raise HTTPException(status_code=404, detail="Tipo de productor no encontrado")
#     for key, value in tipo.dict().items():
#         setattr(db_tipo, key, value)
#     db.commit()
#     db.refresh(db_tipo)
#     return db_tipo

# @router.delete("/tipo_productor/{tipo_id}")
# def eliminar_tipo_productor(tipo_id: int, db: Session = Depends(get_db)):
#     db_tipo = db.query(TipoProductor).filter(TipoProductor.id == tipo_id).first()
#     if not db_tipo:
#         raise HTTPException(status_code=404, detail="Tipo de productor no encontrado")
#     db.delete(db_tipo)
#     db.commit()
#     return {"ok": True}

# # =================== LENGUA ===================

# @router.get("/lengua")
# def listar_lenguas(
#     productor_id: int = Query(None),
#     limit: int = Query(None, ge=1, le=1000),
#     offset: int = Query(None, ge=0),
#     db: Session = Depends(get_db)
# ):
#     query = db.query(Lengua)
#     if productor_id is not None:
#         query = query.join(ProductorLengua).filter(ProductorLengua.productor_id == productor_id)
#     total = query.count()
#     # Si limit y offset no se especifican, no aplicar paginación
#     if limit is not None:
#         query = query.limit(limit)
#     if offset is not None:
#         query = query.offset(offset)
#     lenguas = query.all()
#     return {"count": total, "results": lenguas}

# @router.get("/lengua/{lengua_id}", response_model=schemes.Lengua)
# def obtener_lengua(lengua_id: int, db: Session = Depends(get_db)):
#     lengua = db.query(Lengua).filter(Lengua.id == lengua_id).first()
#     if not lengua:
#         raise HTTPException(status_code=404, detail="Lengua no encontrada")
#     return lengua

# @router.post("/lengua", response_model=schemes.Lengua)
# def crear_lengua(lengua: schemes.LenguaCreate, db: Session = Depends(get_db)):
#     db_lengua = Lengua(**lengua.dict())
#     db.add(db_lengua)
#     db.commit()
#     db.refresh(db_lengua)
#     return db_lengua

# @router.put("/lengua/{lengua_id}", response_model=schemes.Lengua)
# def actualizar_lengua(lengua_id: int, lengua: schemes.LenguaCreate, db: Session = Depends(get_db)):
#     db_lengua = db.query(Lengua).filter(Lengua.id == lengua_id).first()
#     if not db_lengua:
#         raise HTTPException(status_code=404, detail="Lengua no encontrada")
#     for key, value in lengua.dict().items():
#         setattr(db_lengua, key, value)
#     db.commit()
#     db.refresh(db_lengua)
#     return db_lengua

# @router.delete("/lengua/{lengua_id}")
# def eliminar_lengua(lengua_id: int, db: Session = Depends(get_db)):
#     db_lengua = db.query(Lengua).filter(Lengua.id == lengua_id).first()
#     if not db_lengua:
#         raise HTTPException(status_code=404, detail="Lengua no encontrada")
#     db.delete(db_lengua)
#     db.commit()
#     return {"ok": True}

# # =================== PUEBLO ORIGINARIO ===================
# @router.get("/pueblo_originario", response_model=list[schemes.PuebloOriginario])
# def listar_pueblos_originarios(db: Session = Depends(get_db)):
#     return db.query(PuebloOriginario).all()

# @router.get("/pueblo_originario/{pueblo_id}", response_model=schemes.PuebloOriginario)
# def obtener_pueblo_originario(pueblo_id: int, db: Session = Depends(get_db)):
#     pueblo = db.query(PuebloOriginario).filter(PuebloOriginario.id == pueblo_id).first()
#     if not pueblo:
#         raise HTTPException(status_code=404, detail="Pueblo originario no encontrado")
#     return pueblo

# @router.post("/pueblo_originario", response_model=schemes.PuebloOriginario)
# def crear_pueblo_originario(pueblo: schemes.PuebloOriginarioCreate, db: Session = Depends(get_db)):
#     db_pueblo = PuebloOriginario(**pueblo.dict())
#     db.add(db_pueblo)
#     db.commit()
#     db.refresh(db_pueblo)
#     return db_pueblo

# @router.put("/pueblo_originario/{pueblo_id}", response_model=schemes.PuebloOriginario)
# def actualizar_pueblo_originario(pueblo_id: int, pueblo: schemes.PuebloOriginarioCreate, db: Session = Depends(get_db)):
#     db_pueblo = db.query(PuebloOriginario).filter(PuebloOriginario.id == pueblo_id).first()
#     if not db_pueblo:
#         raise HTTPException(status_code=404, detail="Pueblo originario no encontrado")
#     for key, value in pueblo.dict().items():
#         setattr(db_pueblo, key, value)
#     db.commit()
#     db.refresh(db_pueblo)
#     return db_pueblo

# @router.delete("/pueblo_originario/{pueblo_id}")
# def eliminar_pueblo_originario(pueblo_id: int, db: Session = Depends(get_db)):
#     db_pueblo = db.query(PuebloOriginario).filter(PuebloOriginario.id == pueblo_id).first()
#     if not db_pueblo:
#         raise HTTPException(status_code=404, detail="Pueblo originario no encontrado")
#     db.delete(db_pueblo)
#     db.commit()
#     return {"ok": True}

# # =================== SOCIAL: PRODUCTOR ===================
# @router.get("/productor", response_model=list[schemes.ProductorOut])
# def listar_productores(db: Session = Depends(get_db)):
#     return db.query(Productor).all()

# @router.get("/productor/{productor_id}", response_model=schemes.ProductorOut)
# def obtener_productor(productor_id: int, db: Session = Depends(get_db)):
#     productor = db.query(Productor).filter(Productor.id == productor_id).first()
#     if not productor:
#         raise HTTPException(status_code=404, detail="Productor no encontrado")
#     return productor

# @router.post("/productor", response_model=schemes.ProductorOut)
# def crear_productor(productor: schemes.ProductorCreate, db: Session = Depends(get_db)):
#     db_productor = Productor(**productor.dict())
#     db.add(db_productor)
#     db.commit()
#     db.refresh(db_productor)
#     return db_productor

# @router.put("/productor/{productor_id}", response_model=schemes.ProductorOut)
# def actualizar_productor(productor_id: int, productor: schemes.ProductorUpdate, db: Session = Depends(get_db)):
#     actualizado = db.query(Productor).filter(Productor.id == productor_id).first()
#     if actualizado:
#         for key, value in productor.dict(exclude_unset=True).items():
#             setattr(actualizado, key, value)
#         db.commit()
#         db.refresh(actualizado)
#     if not actualizado:
#         raise HTTPException(status_code=404, detail="Productor no encontrado")
#     return actualizado

# @router.delete("/productor/{productor_id}")
# def eliminar_productor(productor_id: int, db: Session = Depends(get_db)):
#     eliminado = db.query(Productor).filter(Productor.id == productor_id).first()
#     if not eliminado:
#         raise HTTPException(status_code=404, detail="Productor no encontrado")
#     db.delete(eliminado)
#     db.commit()
#     return {"ok": True}

# @router.get("/practica_agricola", response_model=list[agronomico_schemes.PracticaAgricolaConTipo])
# def listar_practicas_agricolas(productor_id: int = Query(None), db: Session = Depends(get_db)):
#     if productor_id is not None:
#         practicas = (
#             db.query(PracticaAgricola)
#             .join(ProductorPractica, PracticaAgricola.id == ProductorPractica.practica_id)
#             .filter(ProductorPractica.productor_id == productor_id)
#             .all()
#         )
#     else:
#         practicas = db.query(PracticaAgricola).all()

#     resultado = []
#     for practica in practicas:
#         tipo = db.query(TipoPractica).filter(TipoPractica.id == practica.tipo_id).first()
#         practica_dict = {
#             'id': practica.id,
#             'nombre': practica.nombre,
#             'descripcion': practica.descripcion,
#             'tipo_practica': {
#                 'nombre': tipo.nombre if tipo else None,
#                 'descripcion': getattr(tipo, 'descripcion', None)
#             }
#         }
#         resultado.append(practica_dict)
#     return resultado

# # ProductorPractica endpoints
# @router.get("/productores_practica", response_model=list[schemes.ProductorPracticaOut])
# def listar_productores_practica(db: Session = Depends(get_db)):
#     return db.query(ProductorPractica).all()

# @router.get("/productores_practica/{practica_id}", response_model=list[agronomico_schemes.PracticaAgricolaConTipo])
# def obtener_productor_practica(practica_id: int, db: Session = Depends(get_db)):
#     practica = db.query(ProductorPractica).filter(ProductorPractica.id == practica_id).first()
#     if not practica:
#         raise HTTPException(status_code=404, detail="Productor práctica no encontrado")
#     return practica

# @router.post("/productores_practica", response_model=schemes.ProductorPracticaOut)
# def crear_productor_practica(practica: schemes.ProductorPracticaCreate, db: Session = Depends(get_db)):
#     db_practica = ProductorPractica(**practica.dict())
#     db.add(db_practica)
#     db.commit()
#     db.refresh(db_practica)
#     return db_practica

# @router.put("/productores_practica/{practica_id}", response_model=schemes.ProductorPracticaOut)
# def actualizar_productor_practica(practica_id: int, practica: schemes.ProductorPracticaUpdate, db: Session = Depends(get_db)):
#     db_practica = db.query(ProductorPractica).filter(ProductorPractica.id == practica_id).first()
#     if not db_practica:
#         raise HTTPException(status_code=404, detail="Productor práctica no encontrado")
#     for key, value in practica.dict(exclude_unset=True).items():
#         setattr(db_practica, key, value)
#     db.commit()
#     db.refresh(db_practica)
#     return db_practica

# @router.delete("/productores_practica/{practica_id}")
# def eliminar_productor_practica(practica_id: int, db: Session = Depends(get_db)):
#     db_practica = db.query(ProductorPractica).filter(ProductorPractica.id == practica_id).first()
#     if not db_practica:
#         raise HTTPException(status_code=404, detail="Productor práctica no encontrado")
#     db.delete(db_practica)
#     db.commit()
#     return {"ok": True}


# # ProductorLengua endpoints
# @router.get("/productores_lengua", response_model=list[schemes.ProductorLenguaOut])
# def listar_productores_lengua(db: Session = Depends(get_db)):
#     return db.query(ProductorLengua).all()

# @router.get("/productores_lengua/{lengua_id}", response_model=schemes.ProductorLenguaOut)
# def obtener_productor_lengua(lengua_id: int, db: Session = Depends(get_db)):
#     lengua = db.query(ProductorLengua).filter(ProductorLengua.id == lengua_id).first()
#     if not lengua:
#         raise HTTPException(status_code=404, detail="Productor lengua no encontrado")
#     return lengua

# @router.post("/productores_lengua", response_model=schemes.ProductorLenguaOut)
# def crear_productor_lengua(lengua: schemes.ProductorLenguaCreate, db: Session = Depends(get_db)):
#     db_lengua = ProductorLengua(**lengua.dict())
#     db.add(db_lengua)
#     db.commit()
#     db.refresh(db_lengua)
#     return db_lengua

# @router.put("/productores_lengua/{lengua_id}", response_model=schemes.ProductorLenguaOut)
# def actualizar_productor_lengua(lengua_id: int, lengua: schemes.ProductorLenguaUpdate, db: Session = Depends(get_db)):
#     db_lengua = db.query(ProductorLengua).filter(ProductorLengua.id == lengua_id).first()
#     if not db_lengua:
#         raise HTTPException(status_code=404, detail="Productor lengua no encontrado")
#     for key, value in lengua.dict(exclude_unset=True).items():
#         setattr(db_lengua, key, value)
#     db.commit()
#     db.refresh(db_lengua)
#     return db_lengua

# @router.delete("/productores_lengua/{lengua_id}")
# def eliminar_productor_lengua(lengua_id: int, db: Session = Depends(get_db)):
#     db_lengua = db.query(ProductorLengua).filter(ProductorLengua.id == lengua_id).first()
#     if not db_lengua:
#         raise HTTPException(status_code=404, detail="Productor lengua no encontrado")
#     db.delete(db_lengua)
#     db.commit()
#     return {"ok": True}


# # RedIntercambio endpoints
# @router.get("/red_intercambio", response_model=list[schemes.RedIntercambioOut])
# def listar_redes_intercambio(productor_id: int = Query(None), db: Session = Depends(get_db)):
#     if productor_id is not None:
#         return db.query(RedIntercambio).filter(RedIntercambio.productor_id == productor_id).all()
#     return db.query(RedIntercambio).all()

# @router.get("/red_intercambio/{red_id}", response_model=schemes.RedIntercambioOut)
# def obtener_red_intercambio(red_id: int, db: Session = Depends(get_db)):
#     red = db.query(RedIntercambio).filter(RedIntercambio.id == red_id).first()
#     if not red:
#         raise HTTPException(status_code=404, detail="Red de intercambio no encontrada")
#     return red

# @router.post("/red_intercambio", response_model=schemes.RedIntercambioOut)
# def crear_red_intercambio(red: schemes.RedIntercambioCreate, db: Session = Depends(get_db)):
#     db_red = RedIntercambio(**red.dict())
#     db.add(db_red)
#     db.commit()
#     db.refresh(db_red)
#     return db_red

# @router.put("/red_intercambio/{red_id}", response_model=schemes.RedIntercambioOut)
# def actualizar_red_intercambio(red_id: int, red: schemes.RedIntercambioUpdate, db: Session = Depends(get_db)):
#     db_red = db.query(RedIntercambio).filter(RedIntercambio.id == red_id).first()
#     if not db_red:
#         raise HTTPException(status_code=404, detail="Red de intercambio no encontrada")
#     for key, value in red.dict(exclude_unset=True).items():
#         setattr(db_red, key, value)
#     db.commit()
#     db.refresh(db_red)
#     return db_red

# @router.delete("/red_intercambio/{red_id}")
# def eliminar_red_intercambio(red_id: int, db: Session = Depends(get_db)):
#     db_red = db.query(RedIntercambio).filter(RedIntercambio.id == red_id).first()
#     if not db_red:
#         raise HTTPException(status_code=404, detail="Red de intercambio no encontrada")
#     db.delete(db_red)
#     db.commit()
#     return {"ok": True}


# # VulnerabilidadClimatica endpoints
# @router.get("/climatica", response_model=list[schemes.VulnerabilidadClimaticaOut])
# def listar_climaticas(productor_id: int = Query(None), db: Session = Depends(get_db)):
#     if productor_id is not None:
#         return db.query(VulnerabilidadClimatica).filter(VulnerabilidadClimatica.productor_id == productor_id).all()
#     return db.query(VulnerabilidadClimatica).all()

# @router.get("/climatica/{vulnerabilidad_id}", response_model=schemes.VulnerabilidadClimaticaOut)
# def obtener_climatica(vulnerabilidad_id: int, db: Session = Depends(get_db)):
#     vulnerabilidad = db.query(VulnerabilidadClimatica).filter(VulnerabilidadClimatica.id == vulnerabilidad_id).first()
#     if not vulnerabilidad:
#         raise HTTPException(status_code=404, detail="Vulnerabilidad climática no encontrada")
#     return vulnerabilidad

# @router.post("/climatica", response_model=schemes.VulnerabilidadClimaticaOut)
# def crear_vulnerabilidad_climatica(vulnerabilidad: schemes.VulnerabilidadClimaticaCreate, db: Session = Depends(get_db)):
#     db_vulnerabilidad = VulnerabilidadClimatica(**vulnerabilidad.dict())
#     db.add(db_vulnerabilidad)
#     db.commit()
#     db.refresh(db_vulnerabilidad)
#     return db_vulnerabilidad

# @router.put("/climatica/{vulnerabilidad_id}", response_model=schemes.VulnerabilidadClimaticaOut)
# def actualizar_climatica(vulnerabilidad_id: int, vulnerabilidad: schemes.VulnerabilidadClimaticaUpdate, db: Session = Depends(get_db)):
#     db_vulnerabilidad = db.query(VulnerabilidadClimatica).filter(VulnerabilidadClimatica.id == vulnerabilidad_id).first()
#     if not db_vulnerabilidad:
#         raise HTTPException(status_code=404, detail="Vulnerabilidad climática no encontrada")
#     for key, value in vulnerabilidad.dict(exclude_unset=True).items():
#         setattr(db_vulnerabilidad, key, value)
#     db.commit()
#     db.refresh(db_vulnerabilidad)
#     return db_vulnerabilidad

# @router.delete("/climatica/{vulnerabilidad_id}")
# def eliminar_climatica(vulnerabilidad_id: int, db: Session = Depends(get_db)):
#     db_vulnerabilidad = db.query(VulnerabilidadClimatica).filter(VulnerabilidadClimatica.id == vulnerabilidad_id).first()
#     if not db_vulnerabilidad:
#         raise HTTPException(status_code=404, detail="Vulnerabilidad climática no encontrada")
#     db.delete(db_vulnerabilidad)
#     db.commit()
#     return {"ok": True}


# # GeolocalizacionProductor endpoints
# @router.get("/geo/", response_model=list[schemes.GeolocalizacionProductorOut])
# def listar_geo_productor(productor_id: int = Query(None), db: Session = Depends(get_db)):
#     if productor_id is not None:
#         return db.query(GeolocalizacionProductor).filter(GeolocalizacionProductor.productor_id == productor_id).all()
#     return db.query(GeolocalizacionProductor).all()


# @router.get("/geo/{geoloc_id}", response_model=schemes.GeolocalizacionProductorOut)
# def obtener_geo_productor(geoloc_id: int, db: Session = Depends(get_db)):
#     geoloc = db.query(GeolocalizacionProductor).filter(GeolocalizacionProductor.id == geoloc_id).first()
#     if not geoloc:
#         raise HTTPException(status_code=404, detail="Geolocalización de productor no encontrada")
#     return geoloc

# @router.post("/geo", response_model=schemes.GeolocalizacionProductorOut)
# def crear_geo_productor(geoloc: schemes.GeolocalizacionProductorCreate, db: Session = Depends(get_db)):
#     db_geoloc = GeolocalizacionProductor(**geoloc.dict())
#     db.add(db_geoloc)
#     db.commit()
#     db.refresh(db_geoloc)
#     return db_geoloc

# @router.put("/geo/{geoloc_id}", response_model=schemes.GeolocalizacionProductorOut)
# def actualizar_geo_productor(geoloc_id: int, geoloc: schemes.GeolocalizacionProductorUpdate, db: Session = Depends(get_db)):
#     db_geoloc = db.query(GeolocalizacionProductor).filter(GeolocalizacionProductor.id == geoloc_id).first()
#     if not db_geoloc:
#         raise HTTPException(status_code=404, detail="Geolocalización de productor no encontrada")
#     for key, value in geoloc.dict(exclude_unset=True).items():
#         setattr(db_geoloc, key, value)
#     db.commit()
#     db.refresh(db_geoloc)
#     return db_geoloc

# @router.delete("/geo/{geoloc_id}")
# def eliminar_geo_productor(geoloc_id: int, db: Session = Depends(get_db)):
#     db_geoloc = db.query(GeolocalizacionProductor).filter(GeolocalizacionProductor.id == geoloc_id).first()
#     if not db_geoloc:
#         raise HTTPException(status_code=404, detail="Geolocalización de productor no encontrada")
#     db.delete(db_geoloc)
#     db.commit()
#     return {"ok": True}

@router.post(
    "/consentimiento",
    response_model=schemes.ConsentimientoOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Consentimiento"]
)
def crear_consentimiento(
    consentimiento: schemes.ConsentimientoCreate,
    usuario: dict = Depends(
        requiere_rol(
            Rol.administrador,
            Rol.investigador,
            Rol.tecnico_campo
        )
    ),
    db: Session = Depends(get_db)
):
    productor = db.query(Productor).filter(
        Productor.id == consentimiento.productor_id
    ).first()

    if not productor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Productor no encontrado"
        )

    tecnico = db.query(TecnicoCampo).filter(
        TecnicoCampo.user_id == usuario["id"]
    ).first()

    rol_usuario = usuario.get("rol")

    if hasattr(rol_usuario, "value"):
        rol_usuario = rol_usuario.value

    if rol_usuario == Rol.tecnico_campo.value:

        if not tecnico:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="El usuario no tiene un perfil de técnico de campo"
            )

        asignacion = db.query(TecnicoProductor).filter(
            TecnicoProductor.tecnico_campo_id == tecnico.id,
            TecnicoProductor.productor_id == consentimiento.productor_id,
            TecnicoProductor.estado == "activo"
        ).first()

        if not asignacion:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes asignado este productor"
            )
    datos = consentimiento.dict(
        exclude={"registrado_por"},
        exclude_none=True
    )

    datos["registrado_por"] = tecnico.id if tecnico else None

    nuevo_consentimiento = Consentimiento(**datos)

    try:
        db.add(nuevo_consentimiento)
        db.commit()
        db.refresh(nuevo_consentimiento)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fue posible registrar el consentimiento"
        )

    return nuevo_consentimiento

@router.get(
    "/consentimiento",
    response_model=list[schemes.ConsentimientoOut],
    tags=["Consentimiento"],
    dependencies=[Depends(admin_o_investigador)]
)
def listar_consentimientos(
    productor_id: UUID | None = Query(None),
    db: Session = Depends(get_db)
):
    consulta = db.query(Consentimiento)

    if productor_id:
        consulta = consulta.filter(
            Consentimiento.productor_id == productor_id
        )

    return consulta.order_by(
        Consentimiento.fecha.desc()
    ).all()

@router.get(
    "/consentimiento/{consentimiento_id}",
    response_model=schemes.ConsentimientoOut,
    tags=["Consentimiento"],
    dependencies=[Depends(admin_o_investigador)]
)
def obtener_consentimiento(
    consentimiento_id: int,
    db: Session = Depends(get_db)
):
    consentimiento = db.query(Consentimiento).filter(
        Consentimiento.id == consentimiento_id
    ).first()

    if not consentimiento:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Consentimiento no encontrado"
        )

    return consentimiento

# # PerfilSocioeconomico endpoints
# @router.get("/socioeconomico", response_model=list[schemes.PerfilSocioeconomicoOut])
# def listar_perfiles_socioeconomicos(productor_id: int = Query(None), db: Session = Depends(get_db)):
#     if productor_id is not None:
#         return db.query(PerfilSocioeconomico).filter(PerfilSocioeconomico.productor_id == productor_id).all()
#     return db.query(PerfilSocioeconomico).all()

# @router.get("/socioeconomico/{perfil_id}", response_model=schemes.PerfilSocioeconomicoOut)
# def obtener_perfil_socioeconomico(perfil_id: int, db: Session = Depends(get_db)):
#     perfil = db.query(PerfilSocioeconomico).filter(PerfilSocioeconomico.id == perfil_id).first()
#     if not perfil:
#         raise HTTPException(status_code=404, detail="Perfil socioeconómico no encontrado")
#     return perfil

# @router.post("/socioeconomico", response_model=schemes.PerfilSocioeconomicoOut)
# def crear_perfil_socioeconomico(perfil: schemes.PerfilSocioeconomicoCreate, db: Session = Depends(get_db)):
#     db_perfil = PerfilSocioeconomico(**perfil.dict())
#     db.add(db_perfil)
#     db.commit()
#     db.refresh(db_perfil)
#     return db_perfil

# @router.put("/socioeconomico/{perfil_id}", response_model=schemes.PerfilSocioeconomicoOut)
# def actualizar_perfil_socioeconomico(perfil_id: int, perfil: schemes.PerfilSocioeconomicoUpdate, db: Session = Depends(get_db)):
#     db_perfil = db.query(PerfilSocioeconomico).filter(PerfilSocioeconomico.id == perfil_id).first()
#     if not db_perfil:
#         raise HTTPException(status_code=404, detail="Perfil socioeconómico no encontrado")
#     for key, value in perfil.dict(exclude_unset=True).items():
#         setattr(db_perfil, key, value)
#     db.commit()
#     db.refresh(db_perfil)
#     return db_perfil

# @router.delete("/socioeconomico/{perfil_id}")
# def eliminar_perfil_socioeconomico(perfil_id: int, db: Session = Depends(get_db)):
#     db_perfil = db.query(PerfilSocioeconomico).filter(PerfilSocioeconomico.id == perfil_id).first()
#     if not db_perfil:
#         raise HTTPException(status_code=404, detail="Perfil socioeconómico no encontrado")
#     db.delete(db_perfil)
#     db.commit()
#     return {"ok": True}


# # ELCSA endpoints
# @router.get("/elcsa", response_model=list[schemes.SeguridadAlimentariaOut])
# def listar_seguridad_alimentaria(productor_id: int = Query(None), db: Session = Depends(get_db)):
#     if productor_id is not None:
#         return db.query(SeguridadAlimentaria).filter(SeguridadAlimentaria.productor_id == productor_id).all()
#     return db.query(SeguridadAlimentaria).all()

# @router.get("/elcsa/{seguridad_id}", response_model=schemes.SeguridadAlimentariaOut)
# def obtener_seguridad_alimentaria(seguridad_id: int, db: Session = Depends(get_db)):
#     seguridad = db.query(SeguridadAlimentaria).filter(SeguridadAlimentaria.id == seguridad_id).first()
#     if not seguridad:
#         raise HTTPException(status_code=404, detail="Seguridad alimentaria no encontrada")
#     return seguridad

# @router.post("/elcsa", response_model=schemes.SeguridadAlimentariaOut)
# def crear_seguridad_alimentaria(seguridad: schemes.SeguridadAlimentariaCreate, db: Session = Depends(get_db)):
#     db_seguridad = SeguridadAlimentaria(**seguridad.dict())
#     db.add(db_seguridad)
#     db.commit()
#     db.refresh(db_seguridad)
#     return db_seguridad

# @router.put("/elcsa/{seguridad_id}", response_model=schemes.SeguridadAlimentariaOut)
# def actualizar_seguridad_alimentaria(seguridad_id: int, seguridad: schemes.SeguridadAlimentariaUpdate, db: Session = Depends(get_db)):
#     db_seguridad = db.query(SeguridadAlimentaria).filter(SeguridadAlimentaria.id == seguridad_id).first()
#     if not db_seguridad:
#         raise HTTPException(status_code=404, detail="Seguridad alimentaria no encontrada")
#     for key, value in seguridad.dict(exclude_unset=True).items():
#         setattr(db_seguridad, key, value)
#     db.commit()
#     db.refresh(db_seguridad)
#     return db_seguridad

# @router.delete("/elcsa/{seguridad_id}")
# def eliminar_seguridad_alimentaria(seguridad_id: int, db: Session = Depends(get_db)):
#     db_seguridad = db.query(SeguridadAlimentaria).filter(SeguridadAlimentaria.id == seguridad_id).first()
#     if not db_seguridad:
#         raise HTTPException(status_code=404, detail="Seguridad alimentaria no encontrada")
#     db.delete(db_seguridad)
#     db.commit()
#     return {"ok": True}


# # =================== NOTIFICACIONES ===================
# @router.get("/notificaciones", response_model=list[schemes.NotificacionOut])
# def listar_notificaciones(
#     usuario_id: int = Query(None),
#     leida: bool = Query(None),
#     limit: int = Query(100, ge=1, le=1000),
#     offset: int = Query(0, ge=0),
#     db: Session = Depends(get_db)
# ):
#     query = db.query(Notificacion)
#     if usuario_id is not None:
#         query = query.filter(Notificacion.usuario_id == usuario_id)
#     if leida is not None:
#         query = query.filter(Notificacion.leida == leida)
#     total = query.count()
#     notificaciones = query.order_by(Notificacion.fecha_envio.desc()).offset(offset).limit(limit).all()
#     return notificaciones

# @router.get("/notificaciones/{notificacion_id}", response_model=schemes.NotificacionOut)
# def obtener_notificacion(notificacion_id: int, db: Session = Depends(get_db)):
#     notificacion = db.query(Notificacion).filter(Notificacion.id == notificacion_id).first()
#     if not notificacion:
#         raise HTTPException(status_code=404, detail="Notificación no encontrada")
#     return notificacion

# @router.post("/notificaciones", response_model=schemes.NotificacionOut, status_code=201)
# def crear_notificacion(notificacion: schemes.NotificacionCreate, db: Session = Depends(get_db)):
#     db_notificacion = Notificacion(**notificacion.dict())
#     db.add(db_notificacion)
#     db.commit()
#     db.refresh(db_notificacion)
#     return db_notificacion

# @router.put("/notificaciones/{notificacion_id}", response_model=schemes.NotificacionOut)
# def actualizar_notificacion(notificacion_id: int, notificacion: schemes.NotificacionUpdate, db: Session = Depends(get_db)):
#     db_notificacion = db.query(Notificacion).filter(Notificacion.id == notificacion_id).first()
#     if not db_notificacion:
#         raise HTTPException(status_code=404, detail="Notificación no encontrada")
#     for key, value in notificacion.dict(exclude_unset=True).items():
#         setattr(db_notificacion, key, value)
#     db.commit()
#     db.refresh(db_notificacion)
#     return db_notificacion

# @router.patch("/notificaciones/{notificacion_id}/marcar_leida", response_model=schemes.NotificacionOut)
# def marcar_notificacion_leida(notificacion_id: int, db: Session = Depends(get_db)):
#     db_notificacion = db.query(Notificacion).filter(Notificacion.id == notificacion_id).first()
#     if not db_notificacion:
#         raise HTTPException(status_code=404, detail="Notificación no encontrada")
#     db_notificacion.leida = True
#     db.commit()
#     db.refresh(db_notificacion)
#     return db_notificacion

# @router.delete("/notificaciones/{notificacion_id}")
# def eliminar_notificacion(notificacion_id: int, db: Session = Depends(get_db)):
#     db_notificacion = db.query(Notificacion).filter(Notificacion.id == notificacion_id).first()
#     if not db_notificacion:
#         raise HTTPException(status_code=404, detail="Notificación no encontrada")
#     db.delete(db_notificacion)
#     db.commit()
#     return {"ok": True}

@router.post(
    "/informantes",
    response_model=schemes.InformanteOut,
    status_code=status.HTTP_201_CREATED,
    tags=["Informantes"],
    dependencies=[Depends(admin_o_investigador)]
)
def crear_informante(
    datos: schemes.InformanteCreate,
    usuario: dict = Depends(get_usuario_actual),
    db: Session = Depends(get_db)
):
    """
    Registra un informante para recopilar información
    sociocultural y tradicional relacionada con el maíz.
    """

    existente = db.query(Informante).filter(
        Informante.clave_anonima == datos.clave_anonima
    ).first()

    if existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="La clave anónima ya está registrada"
        )

    if datos.productor_id is not None:
        productor = db.query(Productor).filter(
            Productor.id == datos.productor_id
        ).first()

        if not productor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Productor no encontrado"
            )

    if datos.comunidad_id is not None:
        comunidad = db.query(Comunidad).filter(
            Comunidad.id == datos.comunidad_id
        ).first()

        if not comunidad:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Comunidad no encontrada"
            )

    if datos.consentimiento_id is not None:

        if datos.productor_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Se requiere un productor para asociar el consentimiento"
            )

        consentimiento = db.query(Consentimiento).filter(
            Consentimiento.id == datos.consentimiento_id
        ).first()

        if not consentimiento:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Consentimiento no encontrado"
            )

        if consentimiento.productor_id != datos.productor_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El consentimiento no corresponde al productor"
            )

    investigador = db.query(Investigador).filter(
        Investigador.user_id == usuario["id"]
    ).first()

    campos = datos.model_dump(
        exclude={"creado_por", "activo"},
        exclude_unset=True
    )

    campos["creado_por"] = (
        investigador.id if investigador else None
    )

    nuevo_informante = Informante(**campos)

    try:
        db.add(nuevo_informante)
        db.commit()
        db.refresh(nuevo_informante)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fue posible registrar el informante. Verifica los datos y sus relaciones."
        )

    return nuevo_informante

@router.get(
    "/informantes",
    response_model=list[schemes.InformanteOut],
    tags=["Informantes"],
    dependencies=[Depends(admin_o_investigador)]
)
def listar_informantes(
    productor_id: UUID | None = Query(None),
    comunidad_id: UUID | None = Query(None),
    activo: bool | None = Query(True),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """
    Lista informantes con filtros opcionales.
    """

    consulta = db.query(Informante)

    if productor_id is not None:
        consulta = consulta.filter(
            Informante.productor_id == productor_id
        )

    if comunidad_id is not None:
        consulta = consulta.filter(
            Informante.comunidad_id == comunidad_id
        )

    if activo is not None:
        consulta = consulta.filter(
            Informante.activo == activo
        )

    return (
        consulta
        .order_by(Informante.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

@router.get(
    "/informantes/{informante_id}",
    response_model=schemes.InformanteOut,
    tags=["Informantes"],
    dependencies=[Depends(admin_o_investigador)]
)
def obtener_informante(
    informante_id: int,
    db: Session = Depends(get_db)
):
    informante = db.query(Informante).filter(
        Informante.id == informante_id
    ).first()

    if not informante:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Informante no encontrado"
        )

    return informante

@router.patch(
    "/informantes/{informante_id}",
    response_model=schemes.InformanteOut,
    tags=["Informantes"],
    dependencies=[Depends(admin_o_investigador)]
)
def actualizar_informante(
    informante_id: int,
    datos: schemes.InformanteUpdate,
    db: Session = Depends(get_db)
):
    informante = db.query(Informante).filter(
        Informante.id == informante_id
    ).first()

    if not informante:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Informante no encontrado"
        )

    cambios = datos.model_dump(
        exclude_unset=True,
        exclude={"creado_por", "activo"}
    )

    if not cambios:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se proporcionaron campos válidos para actualizar"
        )

    productor_final = cambios.get(
        "productor_id",
        informante.productor_id
    )

    if productor_final is not None:
        productor = db.query(Productor).filter(
            Productor.id == productor_final
        ).first()

        if not productor:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Productor no encontrado"
            )

    comunidad_final = cambios.get(
        "comunidad_id",
        informante.comunidad_id
    )

    if comunidad_final is not None:
        comunidad = db.query(Comunidad).filter(
            Comunidad.id == comunidad_final
        ).first()

        if not comunidad:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Comunidad no encontrada"
            )

    consentimiento_final = cambios.get(
        "consentimiento_id",
        informante.consentimiento_id
    )

    if consentimiento_final is not None:

        if productor_final is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El consentimiento requiere un productor asociado"
            )

        consentimiento = db.query(Consentimiento).filter(
            Consentimiento.id == consentimiento_final
        ).first()

        if not consentimiento:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Consentimiento no encontrado"
            )

        if consentimiento.productor_id != productor_final:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El consentimiento no corresponde al productor"
            )

    if "clave_anonima" in cambios:
        existente = db.query(Informante).filter(
            Informante.clave_anonima == cambios["clave_anonima"],
            Informante.id != informante_id
        ).first()

        if existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="La clave anónima ya está registrada"
            )

    try:
        for campo, valor in cambios.items():
            setattr(informante, campo, valor)

        db.commit()
        db.refresh(informante)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fue posible actualizar el informante"
        )

    return informante

@router.delete(
    "/informantes/{informante_id}",
    tags=["Informantes"],
    dependencies=[Depends(solo_admin)]
)
def desactivar_informante(
    informante_id: int,
    db: Session = Depends(get_db)
):
    """
    Desactiva un informante sin eliminar físicamente
    su información de la base de datos.
    """

    informante = db.query(Informante).filter(
        Informante.id == informante_id
    ).first()

    if not informante:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Informante no encontrado"
        )

    if not informante.activo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El informante ya se encuentra desactivado"
        )

    try:
        informante.activo = False

        db.commit()
        db.refresh(informante)

    except Exception:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fue posible desactivar el informante"
        )

    return {
        "ok": True,
        "mensaje": "Informante desactivado correctamente",
        "informante_id": informante.id,
        "activo": informante.activo
    }


@router.get(
    "/practicas-agricolas",
    tags=["Practicas De Cultivo"]
)
def listar_practicas_agricolas(
    db: Session = Depends(get_db)
):
    try:
        consulta = text("""
            SELECT
                id,
                codigo,
                nombre,
                descripcion,
                tipo_id
            FROM catalogo.practica_agricola
            ORDER BY nombre ASC;
        """)

        resultado = db.execute(consulta).mappings().all()

        return {
            "total": len(resultado),
            "practicas": [dict(fila) for fila in resultado]
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al consultar el catálogo de prácticas agrícolas: {str(e)}"
        )

# ============================================================
# PRODUCTOR - PRÁCTICA AGRÍCOLA
# ============================================================

@router.post(
    "/productor-practica",
    status_code=status.HTTP_201_CREATED,
    tags=["Practicas De Cultivo"]
)
def asociar_practica_productor(
    datos: ProductorPracticaCrear,
    db: Session = Depends(get_db)
):

    # Verificar productor
    productor = db.execute(
        text("""
            SELECT id
            FROM core.productor
            WHERE id = :productor_id
        """),
        {"productor_id": datos.productor_id}
    ).first()

    if not productor:
        raise HTTPException(
            status_code=404,
            detail="Productor no encontrado."
        )

    # Verificar práctica del catálogo
    practica = db.execute(
        text("""
            SELECT id, nombre
            FROM catalogo.practica_agricola
            WHERE id = :practica_id
        """),
        {"practica_id": datos.practica_id}
    ).first()

    if not practica:
        raise HTTPException(
            status_code=404,
            detail="La práctica agrícola no existe en el catálogo."
        )

    # Verificar relación existente
    existente = db.execute(
        text("""
            SELECT 1
            FROM social.productor_practica
            WHERE productor_id = :productor_id
              AND practica_id = :practica_id
        """),
        {
            "productor_id": datos.productor_id,
            "practica_id": datos.practica_id
        }
    ).first()

    if existente:
        raise HTTPException(
            status_code=409,
            detail="El productor ya tiene asociada esta práctica agrícola."
        )

    try:
        db.execute(
            text("""
                INSERT INTO social.productor_practica (
                    productor_id,
                    practica_id
                )
                VALUES (
                    :productor_id,
                    :practica_id
                )
            """),
            {
                "productor_id": datos.productor_id,
                "practica_id": datos.practica_id
            }
        )

        db.commit()

        return {
            "mensaje": "Práctica agrícola asociada correctamente.",
            "productor_id": str(datos.productor_id),
            "practica_id": datos.practica_id,
            "nombre_practica": practica.nombre
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Error al asociar la práctica agrícola."
        )

@router.get(
    "/productor-practica/{productor_id}",
    response_model=list[ProductorPracticaRespuesta],
    tags=["Practicas De Cultivo"]
)
def listar_practicas_productor(
    productor_id: UUID,
    db: Session = Depends(get_db)
):

    productor = db.execute(
        text("""
            SELECT id
            FROM core.productor
            WHERE id = :productor_id
        """),
        {"productor_id": productor_id}
    ).first()

    if not productor:
        raise HTTPException(
            status_code=404,
            detail="Productor no encontrado."
        )

    resultado = db.execute(
        text("""
            SELECT
                pp.productor_id,
                pa.id AS practica_id,
                pa.codigo,
                pa.nombre,
                pa.descripcion,
                pa.tipo_id
            FROM social.productor_practica pp
            INNER JOIN catalogo.practica_agricola pa
                ON pp.practica_id = pa.id
            WHERE pp.productor_id = :productor_id
            ORDER BY pa.nombre ASC
        """),
        {"productor_id": productor_id}
    ).mappings().all()

    return [dict(fila) for fila in resultado]

@router.get(
    "/productor-practica",
    response_model=list[ProductorPracticaRespuesta],
    tags=["Practicas De Cultivo"]
)
def listar_todas_practicas_productores(
    db: Session = Depends(get_db)
):

    resultado = db.execute(
        text("""
            SELECT
                pp.productor_id,
                pa.id AS practica_id,
                pa.codigo,
                pa.nombre,
                pa.descripcion,
                pa.tipo_id
            FROM social.productor_practica pp
            INNER JOIN catalogo.practica_agricola pa
                ON pp.practica_id = pa.id
            ORDER BY pp.productor_id, pa.nombre
        """)
    ).mappings().all()

    return [dict(fila) for fila in resultado]

@router.put(
    "/productor-practica/{productor_id}/{practica_id}",
    tags=["Practicas De Cultivo"]
)
def actualizar_practica_productor(
    productor_id: UUID,
    practica_id: int,
    datos: ProductorPracticaActualizar,
    db: Session = Depends(get_db)
):

    # Verificar relación actual
    relacion = db.execute(
        text("""
            SELECT 1
            FROM social.productor_practica
            WHERE productor_id = :productor_id
              AND practica_id = :practica_id
        """),
        {
            "productor_id": productor_id,
            "practica_id": practica_id
        }
    ).first()

    if not relacion:
        raise HTTPException(
            status_code=404,
            detail="No se encontró la práctica asociada al productor."
        )

    # Verificar nueva práctica
    nueva_practica = db.execute(
        text("""
            SELECT id, nombre
            FROM catalogo.practica_agricola
            WHERE id = :practica_id
        """),
        {"practica_id": datos.practica_id_nueva}
    ).first()

    if not nueva_practica:
        raise HTTPException(
            status_code=404,
            detail="La nueva práctica no existe en el catálogo."
        )

    # Evitar duplicados
    duplicada = db.execute(
        text("""
            SELECT 1
            FROM social.productor_practica
            WHERE productor_id = :productor_id
              AND practica_id = :practica_id
        """),
        {
            "productor_id": productor_id,
            "practica_id": datos.practica_id_nueva
        }
    ).first()

    if duplicada:
        raise HTTPException(
            status_code=409,
            detail="El productor ya tiene asociada esa práctica."
        )

    try:
        db.execute(
            text("""
                UPDATE social.productor_practica
                SET practica_id = :nueva_practica
                WHERE productor_id = :productor_id
                  AND practica_id = :practica_id
            """),
            {
                "nueva_practica": datos.practica_id_nueva,
                "productor_id": productor_id,
                "practica_id": practica_id
            }
        )

        db.commit()

        return {
            "mensaje": "Práctica agrícola actualizada correctamente.",
            "productor_id": str(productor_id),
            "practica_anterior": practica_id,
            "practica_nueva": datos.practica_id_nueva,
            "nombre_practica": nueva_practica.nombre
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Error al actualizar la práctica agrícola."
        )

@router.delete(
    "/productor-practica/{productor_id}/{practica_id}",
    tags=["Practicas De Cultivo"]
)
def eliminar_practica_productor(
    productor_id: UUID,
    practica_id: int,
    db: Session = Depends(get_db)
):

    resultado = db.execute(
        text("""
            DELETE FROM social.productor_practica
            WHERE productor_id = :productor_id
              AND practica_id = :practica_id
        """),
        {
            "productor_id": productor_id,
            "practica_id": practica_id
        }
    )

    if resultado.rowcount == 0:
        raise HTTPException(
            status_code=404,
            detail="No se encontró la práctica asociada al productor."
        )

    db.commit()

    return {
        "mensaje": "Práctica agrícola eliminada correctamente.",
        "productor_id": str(productor_id),
        "practica_id": practica_id
    }                 