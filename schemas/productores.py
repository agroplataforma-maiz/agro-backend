"""
Esquemas Pydantic: Productores

Descripción:
Define los esquemas para el registro, consulta y actualización de información
de productores de la plataforma. Permite administrar datos personales,
demográficos, de contacto, experiencia agrícola y ubicación territorial.
También contempla la vinculación de productores con cuentas de usuario
existentes y la conversión de usuarios con rol visualizador en productores.

==================== ENUMERACIONES ====================

1. GÉNERO DEL PRODUCTOR
   - GeneroProductor
     * masculino
     * femenino
     * no_binario
     * prefiere_no_decir

2. ESTADO CIVIL DEL PRODUCTOR
   - EstadoCivilProductor
     * soltero
     * casado
     * union_libre
     * divorciado
     * viudo
     * otro

==================== MODELOS ====================

1. PRODUCTOR - CREACIÓN
   - ProductorCrear
     * nombres
     * apellido_paterno
     * apellido_materno
     * fecha_nacimiento
     * genero
     * estado_civil
     * anios_experiencia
     * telefono
     * correo_electronico
     * tipo_productor_id
     * comunidad_id
     * municipio_id
     * localidad_id
     * ubicacion_id
     * user_id
     * username
     * password

2. PRODUCTOR - RESPUESTA
   - ProductorRespuesta
     * id
     * nombres
     * apellido_paterno
     * apellido_materno
     * telefono
     * correo_electronico
     * creado_en
     * actualizado_en

3. PRODUCTOR - ACTUALIZACIÓN DE VISUALIZADOR
   - ProductorVisualizadorActualizar
     * apellido_paterno
     * apellido_materno
     * fecha_nacimiento
     * genero
     * estado_civil
     * anios_experiencia
     * telefono
     * tipo_productor_id
     * comunidad_id
     * municipio_id
     * localidad_id
     * ubicacion_id

==================== FUNCIONALIDAD ====================

- Registro de productores: permite crear perfiles con información personal,
  datos de contacto, experiencia y ubicación.
- Información demográfica: contempla fecha de nacimiento, género y estado civil.
- Experiencia agrícola: permite registrar los años de experiencia del productor.
- Contacto: admite teléfono y correo electrónico validado mediante EmailStr.
- Clasificación: permite asociar un tipo de productor mediante tipo_productor_id.
- Ubicación territorial: permite relacionar al productor con comunidad,
  municipio, localidad y ubicación geográfica.
- Vinculación de usuarios: permite asociar un productor con una cuenta
  existente mediante user_id.
- Credenciales: contempla username y password opcionales para los procesos
  de creación que requieran datos de acceso.
- Respuesta de datos: proporciona el identificador UUID, información básica
  del productor y fechas de creación y actualización.
- Compatibilidad ORM: ProductorRespuesta utiliza ConfigDict(from_attributes=True)
  para permitir la construcción del esquema desde atributos de objetos.
- Conversión de visualizador: permite completar los datos faltantes de un
  usuario visualizador para convertirlo en productor.
- Conservación de información: la actualización de visualizador contempla
  conservar automáticamente los datos existentes del usuario.
"""
from datetime import date, datetime
from enum import Enum
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr

class GeneroProductor(str, Enum):
    masculino = "masculino"
    femenino = "femenino"
    no_binario = "no_binario"
    prefiere_no_decir = "prefiere_no_decir"


class EstadoCivilProductor(str, Enum):
    soltero = "soltero"
    casado = "casado"
    union_libre = "union_libre"
    divorciado = "divorciado"
    viudo = "viudo"
    otro = "otro"


class ProductorCrear(BaseModel):
    nombres: str

    apellido_paterno: Optional[str] = None
    apellido_materno: Optional[str] = None

    fecha_nacimiento: Optional[date] = None

    genero: Optional[GeneroProductor] = None
    estado_civil: Optional[EstadoCivilProductor] = None

    anios_experiencia: Optional[int] = None
    telefono: Optional[str] = None
    correo_electronico: Optional[EmailStr] = None

    tipo_productor_id: Optional[int] = None
    comunidad_id: Optional[UUID] = None
    municipio_id: Optional[int] = None
    localidad_id: Optional[int] = None
    ubicacion_id: Optional[UUID] = None

    # Cuenta de usuario existente que se desea vincular
    user_id: Optional[UUID] = None
    
    username: Optional[str] = None
    password: Optional[str] = None


class ProductorRespuesta(BaseModel):
    id: UUID
    nombres: str

    apellido_paterno: Optional[str] = None
    apellido_materno: Optional[str] = None
    telefono: Optional[str] = None
    correo_electronico: Optional[str] = None

    creado_en: Optional[datetime] = None
    actualizado_en: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class ProductorVisualizadorActualizar(BaseModel):
    """
    Datos que faltan para convertir un usuario visualizador
    en productor.

    Los datos existentes del usuario se conservan automáticamente.
    """

    apellido_paterno: Optional[str] = None
    apellido_materno: Optional[str] = None
    fecha_nacimiento: Optional[date] = None
    genero: Optional[GeneroProductor] = None
    estado_civil: Optional[EstadoCivilProductor] = None
    anios_experiencia: Optional[int] = None
    telefono: Optional[str] = None
    tipo_productor_id: Optional[int] = None
    comunidad_id: Optional[UUID] = None
    municipio_id: Optional[int] = None
    localidad_id: Optional[int] = None
    ubicacion_id: Optional[UUID] = None    

    