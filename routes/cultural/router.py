"""
Router: Eje Cultural
Descripción: Gestión de catálogos y registros culturales relacionados
             con el maíz nativo y los conocimientos tradicionales.

==================== CATÁLOGOS CULTURALES ====================

1. TIPO DE RITUAL AGRÍCOLA
   GET     /tipo_ritual_agricola                    → Listar tipos de rituales agrícolas.
   GET     /tipo_ritual_agricola/{ritual_id}        → Consultar un tipo de ritual agrícola.
   POST    /tipo_ritual_agricola                    → Registrar un tipo de ritual agrícola.
   DELETE  /tipo_ritual_agricola/{ritual_id}        → Eliminar un tipo de ritual agrícola.

2. TIPO DE NARRATIVA ORAL
   GET     /tipo_narrativa_oral                     → Listar tipos de narrativas orales.
   GET     /tipo_narrativa_oral/{narrativa_id}      → Consultar un tipo de narrativa oral.
   POST    /tipo_narrativa_oral                     → Registrar un tipo de narrativa oral.
   PUT     /tipo_narrativa_oral/{narrativa_id}      → Actualizar un tipo de narrativa oral.
   DELETE  /tipo_narrativa_oral/{narrativa_id}      → Eliminar un tipo de narrativa oral.

3. CATEGORÍA DE SABER AGRÍCOLA
   GET     /categoria_saber_agricola               → Listar categorías de saber agrícola.
   GET     /categoria_saber_agricola/{categoria_id} → Consultar una categoría de saber agrícola.
   POST    /categoria_saber_agricola               → Registrar una categoría de saber agrícola.
   PUT     /categoria_saber_agricola/{categoria_id} → Actualizar una categoría de saber agrícola.
   DELETE  /categoria_saber_agricola/{categoria_id} → Eliminar una categoría de saber agrícola.

4. OCASIÓN
   GET     /ocasion                                 → Listar ocasiones.
   GET     /ocasion/{ocasion_id}                    → Consultar una ocasión.
   POST    /ocasion                                 → Registrar una ocasión.
   PUT     /ocasion/{ocasion_id}                    → Actualizar una ocasión.
   DELETE  /ocasion/{ocasion_id}                    → Eliminar una ocasión.

5. MECANISMO DE TRANSMISIÓN
   GET     /mecanismo_transmision                   → Listar mecanismos de transmisión.
   GET     /mecanismo_transmision/{transmision_id}  → Consultar un mecanismo de transmisión.
   POST    /mecanismo_transmision                   → Registrar un mecanismo de transmisión.
   PUT     /mecanismo_transmision/{transmision_id}  → Actualizar un mecanismo de transmisión.
   DELETE  /mecanismo_transmision/{transmision_id}  → Eliminar un mecanismo de transmisión.

6. VÍNCULO CON EL MAÍZ
   GET     /vinculo_maiz                            → Listar vínculos con el maíz.
   GET     /vinculo_maiz/{vinculo_id}               → Consultar un vínculo con el maíz.
   POST    /vinculo_maiz                            → Registrar un vínculo con el maíz.
   PUT     /vinculo_maiz/{vinculo_id}               → Actualizar un vínculo con el maíz.
   DELETE  /vinculo_maiz/{vinculo_id}               → Eliminar un vínculo con el maíz.

==================== REGISTROS CULTURALES ====================

1. RITUALES AGRÍCOLAS
   GET     /rituales_agricolas                      → Listar rituales agrícolas.
   GET     /rituales_agricolas/{ritual_id}          → Consultar un ritual agrícola.
   POST    /rituales_agricolas                      → Registrar un ritual agrícola.
   PUT     /rituales_agricolas/{ritual_id}          → Actualizar un ritual agrícola.
   DELETE  /rituales_agricolas/{ritual_id}          → Eliminar un ritual agrícola.

2. NARRATIVAS ORALES
   GET     /narrativa                               → Listar narrativas orales.
   GET     /narrativa/{narrativa_id}                → Consultar una narrativa oral.
   POST    /narrativa                               → Registrar una narrativa oral.
   PUT     /narrativa/{narrativa_id}                → Actualizar una narrativa oral.
   DELETE  /narrativa/{narrativa_id}                → Eliminar una narrativa oral.

3. GASTRONOMÍA TRADICIONAL
   GET     /gastronomia                             → Listar registros gastronómicos tradicionales.
   GET     /gastronomia/{gastronomia_id}            → Consultar un registro gastronómico.
   POST    /gastronomia                             → Registrar gastronomía tradicional.
   PUT     /gastronomia/{gastronomia_id}            → Actualizar un registro gastronómico.
   DELETE  /gastronomia/{gastronomia_id}            → Eliminar un registro gastronómico.

4. TRANSMISIÓN DE CONOCIMIENTOS
   GET     /transmision                             → Listar transmisiones de conocimiento.
   GET     /transmision/{transmision_id}            → Consultar una transmisión de conocimiento.
   POST    /transmision                             → Registrar una transmisión de conocimiento.
   PUT     /transmision/{transmision_id}            → Actualizar una transmisión de conocimiento.
   DELETE  /transmision/{transmision_id}            → Eliminar una transmisión de conocimiento.

5. IDENTIDAD CULTURAL
   GET     /identidad                               → Listar identidades culturales.
   GET     /identidad/{identidad_id}                → Consultar una identidad cultural.
   POST    /identidad                               → Registrar una identidad cultural.
   PUT     /identidad/{identidad_id}                → Actualizar una identidad cultural.
   DELETE  /identidad/{identidad_id}               → Eliminar una identidad cultural.

6. NOMBRES DE LENGUAS ORIGINARIAS
   GET     /nombres_lenguas_originarias             → Listar nombres de lenguas originarias.
   GET     /nombres_lenguas_originarias/{nombre_id} → Consultar un nombre de lengua originaria.
   POST    /nombres_lenguas_originarias             → Registrar un nombre de lengua originaria.
   PUT     /nombres_lenguas_originarias/{nombre_id} → Actualizar un nombre de lengua originaria.
   DELETE  /nombres_lenguas_originarias/{nombre_id} → Eliminar un nombre de lengua originaria.

7. SABERES TRADICIONALES DEL MAÍZ
   GET     /saber_maiz                              → Listar saberes tradicionales.
   GET     /saber_maiz/{saber_id}                   → Consultar un saber tradicional.
   POST    /saber_maiz                              → Registrar un saber tradicional.
   PUT     /saber_maiz/{saber_id}                   → Actualizar un saber tradicional.
   DELETE  /saber_maiz/{saber_id}                  → Eliminar un saber tradicional.

==================== RESUMEN ====================

Total de catálogos: 6
Total de registros culturales: 7
Total de endpoints declarados: 59

Operaciones disponibles:
- GET     → Listar y consultar registros.
- POST    → Crear registros.
- PUT     → Actualizar registros.
- DELETE  → Eliminar registros.

Tecnologías:
- FastAPI.
- SQLAlchemy.
- PostgreSQL.
"""
from fastapi import APIRouter, Depends, HTTPException, Query

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import text
from database import get_db

from uuid import UUID
from datetime import datetime
from sqlalchemy.exc import IntegrityError

from models.cultural import GastronomiaTradicional, IdentidadCultural, NarrativaOral, NombreLenguaOriginaria, RitualAgricola, SaberTradicional, TransmisionConocimiento
from models.core import Productor, Comunidad
from models.social import Lengua
from models.germoplasma import Germoplasma
from models.cultural import TipoRitualAgricola, NarrativaOral, CategoriaSaberAgricola, Ocasion, MecanismoTransmision, VinculoMaiz, NarrativaOral, GastronomiaTradicional, GastronomiaProductor

from schemas.usuarios import Rol
from schemas.cultural import RitualAgricolaCreate, RitualAgricolaUpdate, RitualAgricolaOut, NarrativaOralCreate, NarrativaOralUpdate, NarrativaOralOut, GastronomiaTradicionalCreate, GastronomiaTradicionalUpdate, GastronomiaTradicionalOut, GastronomiaProductorCreate, GastronomiaProductorUpdate, GastronomiaProductorOut, IdentidadCulturalCreate, IdentidadCulturalOut, IdentidadCulturalUpdate, NombreLenguaOriginariaCreate, NombreLenguaOriginariaUpdate, NombreLenguaOriginariaOut, TransmisionConocimientoCreate, TransmisionConocimientoUpdate, TransmisionConocimientoOut 
from schemas.social import GastronomiaTradicionalCreate, GastronomiaTradicionalOut, GastronomiaTradicionalUpdate, NarrativaOralCreate, NarrativaOralOut, NarrativaOralUpdate, NombreLenguaOriginariaCreate, NombreLenguaOriginariaOut, NombreLenguaOriginariaUpdate, SaberTradicionalCreate, SaberTradicionalOut, SaberTradicionalUpdate
import schemas.cultural as schemes

from core.security import get_usuario_actual, requiere_rol

router = APIRouter()

admin_o_investigador = requiere_rol(
    Rol.administrador,
    Rol.investigador
)

# =================== CATALOGO: TIPO RITUAL AGRICOLA ===================
def validar_relaciones_ritual(
    db: Session,
    comunidad_id: UUID,
    tipo_ritual_agricola_id: int,
    lengua_id: int | None = None
):
    """Valida las relaciones del ritual agrícola."""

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
            status_code=404,
            detail="Comunidad no encontrada o inactiva"
        )

    tipo = (
        db.query(TipoRitualAgricola)
        .filter(
            TipoRitualAgricola.id == tipo_ritual_agricola_id
        )
        .first()
    )

    if not tipo:
        raise HTTPException(
            status_code=404,
            detail="Tipo de ritual agrícola no encontrado"
        )

    if lengua_id is not None:
        lengua = (
            db.query(Lengua)
            .filter(Lengua.id == lengua_id)
            .first()
        )

        if not lengua:
            raise HTTPException(
                status_code=404,
                detail="Lengua no encontrada"
            )


# ============================================================
# GET: LISTAR RITUALES AGRÍCOLAS
# ============================================================

@router.get(
    "/rituales_agricolas",
    response_model=list[RitualAgricolaOut],
    tags=["Rituales agrícolas"],
    dependencies=[Depends(admin_o_investigador)]
)
def listar_rituales_agricolas(
    comunidad_id: UUID | None = None,
    tipo_ritual_agricola_id: int | None = None,
    esta_vigente: bool | None = None,
    db: Session = Depends(get_db)
):

    consulta = db.query(RitualAgricola)

    if comunidad_id is not None:
        consulta = consulta.filter(
            RitualAgricola.comunidad_id == comunidad_id
        )

    if tipo_ritual_agricola_id is not None:
        consulta = consulta.filter(
            RitualAgricola.tipo_ritual_agricola_id
            == tipo_ritual_agricola_id
        )

    if esta_vigente is not None:
        consulta = consulta.filter(
            RitualAgricola.esta_vigente == esta_vigente
        )

    return consulta.order_by(
        RitualAgricola.id.desc()
    ).all()


# ============================================================
# GET: CONSULTAR RITUAL POR ID
# ============================================================

@router.get(
    "/rituales_agricolas/{ritual_id}",
    response_model=RitualAgricolaOut,
    tags=["Rituales agrícolas"],
    dependencies=[Depends(admin_o_investigador)]
)
def obtener_ritual_agricola(
    ritual_id: int,
    db: Session = Depends(get_db)
):

    ritual = (
        db.query(RitualAgricola)
        .filter(RitualAgricola.id == ritual_id)
        .first()
    )

    if not ritual:
        raise HTTPException(
            status_code=404,
            detail="Ritual agrícola no encontrado"
        )

    return ritual


# ============================================================
# POST: REGISTRAR RITUAL AGRÍCOLA
# ============================================================

@router.post(
    "/rituales_agricolas",
    response_model=RitualAgricolaOut,
    status_code=201,
    tags=["Rituales agrícolas"],
    dependencies=[Depends(admin_o_investigador)]
)
def crear_ritual_agricola(
    ritual: RitualAgricolaCreate,
    db: Session = Depends(get_db),
    usuario: dict = Depends(get_usuario_actual)
):

    validar_relaciones_ritual(
        db=db,
        comunidad_id=ritual.comunidad_id,
        tipo_ritual_agricola_id=ritual.tipo_ritual_agricola_id,
        lengua_id=ritual.lengua_id
    )

    datos = ritual.model_dump(
        exclude_unset=True,
        exclude={"registrado_por"}
    )

    datos["registrado_por"] = (
        usuario.get("nombre_completo")
        or usuario.get("username")
        or str(usuario["id"])
    )[:150]

    db_ritual = RitualAgricola(**datos)

    try:
        db.add(db_ritual)
        db.commit()
        db.refresh(db_ritual)

        return db_ritual

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail="No fue posible registrar el ritual agrícola. Verifica los datos."
        )


# ============================================================
# PATCH / PUT: ACTUALIZAR RITUAL AGRÍCOLA
# ============================================================

@router.patch(
    "/rituales_agricolas/{ritual_id}",
    response_model=RitualAgricolaOut,
    tags=["Rituales agrícolas"],
    dependencies=[Depends(admin_o_investigador)]
)
@router.put(
    "/rituales_agricolas/{ritual_id}",
    response_model=RitualAgricolaOut,
    tags=["Rituales agrícolas"],
    dependencies=[Depends(admin_o_investigador)]
)
def actualizar_ritual_agricola(
    ritual_id: int,
    ritual: RitualAgricolaUpdate,
    db: Session = Depends(get_db)
):

    db_ritual = (
        db.query(RitualAgricola)
        .filter(RitualAgricola.id == ritual_id)
        .first()
    )

    if not db_ritual:
        raise HTTPException(
            status_code=404,
            detail="Ritual agrícola no encontrado"
        )

    datos = ritual.model_dump(exclude_unset=True)

    # El responsable original no se modifica desde el cliente.
    datos.pop("registrado_por", None)

    # Recuperar valores finales.
    comunidad_id = datos.get(
        "comunidad_id",
        db_ritual.comunidad_id
    )

    tipo_id = datos.get(
        "tipo_ritual_agricola_id",
        db_ritual.tipo_ritual_agricola_id
    )

    lengua_id = datos.get(
        "lengua_id",
        db_ritual.lengua_id
    )

    nombre = datos.get("nombre", db_ritual.nombre)
    descripcion = datos.get(
        "descripcion",
        db_ritual.descripcion
    )

    # Validar campos obligatorios.
    if (
        comunidad_id is None
        or tipo_id is None
        or not nombre
        or not nombre.strip()
        or not descripcion
        or not descripcion.strip()
    ):
        raise HTTPException(
            status_code=422,
            detail="Comunidad, tipo de ritual, nombre y descripción son obligatorios."
        )

    validar_relaciones_ritual(
        db=db,
        comunidad_id=comunidad_id,
        tipo_ritual_agricola_id=tipo_id,
        lengua_id=lengua_id
    )

    for campo, valor in datos.items():
        setattr(db_ritual, campo, valor)

    db_ritual.updated_at = datetime.utcnow()

    try:
        db.commit()
        db.refresh(db_ritual)

        return db_ritual

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail="No fue posible actualizar el ritual agrícola."
        )


# ============================================================
# DELETE: ELIMINAR RITUAL AGRÍCOLA
# ============================================================

@router.delete(
    "/rituales_agricolas/{ritual_id}",
    tags=["Rituales agrícolas"],
    dependencies=[Depends(admin_o_investigador)]
)
def eliminar_ritual_agricola(
    ritual_id: int,
    db: Session = Depends(get_db)
):

    db_ritual = (
        db.query(RitualAgricola)
        .filter(RitualAgricola.id == ritual_id)
        .first()
    )

    if not db_ritual:
        raise HTTPException(
            status_code=404,
            detail="Ritual agrícola no encontrado"
        )

    db.delete(db_ritual)
    db.commit()

    return {
        "ok": True,
        "mensaje": "Ritual agrícola eliminado correctamente",
        "id": ritual_id
    }
    
# =================== CATALOGO: TIPO NARRATIVA ORAL ===================
def validar_relaciones_narrativa(
    db,
    comunidad_id: UUID,
    productor_id: UUID,
    tipo_narrativa_oral_id: int,
    lengua_id: int | None = None,
    vinculo_maiz_id: int | None = None
):
    # Validar comunidad
    comunidad = db.query(Comunidad).filter(
        Comunidad.id == comunidad_id
    ).first()

    if not comunidad:
        raise HTTPException(
            status_code=404,
            detail="La comunidad indicada no existe."
        )

    # Validar productor
    productor = db.query(Productor).filter(
        Productor.id == productor_id
    ).first()

    if not productor:
        raise HTTPException(
            status_code=404,
            detail="El productor indicado no existe."
        )

    # Validar tipo de narrativa
    tipo = db.execute(
        text("""
            SELECT 1
            FROM catalogo.tipo_narrativa_oral
            WHERE id = :id
        """),
        {"id": tipo_narrativa_oral_id}
    ).first()

    if not tipo:
        raise HTTPException(
            status_code=404,
            detail="El tipo de narrativa oral indicado no existe."
        )

    # Validar lengua
    if lengua_id is not None:
        lengua = db.query(Lengua).filter(
            Lengua.id == lengua_id
        ).first()

        if not lengua:
            raise HTTPException(
                status_code=404,
                detail="La lengua indicada no existe."
            )

    # Validar vínculo con el maíz
    if vinculo_maiz_id is not None:
        vinculo = db.execute(
            text("""
                SELECT 1
                FROM catalogo.vinculo_maiz
                WHERE id = :id
            """),
            {"id": vinculo_maiz_id}
        ).first()

        if not vinculo:
            raise HTTPException(
                status_code=404,
                detail="El vínculo con el maíz indicado no existe."
            )


# ----------------------------------------------------------
# GET: Listar narrativas orales
# ----------------------------------------------------------

@router.get(
    "/narrativas_orales",
    response_model=list[NarrativaOralOut],
    tags=["Narrativa oral"]
)
def listar_narrativas_orales(
    comunidad_id: UUID | None = None,
    productor_id: UUID | None = None,
    tipo_narrativa_oral_id: int | None = None,
    esta_vigente: bool | None = None,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    consulta = db.query(NarrativaOral)

    if comunidad_id:
        consulta = consulta.filter(
            NarrativaOral.comunidad_id == comunidad_id
        )

    if productor_id:
        consulta = consulta.filter(
            NarrativaOral.productor_id == productor_id
        )

    if tipo_narrativa_oral_id is not None:
        consulta = consulta.filter(
            NarrativaOral.tipo_narrativa_oral_id == tipo_narrativa_oral_id
        )

    if esta_vigente is not None:
        consulta = consulta.filter(
            NarrativaOral.esta_vigente == esta_vigente
        )

    return consulta.order_by(
        NarrativaOral.id.desc()
    ).all()


# ----------------------------------------------------------
# GET: Obtener narrativa por ID
# ----------------------------------------------------------

@router.get(
    "/narrativas_orales/{narrativa_id}",
    response_model=NarrativaOralOut,
    tags=["Narrativa oral"]
)
def obtener_narrativa_oral(
    narrativa_id: int,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    narrativa = db.query(NarrativaOral).filter(
        NarrativaOral.id == narrativa_id
    ).first()

    if not narrativa:
        raise HTTPException(
            status_code=404,
            detail="Narrativa oral no encontrada."
        )

    return narrativa


# ----------------------------------------------------------
# POST: Registrar narrativa oral
# ----------------------------------------------------------

@router.post(
    "/narrativas_orales",
    response_model=NarrativaOralOut,
    status_code=201,
    tags=["Narrativa oral"]
)
def crear_narrativa_oral(
    datos: NarrativaOralCreate,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    validar_relaciones_narrativa(
        db=db,
        comunidad_id=datos.comunidad_id,
        productor_id=datos.productor_id,
        tipo_narrativa_oral_id=datos.tipo_narrativa_oral_id,
        lengua_id=datos.lengua_id,
        vinculo_maiz_id=datos.vinculo_maiz_id
    )

    try:
        nueva_narrativa = NarrativaOral(
            **datos.model_dump(),
            registrado_por=str(usuario_actual.id)
        )

        db.add(nueva_narrativa)
        db.commit()
        db.refresh(nueva_narrativa)

        return nueva_narrativa

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="No fue posible registrar la narrativa oral. Verifica los datos relacionados."
        )


# ----------------------------------------------------------
# PATCH: Actualizar narrativa oral
# ----------------------------------------------------------

@router.patch(
    "/narrativas_orales/{narrativa_id}",
    response_model=NarrativaOralOut,
    tags=["Narrativa oral"]
)
def actualizar_narrativa_oral(
    narrativa_id: int,
    datos: NarrativaOralUpdate,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    narrativa = db.query(NarrativaOral).filter(
        NarrativaOral.id == narrativa_id
    ).first()

    if not narrativa:
        raise HTTPException(
            status_code=404,
            detail="Narrativa oral no encontrada."
        )

    cambios = datos.model_dump(exclude_unset=True)

    comunidad_id = cambios.get(
        "comunidad_id",
        narrativa.comunidad_id
    )

    productor_id = cambios.get(
        "productor_id",
        narrativa.productor_id
    )

    tipo_id = cambios.get(
        "tipo_narrativa_oral_id",
        narrativa.tipo_narrativa_oral_id
    )

    lengua_id = cambios.get(
        "lengua_id",
        narrativa.lengua_id
    )

    vinculo_id = cambios.get(
        "vinculo_maiz_id",
        narrativa.vinculo_maiz_id
    )

    resumen = cambios.get(
        "contenido_resumen",
        narrativa.contenido_resumen
    )

    if resumen is None or not resumen.strip():
        raise HTTPException(
            status_code=400,
            detail="El resumen de la narrativa es obligatorio."
        )

    validar_relaciones_narrativa(
        db=db,
        comunidad_id=comunidad_id,
        productor_id=productor_id,
        tipo_narrativa_oral_id=tipo_id,
        lengua_id=lengua_id,
        vinculo_maiz_id=vinculo_id
    )

    try:
        for campo, valor in cambios.items():
            setattr(narrativa, campo, valor)

        narrativa.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(narrativa)

        return narrativa

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="No fue posible actualizar la narrativa oral."
        )


# ----------------------------------------------------------
# DELETE: Eliminar narrativa oral
# ----------------------------------------------------------

@router.delete(
    "/narrativas_orales/{narrativa_id}",
    tags=["Narrativa oral"]
)
def eliminar_narrativa_oral(
    narrativa_id: int,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    narrativa = db.query(NarrativaOral).filter(
        NarrativaOral.id == narrativa_id
    ).first()

    if not narrativa:
        raise HTTPException(
            status_code=404,
            detail="Narrativa oral no encontrada."
        )

    db.delete(narrativa)
    db.commit()

    return {
        "mensaje": "Narrativa oral eliminada correctamente.",
        "id": narrativa_id
    }

# # =================== CATALOGO: CATEGORIA SABER AGRICOLA ===================
# @router.get("/categoria_saber_agricola")
# def listar_categoria_saber_agricola(
#     limit: int = Query(100, ge=1, le=1000),
#     offset: int = Query(0, ge=0),
#     db: Session = Depends(get_db)
# ):
#     query = db.query(CategoriaSaberAgricola)
#     total = query.count()
#     categorias = query.offset(offset).limit(limit).all()
#     return {"count": total, "results": categorias}

# @router.get("/categoria_saber_agricola/{categoria_id}", response_model=schemes.CategoriaSaberAgricola)
# def obtener_categoria_saber_agricola(categoria_id: int, db: Session = Depends(get_db)):
#     categoria = db.query(CategoriaSaberAgricola).filter(CategoriaSaberAgricola.id == categoria_id).first()
#     if not categoria:
#         raise HTTPException(status_code=404, detail="Categoría de saber agrícola no encontrada")
#     return categoria

# @router.post("/categoria_saber_agricola", response_model=schemes.CategoriaSaberAgricola)
# def crear_categoria_saber_agricola(categoria: schemes.CategoriaSaberAgricolaCreate, db: Session = Depends(get_db)):
#     db_categoria = CategoriaSaberAgricola(**categoria.dict())
#     db.add(db_categoria)
#     db.commit()
#     db.refresh(db_categoria)
#     return db_categoria

# @router.put("/categoria_saber_agricola/{categoria_id}", response_model=schemes.CategoriaSaberAgricola)
# def actualizar_categoria_saber_agricola(categoria_id: int, categoria: schemes.CategoriaSaberAgricolaCreate, db: Session = Depends(get_db)):
#     db_categoria = db.query(CategoriaSaberAgricola).filter(CategoriaSaberAgricola.id == categoria_id).first()
#     if not db_categoria:
#         raise HTTPException(status_code=404, detail="Categoría de saber agrícola no encontrada")
#     for key, value in categoria.dict().items():
#         setattr(db_categoria, key, value)
#     db.commit()
#     db.refresh(db_categoria)
#     return db_categoria

# @router.delete("/categoria_saber_agricola/{categoria_id}")
# def eliminar_categoria_saber_agricola(categoria_id: int, db: Session = Depends(get_db)):
#     db_categoria = db.query(CategoriaSaberAgricola).filter(CategoriaSaberAgricola.id == categoria_id).first()
#     if not db_categoria:
#         raise HTTPException(status_code=404, detail="Categoría de saber agrícola no encontrada")
#     db.delete(db_categoria)
#     db.commit()
#     return {"ok": True}

# # =================== CATALOGO: OCASION ===================
# from fastapi import Query

# @router.get("/ocasion")
# def listar_ocasion(
#     limit: int = Query(100, ge=1, le=1000),
#     offset: int = Query(0, ge=0),
#     db: Session = Depends(get_db)
# ):
#     query = db.query(Ocasion)
#     total = query.count()
#     ocasiones = query.offset(offset).limit(limit).all()
#     return {"count": total, "results": ocasiones}

# @router.get("/ocasion/{ocasion_id}", response_model=schemes.Ocasion)
# def obtener_ocasion(ocasion_id: int, db: Session = Depends(get_db)):
#     ocasion = db.query(Ocasion).filter(Ocasion.id == ocasion_id).first()
#     if not ocasion:
#         raise HTTPException(status_code=404, detail="Ocasión no encontrada")
#     return ocasion

# @router.post("/ocasion", response_model=schemes.Ocasion)
# def crear_ocasion(ocasion: schemes.OcasionCreate, db: Session = Depends(get_db)):
#     db_ocasion = Ocasion(**ocasion.dict())
#     db.add(db_ocasion)
#     db.commit()
#     db.refresh(db_ocasion)
#     return db_ocasion

# @router.put("/ocasion/{ocasion_id}", response_model=schemes.Ocasion)
# def actualizar_ocasion(ocasion_id: int, ocasion: schemes.OcasionCreate, db: Session = Depends(get_db)):
#     db_ocasion = db.query(Ocasion).filter(Ocasion.id == ocasion_id).first()
#     if not db_ocasion:
#         raise HTTPException(status_code=404, detail="Ocasión no encontrada")
#     for key, value in ocasion.dict().items():
#         setattr(db_ocasion, key, value)
#     db.commit()
#     db.refresh(db_ocasion)
#     return db_ocasion

# @router.delete("/ocasion/{ocasion_id}")
# def eliminar_ocasion(ocasion_id: int, db: Session = Depends(get_db)):
#     db_ocasion = db.query(Ocasion).filter(Ocasion.id == ocasion_id).first()
#     if not db_ocasion:
#         raise HTTPException(status_code=404, detail="Ocasión no encontrada")
#     db.delete(db_ocasion)
#     db.commit()
#     return {"ok": True}

# # ===================CATALOGO: MECANISMO TRANSMISION ===================e2
def validar_relaciones_transmision(datos, db: Session):

    if datos.productor_id is not None:
        productor = db.query(Productor).filter(
            Productor.id == datos.productor_id
        ).first()

        if not productor:
            raise HTTPException(
                status_code=404,
                detail="Productor no encontrado"
            )

    if datos.mecanismo_transmision_id is not None:
        mecanismo = db.query(MecanismoTransmision).filter(
            MecanismoTransmision.id == datos.mecanismo_transmision_id
        ).first()

        if not mecanismo:
            raise HTTPException(
                status_code=404,
                detail="Mecanismo de transmisión no encontrado"
            )


@router.get(
    "/transmision",
    response_model=list[TransmisionConocimientoOut],
    tags=["Transmision Conocimento"],
    dependencies=[Depends(admin_o_investigador)]
)
def listar_transmisiones_conocimiento(
    productor_id: UUID | None = Query(None),
    mecanismo_transmision_id: int | None = Query(None),
    db: Session = Depends(get_db)
):
    consulta = db.query(TransmisionConocimiento)

    if productor_id is not None:
        consulta = consulta.filter(
            TransmisionConocimiento.productor_id == productor_id
        )

    if mecanismo_transmision_id is not None:
        consulta = consulta.filter(
            TransmisionConocimiento.mecanismo_transmision_id
            == mecanismo_transmision_id
        )

    return consulta.order_by(
        TransmisionConocimiento.id.desc()
    ).all()


@router.get(
    "/transmision/{transmision_id}",
    response_model=TransmisionConocimientoOut,
    tags=["Transmision Conocimento"],
    dependencies=[Depends(admin_o_investigador)]
)
def obtener_transmision_conocimiento(
    transmision_id: int,
    db: Session = Depends(get_db)
):
    registro = db.query(TransmisionConocimiento).filter(
        TransmisionConocimiento.id == transmision_id
    ).first()

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Transmisión de conocimiento no encontrada"
        )

    return registro


@router.post(
    "/transmision",
    response_model=TransmisionConocimientoOut,
    tags=["Transmision Conocimento"],
    status_code=201,
    dependencies=[Depends(admin_o_investigador)]
)
def crear_transmision_conocimiento(
    datos: TransmisionConocimientoCreate,
    db: Session = Depends(get_db)
):
    validar_relaciones_transmision(datos, db)

    registro = TransmisionConocimiento(
        **datos.model_dump(exclude_unset=True)
    )

    db.add(registro)

    try:
        db.commit()
        db.refresh(registro)
        return registro

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="No fue posible registrar la transmisión de conocimiento"
        )


@router.put(
    "/transmision/{transmision_id}",
    response_model=TransmisionConocimientoOut,
    tags=["Transmision Conocimento"],
    dependencies=[Depends(admin_o_investigador)]
)
def actualizar_transmision_conocimiento(
    transmision_id: int,
    datos: TransmisionConocimientoUpdate,
    db: Session = Depends(get_db)
):
    registro = db.query(TransmisionConocimiento).filter(
        TransmisionConocimiento.id == transmision_id
    ).first()

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Transmisión de conocimiento no encontrada"
        )

    cambios = datos.model_dump(exclude_unset=True)

    validar_relaciones_transmision(datos, db)

    for campo, valor in cambios.items():
        setattr(registro, campo, valor)

    try:
        db.commit()
        db.refresh(registro)
        return registro

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="No fue posible actualizar la transmisión de conocimiento"
        )


@router.delete(
    "/transmision/{transmision_id}",
    tags=["Transmision Conocimento"],
    dependencies=[Depends(admin_o_investigador)]
)
def eliminar_transmision_conocimiento(
    transmision_id: int,
    db: Session = Depends(get_db)
):
    registro = db.query(TransmisionConocimiento).filter(
        TransmisionConocimiento.id == transmision_id
    ).first()

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Transmisión de conocimiento no encontrada"
        )

    db.delete(registro)
    db.commit()

    return {
        "mensaje": "Transmisión de conocimiento eliminada correctamente",
        "id": transmision_id
    }

# # =================== VINCULO MAIZ ===================
# @router.get("/vinculo_maiz")
# def listar_vinculo_maiz(
#     limit: int = Query(100, ge=1, le=1000),
#     offset: int = Query(0, ge=0),
#     db: Session = Depends(get_db)
# ):
#     query = db.query(VinculoMaiz)
#     total = query.count()
#     vinculos = query.offset(offset).limit(limit).all()
#     return {"count": total, "results": vinculos}

# @router.get("/vinculo_maiz/{vinculo_id}", response_model=schemes.VinculoMaiz)
# def obtener_vinculo_maiz(vinculo_id: int, db: Session = Depends(get_db)):
#     vinculo = db.query(VinculoMaiz).filter(VinculoMaiz.id == vinculo_id).first()
#     if not vinculo:
#         raise HTTPException(status_code=404, detail="Vínculo con el maíz no encontrado")
#     return vinculo

# @router.post("/vinculo_maiz", response_model=schemes.VinculoMaiz)
# def crear_vinculo_maiz(vinculo: schemes.VinculoMaizCreate, db: Session = Depends(get_db)):
#     db_vinculo = VinculoMaiz(**vinculo.dict())
#     db.add(db_vinculo)
#     db.commit()
#     db.refresh(db_vinculo)
#     return db_vinculo

# @router.put("/vinculo_maiz/{vinculo_id}", response_model=schemes.VinculoMaiz)
# def actualizar_vinculo_maiz(vinculo_id: int, vinculo: schemes.VinculoMaizCreate, db: Session = Depends(get_db)):
#     db_vinculo = db.query(VinculoMaiz).filter(VinculoMaiz.id == vinculo_id).first()
#     if not db_vinculo:
#         raise HTTPException(status_code=404, detail="Vínculo con el maíz no encontrado")
#     for key, value in vinculo.dict().items():
#         setattr(db_vinculo, key, value)
#     db.commit()
#     db.refresh(db_vinculo)
#     return db_vinculo

# @router.delete("/vinculo_maiz/{vinculo_id}")
# def eliminar_vinculo_maiz(vinculo_id: int, db: Session = Depends(get_db)):
#     db_vinculo = db.query(VinculoMaiz).filter(VinculoMaiz.id == vinculo_id).first()
#     if not db_vinculo:
#         raise HTTPException(status_code=404, detail="Vínculo con el maíz no encontrado")
#     db.delete(db_vinculo)
#     db.commit()
#     return {"ok": True}


# # RitualAgricola CRUD inline
# @router.get("/rituales_agricolas", response_model=list[RitualAgricolaOut])
# def listar_rituales_agricolas(db: Session = Depends(get_db)):
#     return db.query(RitualAgricola).all()

# @router.get("/rituales_agricolas/{ritual_id}", response_model=RitualAgricolaOut)
# def obtener_ritual_agricola(ritual_id: int, db: Session = Depends(get_db)):
#     ritual = db.query(RitualAgricola).filter(RitualAgricola.id == ritual_id).first()
#     if not ritual:
#         raise HTTPException(status_code=404, detail="Ritual agrícola no encontrado")
#     return ritual

# @router.post("/rituales_agricolas", response_model=RitualAgricolaOut)
# def crear_ritual_agricola(ritual: RitualAgricolaCreate, db: Session = Depends(get_db)):
#     db_ritual = RitualAgricola(**ritual.dict())
#     db.add(db_ritual)
#     db.commit()
#     db.refresh(db_ritual)
#     return db_ritual

# @router.put("/rituales_agricolas/{ritual_id}", response_model=RitualAgricolaOut)
# def actualizar_ritual_agricola(ritual_id: int, ritual: RitualAgricolaUpdate, db: Session = Depends(get_db)):
#     db_ritual = db.query(RitualAgricola).filter(RitualAgricola.id == ritual_id).first()
#     if not db_ritual:
#         raise HTTPException(status_code=404, detail="Ritual agrícola no encontrado")
#     for key, value in ritual.dict(exclude_unset=True).items():
#         setattr(db_ritual, key, value)
#     db.commit()
#     db.refresh(db_ritual)
#     return db_ritual

# @router.delete("/rituales_agricolas/{ritual_id}")
# def eliminar_ritual_agricola(ritual_id: int, db: Session = Depends(get_db)):
#     db_ritual = db.query(RitualAgricola).filter(RitualAgricola.id == ritual_id).first()
#     if not db_ritual:
#         raise HTTPException(status_code=404, detail="Ritual agrícola no encontrado")
#     db.delete(db_ritual)
#     db.commit()
#     return {"ok": True}

# # =================== CULTURAL: NARRATIVA ORAL ===================
# @router.get("/narrativa", response_model=list[NarrativaOralOut])
# def listar_narrativas_orales(productor_id: int = None, db: Session = Depends(get_db)):
#     if productor_id is not None:
#         return db.query(NarrativaOral).filter(NarrativaOral.productor_id == productor_id).all()
#     return db.query(NarrativaOral).all()

# @router.get("/narrativa/{narrativa_id}", response_model=NarrativaOralOut)
# def obtener_narrativa_oral(narrativa_id: int, db: Session = Depends(get_db)):
#     narrativa = db.query(NarrativaOral).filter(NarrativaOral.id == narrativa_id).first()
#     if not narrativa:
#         raise HTTPException(status_code=404, detail="Narrativa oral no encontrada")
#     return narrativa

# @router.post("/narrativa", response_model=NarrativaOralOut)
# def crear_narrativa_oral(narrativa: NarrativaOralCreate, db: Session = Depends(get_db)):
#     db_narrativa = NarrativaOral(**narrativa.dict())
#     db.add(db_narrativa)
#     db.commit()
#     db.refresh(db_narrativa)
#     return db_narrativa

# @router.put("/narrativa/{narrativa_id}", response_model=NarrativaOralOut)
# def actualizar_narrativa_oral(narrativa_id: int, narrativa: NarrativaOralUpdate, db: Session = Depends(get_db)):
#     db_narrativa = db.query(NarrativaOral).filter(NarrativaOral.id == narrativa_id).first()
#     if not db_narrativa:
#         raise HTTPException(status_code=404, detail="Narrativa oral no encontrada")
#     for key, value in narrativa.dict(exclude_unset=True).items():
#         setattr(db_narrativa, key, value)
#     db.commit()
#     db.refresh(db_narrativa)
#     return db_narrativa

# @router.delete("/narrativa/{narrativa_id}")
# def eliminar_narrativa_oral(narrativa_id: int, db: Session = Depends(get_db)):
#     db_narrativa = db.query(NarrativaOral).filter(NarrativaOral.id == narrativa_id).first()
#     if not db_narrativa:
#         raise HTTPException(status_code=404, detail="Narrativa oral no encontrada")
#     db.delete(db_narrativa)
#     db.commit()
#     return {"ok": True}

# # ================== CULTURAL: GASTRONOMÍA TRADICIONAL ===================
def validar_relaciones_gastronomia(
    db,
    comunidad_id: UUID,
    lengua_id: int | None = None,
    uso_maiz_id: int | None = None,
    ocasion_id: int | None = None
):
    comunidad = db.query(Comunidad).filter(
        Comunidad.id == comunidad_id
    ).first()

    if not comunidad:
        raise HTTPException(
            status_code=404,
            detail="La comunidad indicada no existe."
        )

    if lengua_id is not None:
        resultado = db.execute(
            text("SELECT 1 FROM catalogo.lengua WHERE id = :id"),
            {"id": lengua_id}
        ).first()

        if not resultado:
            raise HTTPException(
                status_code=404,
                detail="La lengua indicada no existe."
            )

    if uso_maiz_id is not None:
        resultado = db.execute(
            text("SELECT 1 FROM catalogo.uso_maiz WHERE id = :id"),
            {"id": uso_maiz_id}
        ).first()

        if not resultado:
            raise HTTPException(
                status_code=404,
                detail="El uso del maíz indicado no existe."
            )

    if ocasion_id is not None:
        resultado = db.execute(
            text("SELECT 1 FROM catalogo.evento_contexto WHERE id = :id"),
            {"id": ocasion_id}
        ).first()

        if not resultado:
            raise HTTPException(
                status_code=404,
                detail="La ocasión indicada no existe."
            )


# ----------------------------------------------------------
# GET: Listar platillos
# ----------------------------------------------------------

@router.get(
    "/gastronomia",
    response_model=list[GastronomiaTradicionalOut],
    tags=["Gastronomía tradicional"]
)
def listar_gastronomia(
    comunidad_id: UUID | None = None,
    uso_maiz_id: int | None = None,
    ocasion_id: int | None = None,
    esta_vigente: bool | None = None,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    consulta = db.query(GastronomiaTradicional)

    if comunidad_id is not None:
        consulta = consulta.filter(
            GastronomiaTradicional.comunidad_id == comunidad_id
        )

    if uso_maiz_id is not None:
        consulta = consulta.filter(
            GastronomiaTradicional.uso_maiz_id == uso_maiz_id
        )

    if ocasion_id is not None:
        consulta = consulta.filter(
            GastronomiaTradicional.ocasion_id == ocasion_id
        )

    if esta_vigente is not None:
        consulta = consulta.filter(
            GastronomiaTradicional.esta_vigente == esta_vigente
        )

    return consulta.order_by(
        GastronomiaTradicional.id.desc()
    ).all()


# ----------------------------------------------------------
# GET: Obtener platillo por ID
# ----------------------------------------------------------

@router.get(
    "/gastronomia/{gastronomia_id}",
    response_model=GastronomiaTradicionalOut,
    tags=["Gastronomía tradicional"]
)
def obtener_gastronomia(
    gastronomia_id: int,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    gastronomia = db.query(GastronomiaTradicional).filter(
        GastronomiaTradicional.id == gastronomia_id
    ).first()

    if not gastronomia:
        raise HTTPException(
            status_code=404,
            detail="Registro gastronómico no encontrado."
        )

    return gastronomia


# ----------------------------------------------------------
# POST: Registrar platillo
# ----------------------------------------------------------

@router.post(
    "/gastronomia",
    response_model=GastronomiaTradicionalOut,
    status_code=201,
    tags=["Gastronomía tradicional"]
)
def crear_gastronomia(
    datos: GastronomiaTradicionalCreate,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    if not datos.nombre_platillo.strip():
        raise HTTPException(
            status_code=400,
            detail="El nombre del platillo es obligatorio."
        )

    validar_relaciones_gastronomia(
        db=db,
        comunidad_id=datos.comunidad_id,
        lengua_id=datos.lengua_id,
        uso_maiz_id=datos.uso_maiz_id,
        ocasion_id=datos.ocasion_id
    )

    try:
        nuevo = GastronomiaTradicional(
            **datos.model_dump(),
            registrado_por=str(usuario_actual.id)
        )

        db.add(nuevo)
        db.commit()
        db.refresh(nuevo)

        return nuevo

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="No fue posible registrar el platillo. Verifica los datos relacionados."
        )


# ----------------------------------------------------------
# PATCH: Actualizar platillo
# ----------------------------------------------------------

@router.patch(
    "/gastronomia/{gastronomia_id}",
    response_model=GastronomiaTradicionalOut,
    tags=["Gastronomía tradicional"]
)
def actualizar_gastronomia(
    gastronomia_id: int,
    datos: GastronomiaTradicionalUpdate,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    gastronomia = db.query(GastronomiaTradicional).filter(
        GastronomiaTradicional.id == gastronomia_id
    ).first()

    if not gastronomia:
        raise HTTPException(
            status_code=404,
            detail="Registro gastronómico no encontrado."
        )

    cambios = datos.model_dump(exclude_unset=True)

    nombre = cambios.get(
        "nombre_platillo",
        gastronomia.nombre_platillo
    )

    if nombre is None or not nombre.strip():
        raise HTTPException(
            status_code=400,
            detail="El nombre del platillo es obligatorio."
        )

    validar_relaciones_gastronomia(
        db=db,
        comunidad_id=cambios.get(
            "comunidad_id",
            gastronomia.comunidad_id
        ),
        lengua_id=cambios.get(
            "lengua_id",
            gastronomia.lengua_id
        ),
        uso_maiz_id=cambios.get(
            "uso_maiz_id",
            gastronomia.uso_maiz_id
        ),
        ocasion_id=cambios.get(
            "ocasion_id",
            gastronomia.ocasion_id
        )
    )

    try:
        for campo, valor in cambios.items():
            setattr(gastronomia, campo, valor)

        gastronomia.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(gastronomia)

        return gastronomia

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="No fue posible actualizar el registro gastronómico."
        )


# ----------------------------------------------------------
# DELETE: Eliminar platillo
# ----------------------------------------------------------

@router.delete(
    "/gastronomia/{gastronomia_id}",
    tags=["Gastronomía tradicional"]
)
def eliminar_gastronomia(
    gastronomia_id: int,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    gastronomia = db.query(GastronomiaTradicional).filter(
        GastronomiaTradicional.id == gastronomia_id
    ).first()

    if not gastronomia:
        raise HTTPException(
            status_code=404,
            detail="Registro gastronómico no encontrado."
        )

    db.delete(gastronomia)
    db.commit()

    return {
        "mensaje": "Registro gastronómico eliminado correctamente.",
        "id": gastronomia_id
    }

# ==========================================================
# RELACIÓN GASTRONOMÍA - PRODUCTOR
# ==========================================================

# ----------------------------------------------------------
# GET: Consultar productores de un platillo
# ----------------------------------------------------------

@router.get(
    "/gastronomia/{gastronomia_id}/productores",
    response_model=list[GastronomiaProductorOut],
    tags=["Gastronomía tradicional"]
)
def listar_productores_gastronomia(
    gastronomia_id: int,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    gastronomia = db.query(GastronomiaTradicional).filter(
        GastronomiaTradicional.id == gastronomia_id
    ).first()

    if not gastronomia:
        raise HTTPException(
            status_code=404,
            detail="Registro gastronómico no encontrado."
        )

    return db.query(GastronomiaProductor).filter(
        GastronomiaProductor.gastronomia_id == gastronomia_id
    ).all()


# ----------------------------------------------------------
# POST: Asociar productor a un platillo
# ----------------------------------------------------------

@router.post(
    "/gastronomia/productores",
    response_model=GastronomiaProductorOut,
    status_code=201,
    tags=["Gastronomía tradicional"]
)
def asociar_productor_gastronomia(
    datos: GastronomiaProductorCreate,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    gastronomia = db.query(GastronomiaTradicional).filter(
        GastronomiaTradicional.id == datos.gastronomia_id
    ).first()

    if not gastronomia:
        raise HTTPException(
            status_code=404,
            detail="Registro gastronómico no encontrado."
        )

    productor = db.query(Productor).filter(
        Productor.id == datos.productor_id
    ).first()

    if not productor:
        raise HTTPException(
            status_code=404,
            detail="Productor no encontrado."
        )

    existente = db.query(GastronomiaProductor).filter(
        GastronomiaProductor.gastronomia_id == datos.gastronomia_id,
        GastronomiaProductor.productor_id == datos.productor_id
    ).first()

    if existente:
        raise HTTPException(
            status_code=409,
            detail="Este productor ya está asociado al platillo."
        )

    try:
        asociacion = GastronomiaProductor(
            gastronomia_id=datos.gastronomia_id,
            productor_id=datos.productor_id,
            es_preparador=datos.es_preparador
        )

        db.add(asociacion)
        db.commit()
        db.refresh(asociacion)

        return asociacion

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="No fue posible asociar el productor."
        )


# ----------------------------------------------------------
# PATCH: Actualizar participación del productor
# ----------------------------------------------------------

@router.patch(
    "/gastronomia/{gastronomia_id}/productores/{productor_id}",
    response_model=GastronomiaProductorOut,
    tags=["Gastronomía tradicional"]
)
def actualizar_productor_gastronomia(
    gastronomia_id: int,
    productor_id: UUID,
    datos: GastronomiaProductorUpdate,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    asociacion = db.query(GastronomiaProductor).filter(
        GastronomiaProductor.gastronomia_id == gastronomia_id,
        GastronomiaProductor.productor_id == productor_id
    ).first()

    if not asociacion:
        raise HTTPException(
            status_code=404,
            detail="Asociación de productor no encontrada."
        )

    cambios = datos.model_dump(exclude_unset=True)

    for campo, valor in cambios.items():
        setattr(asociacion, campo, valor)

    db.commit()
    db.refresh(asociacion)

    return asociacion


# ----------------------------------------------------------
# DELETE: Desasociar productor
# ----------------------------------------------------------

@router.delete(
    "/gastronomia/{gastronomia_id}/productores/{productor_id}",
    tags=["Gastronomía tradicional"]
)
def eliminar_productor_gastronomia(
    gastronomia_id: int,
    productor_id: UUID,
    db: Session = Depends(get_db),
    usuario_actual=Depends(admin_o_investigador)
):
    asociacion = db.query(GastronomiaProductor).filter(
        GastronomiaProductor.gastronomia_id == gastronomia_id,
        GastronomiaProductor.productor_id == productor_id
    ).first()

    if not asociacion:
        raise HTTPException(
            status_code=404,
            detail="Asociación de productor no encontrada."
        )

    db.delete(asociacion)
    db.commit()

    return {
        "mensaje": "Productor desasociado correctamente.",
        "gastronomia_id": gastronomia_id,
        "productor_id": str(productor_id)
    }

# # ================== CULTURAL: TRANSMISION CONOCIMIENTO ===================
# @router.get("/transmision", response_model=list[TransmisionConocimientoOut])
# def listar_transmisiones_conocimiento(productor_id: int = None, db: Session = Depends(get_db)):
#     if productor_id is not None:
#         return db.query(TransmisionConocimiento).filter(TransmisionConocimiento.productor_id == productor_id).all()
#     return db.query(TransmisionConocimiento).all()

# @router.get("/transmision/{transmision_id}", response_model=TransmisionConocimientoOut)
# def obtener_transmision_conocimiento(transmision_id: int, db: Session = Depends(get_db)):
#     transmision = db.query(TransmisionConocimiento).filter(TransmisionConocimiento.id == transmision_id).first()
#     if not transmision:
#         raise HTTPException(status_code=404, detail="Transmisión de conocimiento no encontrada")
#     return transmision

# @router.post("/transmision", response_model=TransmisionConocimientoOut)
# def crear_transmision_conocimiento(transmision: TransmisionConocimientoCreate, db: Session = Depends(get_db)):
#     db_transmision = TransmisionConocimiento(**transmision.dict())
#     db.add(db_transmision)
#     db.commit()
#     db.refresh(db_transmision)
#     return db_transmision

# @router.put("/transmision/{transmision_id}", response_model=TransmisionConocimientoOut)
# def actualizar_transmision_conocimiento(transmision_id: int, transmision: TransmisionConocimientoUpdate, db: Session = Depends(get_db)):
#     db_transmision = db.query(TransmisionConocimiento).filter(TransmisionConocimiento.id == transmision_id).first()
#     if not db_transmision:
#         raise HTTPException(status_code=404, detail="Transmisión de conocimiento no encontrada")
#     for key, value in transmision.dict(exclude_unset=True).items():
#         setattr(db_transmision, key, value)
#     db.commit()
#     db.refresh(db_transmision)
#     return db_transmision

# @router.delete("/transmision/{transmision_id}")
# def eliminar_transmision_conocimiento(transmision_id: int, db: Session = Depends(get_db)):
#     db_transmision = db.query(TransmisionConocimiento).filter(TransmisionConocimiento.id == transmision_id).first()
#     if not db_transmision:
#         raise HTTPException(status_code=404, detail="Transmisión de conocimiento no encontrada")
#     db.delete(db_transmision)
#     db.commit()
#     return {"ok": True}

# # ================== CULTURAL: IDENTIDAD CULTURAL ===================
# ============================================================
# CULTURAL: IDENTIDAD CULTURAL
# ============================================================

@router.get(
    "/identidad",
    response_model=list[IdentidadCulturalOut],
    tags=["Identidad Cultural"],
    dependencies=[Depends(admin_o_investigador)]
)
def listar_identidades_culturales(
    productor_id: UUID | None = Query(None),
    db: Session = Depends(get_db)
):
    consulta = db.query(IdentidadCultural)

    if productor_id is not None:
        consulta = consulta.filter(
            IdentidadCultural.productor_id == productor_id
        )

    return consulta.order_by(IdentidadCultural.id.desc()).all()


@router.get(
    "/identidad/{identidad_id}",
    response_model=IdentidadCulturalOut,
    tags=["Identidad Cultural"],
    dependencies=[Depends(admin_o_investigador)]
)
def obtener_identidad_cultural(
    identidad_id: int,
    db: Session = Depends(get_db)
):
    identidad = db.query(IdentidadCultural).filter(
        IdentidadCultural.id == identidad_id
    ).first()

    if not identidad:
        raise HTTPException(
            status_code=404,
            detail="Identidad cultural no encontrada"
        )

    return identidad


@router.post(
    "/identidad",
    response_model=IdentidadCulturalOut,
    tags=["Identidad Cultural"],
    status_code=201,
    dependencies=[Depends(admin_o_investigador)]
)
def crear_identidad_cultural(
    datos: IdentidadCulturalCreate,
    db: Session = Depends(get_db)
):
    if datos.productor_id is not None:
        productor = db.query(Productor).filter(
            Productor.id == datos.productor_id
        ).first()

        if not productor:
            raise HTTPException(
                status_code=404,
                detail="Productor no encontrado"
            )

    if datos.lengua_id is not None:
        lengua = db.query(Lengua).filter(
            Lengua.id == datos.lengua_id
        ).first()

        if not lengua:
            raise HTTPException(
                status_code=404,
                detail="Lengua no encontrada"
            )

    identidad = IdentidadCultural(
        **datos.model_dump(exclude_unset=True)
    )

    db.add(identidad)

    try:
        db.commit()
        db.refresh(identidad)
        return identidad

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="No fue posible registrar la identidad cultural"
        )


@router.put(
    "/identidad/{identidad_id}",
    response_model=IdentidadCulturalOut,
    tags=["Identidad Cultural"],
    dependencies=[Depends(admin_o_investigador)]
)
def actualizar_identidad_cultural(
    identidad_id: int,
    datos: IdentidadCulturalUpdate,
    db: Session = Depends(get_db)
):
    identidad = db.query(IdentidadCultural).filter(
        IdentidadCultural.id == identidad_id
    ).first()

    if not identidad:
        raise HTTPException(
            status_code=404,
            detail="Identidad cultural no encontrada"
        )

    cambios = datos.model_dump(exclude_unset=True)

    if cambios.get("productor_id") is not None:
        productor = db.query(Productor).filter(
            Productor.id == cambios["productor_id"]
        ).first()

        if not productor:
            raise HTTPException(
                status_code=404,
                detail="Productor no encontrado"
            )

    if cambios.get("lengua_id") is not None:
        lengua = db.query(Lengua).filter(
            Lengua.id == cambios["lengua_id"]
        ).first()

        if not lengua:
            raise HTTPException(
                status_code=404,
                detail="Lengua no encontrada"
            )

    for campo, valor in cambios.items():
        setattr(identidad, campo, valor)

    try:
        db.commit()
        db.refresh(identidad)
        return identidad

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="No fue posible actualizar la identidad cultural"
        )


@router.delete(
    "/identidad/{identidad_id}",
    tags=["Identidad Cultural"],
    dependencies=[Depends(admin_o_investigador)]
)
def eliminar_identidad_cultural(
    identidad_id: int,
    db: Session = Depends(get_db)
):
    identidad = db.query(IdentidadCultural).filter(
        IdentidadCultural.id == identidad_id
    ).first()

    if not identidad:
        raise HTTPException(
            status_code=404,
            detail="Identidad cultural no encontrada"
        )

    db.delete(identidad)
    db.commit()

    return {
        "mensaje": "Identidad cultural eliminada correctamente",
        "id": identidad_id
    }


# # NombreLenguaOriginaria CRUD inline
# ============================================================
# CULTURAL: NOMBRES DE LENGUAS ORIGINARIAS
# ============================================================

def validar_relaciones_nombre_lengua(datos, db: Session):

    if datos.germoplasma_id is not None:
        germoplasma = db.query(Germoplasma).filter(
            Germoplasma.id == datos.germoplasma_id
        ).first()

        if not germoplasma:
            raise HTTPException(
                status_code=404,
                detail="Germoplasma no encontrado"
            )

    if datos.lengua_id is not None:
        lengua = db.query(Lengua).filter(
            Lengua.id == datos.lengua_id
        ).first()

        if not lengua:
            raise HTTPException(
                status_code=404,
                detail="Lengua no encontrada"
            )

    if datos.comunidad_id is not None:
        comunidad = db.query(Comunidad).filter(
            Comunidad.id == datos.comunidad_id
        ).first()

        if not comunidad:
            raise HTTPException(
                status_code=404,
                detail="Comunidad no encontrada"
            )

    if datos.informante_id is not None:
        productor = db.query(Productor).filter(
            Productor.id == datos.informante_id
        ).first()

        if not productor:
            raise HTTPException(
                status_code=404,
                detail="Informante no encontrado"
            )


@router.get(
    "/nombres_lenguas_originarias",
    response_model=list[NombreLenguaOriginariaOut],
    tags=["Nombres de Lenguas Originarias"],
    dependencies=[Depends(admin_o_investigador)]
)
def listar_nombres_lenguas_originarias(
    germoplasma_id: UUID | None = Query(None),
    lengua_id: int | None = Query(None),
    comunidad_id: UUID | None = Query(None),
    informante_id: UUID | None = Query(None),
    db: Session = Depends(get_db)
):
    consulta = db.query(NombreLenguaOriginaria)

    if germoplasma_id is not None:
        consulta = consulta.filter(
            NombreLenguaOriginaria.germoplasma_id == germoplasma_id
        )

    if lengua_id is not None:
        consulta = consulta.filter(
            NombreLenguaOriginaria.lengua_id == lengua_id
        )

    if comunidad_id is not None:
        consulta = consulta.filter(
            NombreLenguaOriginaria.comunidad_id == comunidad_id
        )

    if informante_id is not None:
        consulta = consulta.filter(
            NombreLenguaOriginaria.informante_id == informante_id
        )

    return consulta.order_by(
        NombreLenguaOriginaria.id.desc()
    ).all()


@router.get(
    "/nombres_lenguas_originarias/{nombre_id}",
    response_model=NombreLenguaOriginariaOut,
    tags=["Nombres de Lenguas Originarias"],
    dependencies=[Depends(admin_o_investigador)]
)
def obtener_nombre_lengua_originaria(
    nombre_id: int,
    db: Session = Depends(get_db)
):
    registro = db.query(NombreLenguaOriginaria).filter(
        NombreLenguaOriginaria.id == nombre_id
    ).first()

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Nombre de lengua originaria no encontrado"
        )

    return registro


@router.post(
    "/nombres_lenguas_originarias",
    response_model=NombreLenguaOriginariaOut,
    tags=["Nombres de Lenguas Originarias"],
    status_code=201,
    dependencies=[Depends(admin_o_investigador)]
)
def crear_nombre_lengua_originaria(
    datos: NombreLenguaOriginariaCreate,
    db: Session = Depends(get_db)
):
    validar_relaciones_nombre_lengua(datos, db)

    registro = NombreLenguaOriginaria(
        **datos.model_dump(exclude_unset=True)
    )

    db.add(registro)

    try:
        db.commit()
        db.refresh(registro)
        return registro

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="El nombre ya existe para esta combinación de germoplasma y lengua, o existe una relación inválida."
        )


@router.put(
    "/nombres_lenguas_originarias/{nombre_id}",
    response_model=NombreLenguaOriginariaOut,
    tags=["Nombres de Lenguas Originarias"],
    dependencies=[Depends(admin_o_investigador)]
)
def actualizar_nombre_lengua_originaria(
    nombre_id: int,
    datos: NombreLenguaOriginariaUpdate,
    db: Session = Depends(get_db)
):
    registro = db.query(NombreLenguaOriginaria).filter(
        NombreLenguaOriginaria.id == nombre_id
    ).first()

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Nombre de lengua originaria no encontrado"
        )

    cambios = datos.model_dump(exclude_unset=True)

    validar_relaciones_nombre_lengua(datos, db)

    for campo, valor in cambios.items():
        setattr(registro, campo, valor)

    try:
        db.commit()
        db.refresh(registro)
        return registro

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No fue posible actualizar el registro. Verifica que no exista un nombre duplicado o una relación inválida."
        )


@router.delete(
    "/nombres_lenguas_originarias/{nombre_id}",
    tags=["Nombres de Lenguas Originarias"],
    dependencies=[Depends(admin_o_investigador)]
)
def eliminar_nombre_lengua_originaria(
    nombre_id: int,
    db: Session = Depends(get_db)
):
    registro = db.query(NombreLenguaOriginaria).filter(
        NombreLenguaOriginaria.id == nombre_id
    ).first()

    if not registro:
        raise HTTPException(
            status_code=404,
            detail="Nombre de lengua originaria no encontrado"
        )

    db.delete(registro)
    db.commit()

    return {
        "mensaje": "Nombre de lengua originaria eliminado correctamente",
        "id": nombre_id
    }

# ============================================================
# CULTURAL: SABER TRADICIONAL
# ============================================================

def validar_relaciones_saber(
    db: Session,
    productor_id: UUID,
    comunidad_id: UUID,
    categoria_id: int,
    lengua_id: int
):
    """
    Comprueba que las relaciones del saber tradicional
    existan y correspondan a registros activos cuando aplique.
    """

    productor = (
        db.query(Productor)
        .filter(
            Productor.id == productor_id,
            Productor.activo.is_(True)
        )
        .first()
    )

    if not productor:
        raise HTTPException(
            status_code=404,
            detail="Productor no encontrado o inactivo"
        )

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
            status_code=404,
            detail="Comunidad no encontrada o inactiva"
        )

    categoria = (
        db.query(CategoriaSaberAgricola)
        .filter(
            CategoriaSaberAgricola.id == categoria_id
        )
        .first()
    )

    if not categoria:
        raise HTTPException(
            status_code=404,
            detail="Categoría de saber agrícola no encontrada"
        )

    lengua = (
        db.query(Lengua)
        .filter(Lengua.id == lengua_id)
        .first()
    )

    if not lengua:
        raise HTTPException(
            status_code=404,
            detail="Lengua no encontrada"
        )


# ============================================================
# GET: LISTAR SABERES TRADICIONALES
# ============================================================

# GET: LISTAR
@router.get(
    "/saber_maiz",
    response_model=list[SaberTradicionalOut],
    tags=["Saber tradicional"],
    dependencies=[Depends(admin_o_investigador)]
)
def listar_saberes_tradicionales(
    productor_id: UUID | None = None,
    comunidad_id: UUID | None = None,
    db: Session = Depends(get_db)
):

    consulta = db.query(SaberTradicional)

    if productor_id is not None:
        consulta = consulta.filter(
            SaberTradicional.productor_id == productor_id
        )

    if comunidad_id is not None:
        consulta = consulta.filter(
            SaberTradicional.comunidad_id == comunidad_id
        )

    return (
        consulta
        .order_by(SaberTradicional.id.desc())
        .all()
    )


# ============================================================
# GET: CONSULTAR SABER POR ID
# ============================================================

# GET: CONSULTAR POR ID
@router.get(
    "/saber_maiz/{saber_id}",
    response_model=SaberTradicionalOut,
    tags=["Saber tradicional"],
    dependencies=[Depends(admin_o_investigador)]
)
def obtener_saber_tradicional(
    saber_id: int,
    db: Session = Depends(get_db)
):

    saber = (
        db.query(SaberTradicional)
        .filter(SaberTradicional.id == saber_id)
        .first()
    )

    if not saber:
        raise HTTPException(
            status_code=404,
            detail="Saber tradicional no encontrado"
        )

    return saber


# ============================================================
# POST: REGISTRAR SABER TRADICIONAL
# ============================================================

# POST: REGISTRAR
@router.post(
    "/saber_maiz",
    response_model=SaberTradicionalOut,
    status_code=201,
    tags=["Saber tradicional"],
    dependencies=[Depends(admin_o_investigador)]
)
def crear_saber_tradicional(
    saber: SaberTradicionalCreate,
    db: Session = Depends(get_db),
    usuario: dict = Depends(get_usuario_actual)
):

    validar_relaciones_saber(
        db=db,
        productor_id=saber.productor_id,
        comunidad_id=saber.comunidad_id,
        categoria_id=saber.categoria_saber_agricola_id,
        lengua_id=saber.lengua_id
    )

    datos = saber.model_dump(
        exclude_unset=True,
        exclude={"registrado_por"}
    )

    # El responsable se obtiene del usuario autenticado.
    datos["registrado_por"] = (
        usuario.get("nombre_completo")
        or usuario.get("username")
        or str(usuario["id"])
    )[:150]

    db_saber = SaberTradicional(**datos)

    try:
        db.add(db_saber)
        db.commit()
        db.refresh(db_saber)

        return db_saber

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail="No fue posible registrar el saber tradicional. Verifica los datos relacionados."
        )


# ============================================================
# PATCH: ACTUALIZAR SABER TRADICIONAL
# ============================================================

# PATCH: ACTUALIZAR
@router.patch(
    "/saber_maiz/{saber_id}",
    response_model=SaberTradicionalOut,
    tags=["Saber tradicional"],
    dependencies=[Depends(admin_o_investigador)]
)
def actualizar_saber_tradicional(
    saber_id: int,
    saber: SaberTradicionalUpdate,
    db: Session = Depends(get_db),
    usuario: dict = Depends(get_usuario_actual)
):

    db_saber = (
        db.query(SaberTradicional)
        .filter(SaberTradicional.id == saber_id)
        .first()
    )

    if not db_saber:
        raise HTTPException(
            status_code=404,
            detail="Saber tradicional no encontrado"
        )

    datos = saber.model_dump(exclude_unset=True)

    # No permitir que el cliente modifique el responsable
    # original del registro.
    datos.pop("registrado_por", None)

    # Obtener los valores finales, combinando los existentes
    # con los que se desean actualizar.
    productor_id = datos.get(
        "productor_id",
        db_saber.productor_id
    )

    comunidad_id = datos.get(
        "comunidad_id",
        db_saber.comunidad_id
    )

    categoria_id = datos.get(
        "categoria_saber_agricola_id",
        db_saber.categoria_saber_agricola_id
    )

    lengua_id = datos.get(
        "lengua_id",
        db_saber.lengua_id
    )

    descripcion = datos.get(
        "descripcion",
        db_saber.descripcion
    )

    # Validar campos obligatorios.
    if (
        productor_id is None
        or comunidad_id is None
        or categoria_id is None
        or lengua_id is None
        or descripcion is None
        or descripcion.strip() == ""
    ):
        raise HTTPException(
            status_code=422,
            detail="Los campos productor, comunidad, categoría, lengua y descripción son obligatorios."
        )

    # Validar las relaciones resultantes.
    validar_relaciones_saber(
        db=db,
        productor_id=productor_id,
        comunidad_id=comunidad_id,
        categoria_id=categoria_id,
        lengua_id=lengua_id
    )

    for campo, valor in datos.items():
        setattr(db_saber, campo, valor)

    db_saber.updated_at = datetime.utcnow()

    try:
        db.commit()
        db.refresh(db_saber)

        return db_saber

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail="No fue posible actualizar el saber tradicional. Verifica los datos."
        )


# ============================================================
# DELETE: ELIMINAR SABER TRADICIONAL
# ============================================================

# DELETE: ELIMINAR
@router.delete(
    "/saber_maiz/{saber_id}",
    tags=["Saber tradicional"],
    dependencies=[Depends(admin_o_investigador)]
)
def eliminar_saber_tradicional(
    saber_id: int,
    db: Session = Depends(get_db)
):

    db_saber = (
        db.query(SaberTradicional)
        .filter(SaberTradicional.id == saber_id)
        .first()
    )

    if not db_saber:
        raise HTTPException(
            status_code=404,
            detail="Saber tradicional no encontrado"
        )

    db.delete(db_saber)
    db.commit()

    return {
        "ok": True,
        "mensaje": "Saber tradicional eliminado correctamente",
        "id": saber_id
    }