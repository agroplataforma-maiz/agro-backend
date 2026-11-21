"""
Esquemas Pydantic: Autenticación, Usuarios y Control de Acceso

Descripción:
Define los esquemas Pydantic para gestionar el registro, inicio de sesión,
consulta y actualización de usuarios de la Agroplataforma. Incluye la
definición de roles, permisos asociados y operaciones relacionadas con
la administración de contraseñas y perfiles.

También establece la estructura de las respuestas de autenticación
mediante tokens de acceso y la información pública de los usuarios.

==================== ENUMERACIONES ====================

1. Rol
   Define los cinco roles disponibles en la plataforma:
   - administrador
   - investigador
   - tecnico_campo
   - visualizador
   - productor

==================== PERMISOS ====================

PERMISOS:
Diccionario que relaciona cada rol con sus permisos correspondientes.

- Administrador:
  - puede_crear_usuarios
  - puede_eliminar
  - puede_editar_catalogos
  - puede_ver_todo
  - puede_exportar
  - puede_configurar

- Investigador:
  - puede_ver_todo
  - puede_crear_productores
  - puede_editar_datos
  - puede_exportar

- Técnico de campo:
  - puede_crear_productores
  - puede_editar_datos_propios

- Visualizador:
  - puede_ver_todo

- Productor:
  - puede_ver_propio

==================== MODELOS ====================

1. REGISTRO DE USUARIOS
   - UsuarioRegistro

2. AUTENTICACIÓN
   - UsuarioLogin
   - TokenResponse

3. INFORMACIÓN PÚBLICA DEL USUARIO
   - UsuarioPublico

4. ADMINISTRACIÓN DE ROLES
   - CambioRol

5. ACTUALIZACIÓN DE USUARIOS
   - ActualizarUsuario

6. ACTUALIZACIÓN DE PERFIL
   - ActualizarPerfil

7. CAMBIO DE CONTRASEÑA
   - CambiarPassword

8. RESTABLECIMIENTO DE CONTRASEÑA
   - ResetPassword

==================== FUNCIONALIDAD ====================

- Roles y permisos:
  Define los perfiles de acceso de la plataforma y los permisos
  asociados a cada uno mediante el diccionario PERMISOS.

- Registro de usuarios:
  Permite registrar usuarios mediante username, correo electrónico,
  contraseña, nombre completo opcional y rol. El rol predeterminado
  es visualizador.

- Inicio de sesión:
  Recibe un identificador que puede corresponder al correo electrónico
  o al nombre de usuario, junto con la contraseña.

- Respuesta de autenticación:
  Define la estructura del token de acceso, el tipo de token,
  el tiempo de expiración y la información del usuario.

- Información pública:
  Expone los datos principales del usuario, incluyendo identificador,
  username, correo, nombre completo, rol, estado de actividad,
  último acceso y fechas de creación y actualización.

- Cambio de rol:
  Permite especificar un nuevo rol para un usuario mediante
  la enumeración Rol.

- Actualización de usuario:
  Permite modificar parcialmente el username, correo electrónico,
  nombre completo, rol y estado de actividad.

- Actualización de perfil:
  Permite modificar el nombre completo, correo electrónico
  y contraseña mediante la contraseña actual y una nueva.

- Cambio de contraseña:
  Recibe la contraseña actual y la nueva contraseña para
  realizar una operación de cambio.

- Restablecimiento de contraseña:
  Define el esquema para establecer una nueva contraseña
  sin incluir la contraseña anterior.

==================== VALIDACIONES Y CONFIGURACIÓN ====================

- Correo electrónico:
  Se utiliza EmailStr para validar el formato de las direcciones
  de correo electrónico durante el registro y las actualizaciones.

- Username:
  Debe contener al menos 3 caracteres.
  Solo permite letras, números, guion medio, guion bajo y punto.
  Se convierte a minúsculas antes de retornar el valor validado.

- Contraseñas:
  La contraseña de registro debe tener al menos 8 caracteres.
  La nueva contraseña también debe tener al menos 8 caracteres
  en los esquemas de actualización, cambio y restablecimiento.

- Campos opcionales:
  El nombre completo, rol y otros datos de actualización pueden
  omitirse según el esquema correspondiente.

- Identificadores:
  UsuarioPublico utiliza UUID para identificar usuarios.

- Compatibilidad ORM:
  UsuarioPublico utiliza from_attributes = True para permitir
  la construcción del esquema a partir de atributos de objetos.

- Token de acceso:
  El campo expires_in obtiene su valor de
  ACCESS_TOKEN_EXPIRE_MINUTES multiplicado por 60,
  expresando el tiempo de expiración en segundos.

- Valores predeterminados:
  El tipo de token es bearer y el rol inicial de registro
  es visualizador.
"""
from enum import Enum
from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from datetime import datetime
from uuid import UUID

from core.constants import ACCESS_TOKEN_EXPIRE_MINUTES
# ═══════════════════════════════════════════════════════
# ROLES
# ═══════════════════════════════════════════════════════
class Rol(str, Enum):
    administrador  = "administrador"
    investigador   = "investigador"
    tecnico_campo  = "tecnico_campo"
    visualizador   = "visualizador"
    productor      = "productor"
 
 
PERMISOS = {
    Rol.administrador: {
        "puede_crear_usuarios", "puede_eliminar", "puede_editar_catalogos",
        "puede_ver_todo", "puede_exportar", "puede_configurar",
    },
    Rol.investigador: {
        "puede_ver_todo", "puede_crear_productores", "puede_editar_datos",
        "puede_exportar",
    },
    Rol.tecnico_campo: {
        "puede_crear_productores", "puede_editar_datos_propios",
    },
    Rol.visualizador: {
        "puede_ver_todo",
    },
    Rol.productor: {
        "puede_ver_propio",
    },
}


class UsuarioRegistro(BaseModel):
    username: str
    email: EmailStr
    password: str
    nombre_completo: Optional[str] = None
    rol: Rol = Rol.visualizador
 
    @validator("username")
    def username_valido(cls, v):
        if len(v) < 3:
            raise ValueError("El username debe tener al menos 3 caracteres")
        # Permitir letras, números, guion, guion bajo y punto
        permitido = v.replace("_", "").replace("-", "").replace(".", "")
        if not permitido.isalnum():
            raise ValueError("El username solo puede contener letras, números, -, _ y .")
        return v.lower()
 
    @validator("password")
    def password_seguro(cls, v):
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        return v
 
 
class UsuarioLogin(BaseModel):
    identificador: str   # email o username
    password: str
 
 
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int = ACCESS_TOKEN_EXPIRE_MINUTES * 60
    usuario: dict
 
 
class UsuarioPublico(BaseModel):
    id: UUID
    username: str
    email: str
    nombre_completo: Optional[str] = None
    rol: Rol
    activo: bool
    ultimo_acceso: Optional[datetime] = None
    creado_en: datetime
    actualizado_en: datetime
 
    class Config:
        from_attributes = True
 
 
class CambioRol(BaseModel):
    rol: Rol


class ActualizarUsuario(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    nombre_completo: Optional[str] = None
    rol: Optional[Rol] = None
    activo: Optional[bool] = None

    @validator("username")
    def username_valido(cls, v):
        if v is not None:
            if len(v) < 3:
                raise ValueError("El username debe tener al menos 3 caracteres")
            permitido = v.replace("_", "").replace("-", "").replace(".", "")
            if not permitido.isalnum():
                raise ValueError("El username solo puede contener letras, números, -, _ y .")
            return v.lower()
        return v
 
 
class ActualizarPerfil(BaseModel):
    nombre_completo: Optional[str] = None
    email: Optional[EmailStr] = None
    password_actual: Optional[str] = None
    password_nuevo: Optional[str] = None
 
    @validator("password_nuevo")
    def password_nuevo_seguro(cls, v):
        if v and len(v) < 8:
            raise ValueError("La nueva contraseña debe tener al menos 8 caracteres")
        return v


class CambiarPassword(BaseModel):
    password_actual: str
    password_nuevo: str

    @validator("password_nuevo")
    def password_nuevo_seguro(cls, v):
        if len(v) < 8:
            raise ValueError("La nueva contraseña debe tener al menos 8 caracteres")
        return v


class ResetPassword(BaseModel):
    password_nuevo: str

    @validator("password_nuevo")
    def password_seguro(cls, v):
        if len(v) < 8:
            raise ValueError("La contraseña debe tener al menos 8 caracteres")
        return v