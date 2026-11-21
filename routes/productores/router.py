"""
Router: Gestión de Productores y Vinculación de Usuarios
Descripción:
    Administra el registro, consulta, conversión, activación y desactivación
    de productores dentro de la plataforma.

    Permite vincular productores con cuentas de usuario existentes, crear
    cuentas nuevas para productores y convertir usuarios con rol visualizador
    en productores, conservando su cuenta de acceso.

    El acceso a las operaciones está restringido a usuarios con roles de
    administrador, investigador y técnico de campo.

==================== SECCIÓN 1: CONSULTA DE PRODUCTORES ====================

1. LISTADO DE PRODUCTORES
   GET     /lista                                  → Lista los productores registrados en la plataforma.

==================== SECCIÓN 2: GESTIÓN DE VISUALIZADORES ====================

2. CONSULTA DE USUARIOS VISUALIZADORES
   GET     /usuarios-visualizadores                → Lista los usuarios activos con rol visualizador.
   GET     /usuarios-visualizadores/{user_id}       → Obtiene los datos de un visualizador por su ID.

3. CONVERSIÓN DE VISUALIZADOR A PRODUCTOR
   PATCH   /usuarios-visualizadores/{user_id}       → Convierte un usuario visualizador en productor y vincula su cuenta con el nuevo perfil.

==================== SECCIÓN 3: REGISTRO DE PRODUCTORES ====================

4. CREACIÓN DE PRODUCTORES
   POST    /                                       → Registra un productor.
                                                     Permite crear un productor sin cuenta,
                                                     vincularlo a un usuario existente o
                                                     crear una cuenta nueva.

==================== SECCIÓN 4: ESTADO DE PRODUCTORES ====================

5. ACTIVACIÓN Y DESACTIVACIÓN
   PATCH   /{productor_id}/desactivar               → Desactiva un productor sin eliminar su registro.
   PATCH   /{productor_id}/activar                  → Reactiva un productor previamente desactivado.

==================== RESUMEN ====================

Total de secciones: 4
Total de grupos funcionales: 5
Total de endpoints declarados: 8
Total de rutas únicas: 8

Distribución por método HTTP:
- GET:    3
- POST:   1
- PATCH:  4
- PUT:    0
- DELETE: 0

Modelos y relaciones:
- Productor: perfil de información del productor.
- Usuario: cuenta de acceso a la plataforma.
- ProductorUsuario: relación entre el usuario y el perfil de productor.
- Municipio, Localidad y Comunidad: referencias territoriales.
- Ubicacion: referencia geográfica del productor.

Seguridad:
- requiere_rol: controla el acceso a las operaciones.
- Roles autorizados: administrador, investigador y tecnico_campo.
- hash_password: genera el hash de la contraseña al crear una cuenta.

Base de datos:
- PostgreSQL.
- SQLAlchemy como ORM.
"""
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database import get_db

from models.social import ProductorUsuario
from models.core import Productor, Ubicacion, Comunidad
from models.sistema import Usuario
from models.territorio import Municipio, Localidad
from schemas.productores import ProductorCrear, ProductorRespuesta, ProductorVisualizadorActualizar

from core.security import requiere_rol, hash_password
from schemas.usuarios import Rol


router = APIRouter()


puede_capturar = requiere_rol(
    Rol.administrador,
    Rol.investigador,
    Rol.tecnico_campo
)

# LISTAR PRODUCTORES SOLO PARA PRUEBAS

@router.get(
    "/lista",
    response_model=list[ProductorRespuesta]
)
def listar_productores(
    db: Session = Depends(get_db),
    usuario_actual=Depends(puede_capturar)
):
    productores = (
        db.query(Productor)
        .order_by(Productor.nombres)
        .all()
    )

    return productores

# OBTENER VISUALIZADOR 

@router.get("/usuarios-visualizadores")
def obtener_visualizadores(
    db: Session = Depends(get_db),
    usuario_actual=Depends(puede_capturar)
):
    usuarios = (
        db.query(Usuario)
        .filter(
            Usuario.rol == Rol.visualizador,
            Usuario.activo == True
        )
        .order_by(Usuario.username)
        .all()
    )

    return [
        {
            "id": usuario.id,
            "username": usuario.username,
            "email": usuario.email,
            "nombre_completo": usuario.nombre_completo,
            "rol": (
                usuario.rol.value
                if hasattr(usuario.rol, "value")
                else usuario.rol
            )
        }
        for usuario in usuarios
    ]
 
# OBETNER USUARIOS VISUALIZADORES

@router.get("/usuarios-visualizadores/{user_id}")
def obtener_visualizador(
    user_id: UUID,
    db: Session = Depends(get_db),
    usuario_actual=Depends(puede_capturar)
):
    usuario = (
        db.query(Usuario)
        .filter(
            Usuario.id == user_id,
            Usuario.rol == Rol.visualizador,
            Usuario.activo == True
        )
        .first()
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El usuario visualizador no existe o está inactivo"
        )

    return {
        "id": usuario.id,
        "username": usuario.username,
        "email": usuario.email,
        "nombre_completo": usuario.nombre_completo,
        "rol": (
            usuario.rol.value
            if hasattr(usuario.rol, "value")
            else usuario.rol
        )
    }

# VISUALIZADOR A PRODUCTOR

@router.patch(
    "/usuarios-visualizadores/{user_id}",
    response_model=ProductorRespuesta
)
def actualizar_visualizador_a_productor(
    user_id: UUID,
    datos: ProductorVisualizadorActualizar,
    db: Session = Depends(get_db),
    usuario_actual=Depends(puede_capturar)
):

    usuario = (
        db.query(Usuario)
        .filter(
            Usuario.id == user_id,
            Usuario.activo == True,
            Usuario.rol == Rol.visualizador
        )
        .first()
    )

    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="El usuario visualizador no existe o ya no está disponible"
        )


    relacion_existente = (
        db.query(ProductorUsuario)
        .filter(
            ProductorUsuario.user_id == usuario.id
        )
        .first()
    )

    if relacion_existente:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="El usuario ya está vinculado a un productor"
        )

    nombre_completo = (usuario.nombre_completo or "").strip()

    if not nombre_completo:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El usuario no tiene nombre registrado"
        )

    partes_nombre = nombre_completo.split()

    nombres = partes_nombre[0]

    apellido_paterno = datos.apellido_paterno

    if not apellido_paterno and len(partes_nombre) >= 2:
        apellido_paterno = partes_nombre[1]

    apellido_materno = datos.apellido_materno

    if not apellido_materno and len(partes_nombre) >= 3:
        apellido_materno = " ".join(partes_nombre[2:])

    productor = Productor(
        nombres=nombres,
        apellido_paterno=apellido_paterno,
        apellido_materno=apellido_materno,

        fecha_nacimiento=datos.fecha_nacimiento,

        genero=(
            datos.genero.value
            if datos.genero
            else None
        ),

        estado_civil=(
            datos.estado_civil.value
            if datos.estado_civil
            else None
        ),

        anios_experiencia=datos.anios_experiencia,

        telefono=datos.telefono,

        correo_electronico=usuario.email,

        tipo_productor_id=datos.tipo_productor_id,
        comunidad_id=datos.comunidad_id,
        municipio_id=datos.municipio_id,
        localidad_id=datos.localidad_id,
        ubicacion_id=datos.ubicacion_id
    )

    try:

        db.add(productor)
        db.flush()

        usuario.rol = Rol.productor

        relacion = ProductorUsuario(
            productor_id=productor.id,
            user_id=usuario.id
        )

        db.add(relacion)
        db.commit()
        db.refresh(productor)

        return productor

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "No fue posible convertir el visualizador "
                "en productor. Revisa los datos enviados."
            )
        )

# CREAR PRODUCTORES    

@router.post(
    "",
    response_model=ProductorRespuesta,
    status_code=status.HTTP_201_CREATED
)
def crear_productor(
    datos: ProductorCrear,
    db: Session = Depends(get_db),
    usuario_actual=Depends(puede_capturar)
):
    """
    Registra un productor.

    Casos:
    1. Productor sin cuenta.
    2. Productor vinculado a un usuario existente.
    3. Productor con una cuenta nueva.
    """

    usuario = None

    if datos.user_id:

        usuario = (
            db.query(Usuario)
            .filter(Usuario.id == datos.user_id)
            .first()
        )

        if not usuario:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="El usuario indicado no existe"
            )

        relacion_existente = (
            db.query(ProductorUsuario)
            .filter(
                ProductorUsuario.user_id == datos.user_id
            )
            .first()
        )

        if relacion_existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Este usuario ya está vinculado a un productor"
            )

    if datos.username or datos.password:

        if not datos.username or not datos.password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Debes proporcionar username y password"
            )

        if not datos.correo_electronico:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="El correo electrónico es obligatorio para crear la cuenta"
            )

        usuario_existente = (
            db.query(Usuario)
            .filter(
                Usuario.username == datos.username
            )
            .first()
        )

        if usuario_existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El username ya está registrado"
            )

        email_existente = (
            db.query(Usuario)
            .filter(
                Usuario.email == str(datos.correo_electronico)
            )
            .first()
        )

        if email_existente:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="El correo electrónico ya está registrado"
            )

        usuario = Usuario(
            username=datos.username,
            email=str(datos.correo_electronico),
            hashed_password=hash_password(datos.password),
            nombre_completo=(
                f"{datos.nombres} "
                f"{datos.apellido_paterno or ''} "
                f"{datos.apellido_materno or ''}"
            ).strip(),
            rol=Rol.productor,
            activo=True
        )

        db.add(usuario)
        db.flush()

    productor = Productor(
        nombres=datos.nombres,
        apellido_paterno=datos.apellido_paterno,
        apellido_materno=datos.apellido_materno,
        fecha_nacimiento=datos.fecha_nacimiento,
        genero=(
            datos.genero.value
            if datos.genero
            else None
        ),
        estado_civil=(
            datos.estado_civil.value
            if datos.estado_civil
            else None
        ),
        anios_experiencia=datos.anios_experiencia,
        telefono=datos.telefono,
        correo_electronico=(
            str(datos.correo_electronico)
            if datos.correo_electronico
            else None
        ),
        tipo_productor_id=datos.tipo_productor_id,
        comunidad_id=datos.comunidad_id,
        municipio_id=datos.municipio_id,
        localidad_id=datos.localidad_id,
        ubicacion_id=datos.ubicacion_id
    )

    try:

        db.add(productor)
        db.flush()

        if usuario:

            relacion = ProductorUsuario(
                productor_id=productor.id,
                user_id=usuario.id
            )

            db.add(relacion)

        db.commit()

        db.refresh(productor)

        return productor

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "No fue posible registrar el productor. "
                "Revisa los datos enviados y las relaciones "
                "con los catálogos."
            )
        )
        
# DESACTIVAR PRODUCTOR

@router.patch("/{productor_id}/desactivar")
def desactivar_productor(
    productor_id: UUID,
    db: Session = Depends(get_db),
    usuario_actual=Depends(puede_capturar)
):
    productor = (
        db.query(Productor)
        .filter(Productor.id == productor_id)
        .first()
    )

    if not productor:
        raise HTTPException(
            status_code=404,
            detail="Productor no encontrado"
        )

    if not productor.activo:
        raise HTTPException(
            status_code=409,
            detail="El productor ya está desactivado"
        )

    productor.activo = False

    db.commit()
    db.refresh(productor)

    return {
        "mensaje": "Productor desactivado correctamente",
        "productor_id": str(productor.id),
        "activo": productor.activo
    }


# REACTIVAR PRODUCTOR

@router.patch("/{productor_id}/activar")
def activar_productor(
    productor_id: UUID,
    db: Session = Depends(get_db),
    usuario_actual=Depends(puede_capturar)
):
    productor = (
        db.query(Productor)
        .filter(Productor.id == productor_id)
        .first()
    )

    if not productor:
        raise HTTPException(
            status_code=404,
            detail="Productor no encontrado"
        )

    if productor.activo:
        raise HTTPException(
            status_code=409,
            detail="El productor ya está activo"
        )

    productor.activo = True

    db.commit()
    db.refresh(productor)

    return {
        "mensaje": "Productor reactivado correctamente",
        "productor_id": str(productor.id),
        "activo": productor.activo
    }        