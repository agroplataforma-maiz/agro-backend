"""
Esquemas Pydantic: Información Sociocultural, Productores y Gestión de Personal

Descripción:
Define los esquemas Pydantic para administrar información sociocultural,
datos de productores, perfiles socioeconómicos, seguridad alimentaria,
redes de intercambio, registros culturales y relaciones entre productores
y personal técnico. También contempla la gestión de investigadores,
técnicos de campo y asignaciones de productores.

El archivo reúne diferentes módulos de información relacionados con
la dimensión social, cultural y operativa de la Agroplataforma.

==================== ENUMERACIONES ====================

No se definen enumeraciones en este archivo.

==================== MODELOS ====================

1. CATÁLOGOS SOCIOCULTURALES
   - TipoProductorBase
   - TipoProductorCreate
   - TipoProductor
   - LenguaBase
   - LenguaCreate
   - Lengua
   - PuebloOriginarioBase
   - PuebloOriginarioCreate
   - PuebloOriginario

2. PRODUCTORES
   - ProductorBase
   - ProductorCreate
   - ProductorUpdate
   - ProductorOut

3. CONSENTIMIENTOS
   - ConsentimientoBase
   - ConsentimientoCreate
   - ConsentimientoUpdate
   - ConsentimientoOut

4. PERFIL SOCIOECONÓMICO
   - PerfilSocioeconomicoBase
   - PerfilSocioeconomicoCreate
   - PerfilSocioeconomicoUpdate
   - PerfilSocioeconomicoOut

5. SEGURIDAD ALIMENTARIA
   - SeguridadAlimentariaBase
   - SeguridadAlimentariaCreate
   - SeguridadAlimentariaUpdate
   - SeguridadAlimentariaOut

6. RED DE INTERCAMBIO
   - RedIntercambioBase
   - RedIntercambioCreate
   - RedIntercambioUpdate
   - RedIntercambioOut

7. RELACIÓN PRODUCTOR - PRÁCTICA
   - ProductorPracticaBase
   - ProductorPracticaCreate
   - ProductorPracticaUpdate
   - ProductorPracticaOut

8. RELACIÓN PRODUCTOR - LENGUA
   - ProductorLenguaBase
   - ProductorLenguaCreate
   - ProductorLenguaUpdate
   - ProductorLenguaOut

9. VULNERABILIDAD CLIMÁTICA
   - VulnerabilidadClimaticaBase
   - VulnerabilidadClimaticaCreate
   - VulnerabilidadClimaticaUpdate
   - VulnerabilidadClimaticaOut

10. NOTIFICACIONES
    - NotificacionBase
    - NotificacionCreate
    - NotificacionUpdate
    - NotificacionOut

11. GEOLOCALIZACIÓN DE PRODUCTORES
    - GeolocalizacionProductorBase
    - GeolocalizacionProductorCreate
    - GeolocalizacionProductorUpdate
    - GeolocalizacionProductorOut

12. SABER TRADICIONAL
    - SaberTradicionalBase
    - SaberTradicionalCreate
    - SaberTradicionalUpdate
    - SaberTradicionalOut

13. RITUAL AGRÍCOLA
    - RitualAgricolaBase
    - RitualAgricolaCreate
    - RitualAgricolaUpdate
    - RitualAgricolaOut

14. NARRATIVA ORAL
    - NarrativaOralBase
    - NarrativaOralCreate
    - NarrativaOralUpdate
    - NarrativaOralOut

15. GASTRONOMÍA TRADICIONAL
    - GastronomiaTradicionalBase
    - GastronomiaTradicionalCreate
    - GastronomiaTradicionalUpdate
    - GastronomiaTradicionalOut

16. TRANSMISIÓN DEL CONOCIMIENTO
    - TransmisionConocimientoBase
    - TransmisionConocimientoCreate
    - TransmisionConocimientoUpdate
    - TransmisionConocimientoOut

17. IDENTIDAD CULTURAL
    - IdentidadCulturalBase
    - IdentidadCulturalCreate
    - IdentidadCulturalUpdate
    - IdentidadCulturalOut

18. NOMBRE DE LENGUA ORIGINARIA
    - NombreLenguaOriginariaBase
    - NombreLenguaOriginariaCreate
    - NombreLenguaOriginariaUpdate
    - NombreLenguaOriginariaOut

19. TÉCNICOS DE CAMPO
    - TecnicoCampoOut
    - TecnicoCampoCrear
    - TecnicoCampoRespuesta

20. ASIGNACIÓN TÉCNICO - PRODUCTOR
    - TecnicoProductorCreate
    - TecnicoProductorOut

21. INVESTIGADORES
    - InvestigadorCrear
    - InvestigadorRespuesta

==================== FUNCIONALIDAD ====================

- Catálogos socioculturales: administra tipos de productores, lenguas
  y pueblos originarios, incluyendo nombres propios, familias lingüísticas,
  variantes, claves INALI y regiones históricas.

- Productores: contempla información personal, fecha de nacimiento,
  género, estado civil, experiencia, contacto y ubicación territorial.

- Consentimientos: registra autorizaciones relacionadas con fotografías,
  tratamiento de datos y publicación de información, además de observaciones
  y responsables del registro.

- Perfil socioeconómico: permite documentar escolaridad, superficies
  agrícolas, cultivos, decisiones de siembra y diferentes indicadores
  físicos y de salud.

- Seguridad alimentaria: registra la composición del hogar, gastos
  alimentarios, disponibilidad de maíz, diversidad alimentaria, frecuencia
  de consumo de alimentos y respuestas relacionadas con indicadores ELCSA.

- Red de intercambio: permite documentar el intercambio de semillas,
  participación en ferias, decisiones sobre cultivos, servicios disponibles
  y recepción de capacitaciones.

- Relación productor-práctica: permite asociar productores con prácticas
  agrícolas mediante sus identificadores.

- Relación productor-lengua: permite registrar las lenguas que utiliza
  un productor e identificar si alguna es su lengua materna.

- Vulnerabilidad climática: contempla esquemas para creación, actualización
  y respuesta de información sobre vulnerabilidad climática. Los campos
  todavía están pendientes de definición.

- Notificaciones: permite registrar título, mensaje, tipo, estado de lectura,
  usuario destinatario y fechas relacionadas con el envío.

- Geolocalización de productores: contempla esquemas para gestionar
  información de ubicación de productores. Los campos todavía están
  pendientes de definición.

- Saber tradicional: permite documentar conocimientos agrícolas,
  descripciones en lengua originaria, formas de aprendizaje, generaciones,
  vigencia, importancia y evidencias multimedia.

- Ritual agrícola: registra rituales asociados a comunidades, lenguas,
  ciclos agrícolas, participantes, elementos utilizados, lugares de
  realización, vigencia y evidencias multimedia.

- Narrativa oral: permite registrar relatos, transcripciones, contenidos
  en lengua originaria, temas principales, vínculo con el maíz, contexto
  de narración y evidencias de audio o video.

- Gastronomía tradicional: contempla información de comunidad, nombre
  del platillo, nombre en lengua originaria y lengua asociada. Los demás
  campos están pendientes de definición.

- Transmisión del conocimiento: incluye esquemas para creación,
  actualización y respuesta, pero sus campos todavía no están definidos.

- Identidad cultural: incluye esquemas para creación, actualización
  y respuesta, pero sus campos todavía no están definidos.

- Nombre de lengua originaria: incluye esquemas para creación,
  actualización y respuesta, pero sus campos todavía no están definidos.

- Técnicos de campo: permite representar información del técnico,
  su cuenta de usuario, especialidad, zona asignada, estado de actividad
  y fechas de registro y actualización.

- Asignación técnico-productor: permite asociar técnicos de campo
  con productores, registrar el estado de la asignación, fechas,
  notas y responsables de asignar o finalizar la relación.

- Investigadores: contempla la creación y respuesta de información
  de investigadores, incluyendo credenciales, correo electrónico,
  nombre completo, institución, especialidad, ORCID, país y notas.

- Gestión de personal técnico: permite registrar técnicos de campo
  mediante credenciales, correo electrónico, nombre completo,
  institución, especialidad y notas.

==================== VALIDACIONES Y CONFIGURACIÓN ====================

- EmailStr: se utiliza para validar direcciones de correo electrónico
  en los esquemas de creación y respuesta de investigadores y técnicos.
- UUID: se utiliza en identificadores de productores, usuarios,
  consentimientos y relaciones de personal técnico.
- Configuración ORM: varios esquemas de respuesta utilizan
  from_attributes=True para permitir la lectura de atributos de objetos.
- Campos opcionales: diferentes modelos permiten registrar información
  parcial mediante campos Optional.
- Valores predeterminados: algunos campos incluyen valores iniciales,
  como autorizaciones de consentimiento en False, notificaciones
  no leídas y estados de asignación activos.
"""
from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional
from datetime import date, datetime
from uuid import UUID
from decimal import Decimal

# INFORMANTE

class InformanteBase(BaseModel):
    comunidad_id: Optional[UUID] = None
    productor_id: Optional[UUID] = None
    consentimiento_id: Optional[int] = None

    edad: Optional[int] = None
    genero: Optional[str] = None
    escolaridad: Optional[str] = None
    ocupacion_principal: Optional[str] = None
    lengua_materna: Optional[str] = None

    habla_espanol: Optional[bool] = True

    anios_cultivando_maiz: Optional[int] = None
    superficie_cultivo_ha: Optional[Decimal] = None

    es_custodio_semilla: Optional[bool] = False
    es_lider_comunitario: Optional[bool] = False
    es_curandero_tradicional: Optional[bool] = False
    es_agricultor_tradicional: Optional[bool] = True

    notas: Optional[str] = None


class InformanteCreate(InformanteBase):
    clave_anonima: str

class InformanteUpdate(BaseModel):
    clave_anonima: Optional[str] = None

    comunidad_id: Optional[UUID] = None
    productor_id: Optional[UUID] = None
    consentimiento_id: Optional[int] = None

    edad: Optional[int] = None
    genero: Optional[str] = None
    escolaridad: Optional[str] = None
    ocupacion_principal: Optional[str] = None
    lengua_materna: Optional[str] = None

    habla_espanol: Optional[bool] = None

    anios_cultivando_maiz: Optional[int] = None
    superficie_cultivo_ha: Optional[Decimal] = None

    es_custodio_semilla: Optional[bool] = None
    es_lider_comunitario: Optional[bool] = None
    es_curandero_tradicional: Optional[bool] = None
    es_agricultor_tradicional: Optional[bool] = None

    notas: Optional[str] = None


class InformanteOut(InformanteBase):
    id: int
    uuid: Optional[UUID] = None
    clave_anonima: str

    fecha_registro: Optional[datetime] = None
    creado_en: datetime
    actualizado_en: datetime

    model_config = ConfigDict(from_attributes=True)

# =================== SOCIOCULTURAL ===================
class TipoProductorBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class TipoProductorCreate(TipoProductorBase):
	pass
class TipoProductor(TipoProductorBase):
	id: int
	class Config:
		from_attributes = True

class LenguaBase(BaseModel):
	nombre: str
	nombre_original: Optional[str] = None
	familia_linguistica: Optional[str] = None
	variante: Optional[str] = None
	clave_inali: Optional[str] = None
class LenguaCreate(LenguaBase):
	pass
class Lengua(LenguaBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class PuebloOriginarioBase(BaseModel):
	nombre: str
	nombre_propio: Optional[str] = None
	lengua_id: Optional[int] = None
	region_historica: Optional[str] = None
	municipios_presencia: Optional[str] = None
class PuebloOriginarioCreate(PuebloOriginarioBase):
	pass
class PuebloOriginario(PuebloOriginarioBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

# Utilidad para Config de Pydantic v2
class Config:
    from_attributes = True


# --- PRODUCTOR ---
class ProductorBase(BaseModel):
    nombres: Optional[str]  # Nombres del productor
    apellido_paterno: Optional[str]  # Apellido paterno
    apellido_materno: Optional[str]  # Apellido materno
    fecha_nacimiento: Optional[date]  # Fecha de nacimiento
    genero: Optional[str] = None  # Género del productor
    estado_civil: Optional[str] = None  # Estado civil
    anios_experiencia: Optional[int]  # Años de experiencia en la actividad
    telefono: Optional[str]  # Teléfono de contacto
    correo_electronico: Optional[str] = None  # Correo electrónico (opcional)
    tipo_productor_id: Optional[int]  # FK tipo de productor
    municipio_id: Optional[int]  # FK municipio
    localidad_id: Optional[int]  # FK localidad
    fecha_registro: Optional[date]  # Fecha de registro de datos

class ProductorCreate(ProductorBase):
    pass

class ProductorUpdate(ProductorBase):
    pass

class ProductorOut(ProductorBase):
    id: int
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True


# =================== CONSENTIMIENTO ===================

class ConsentimientoBase(BaseModel):
    productor_id: UUID
    fecha: Optional[date] = None
    tipo: Optional[str] = None

    autoriza_foto: bool = False
    autoriza_datos: bool = False
    autoriza_publicacion: bool = False

    observaciones: Optional[str] = None


class ConsentimientoCreate(ConsentimientoBase):
    pass


class ConsentimientoUpdate(BaseModel):
    fecha: Optional[date] = None
    tipo: Optional[str] = None

    autoriza_foto: Optional[bool] = None
    autoriza_datos: Optional[bool] = None
    autoriza_publicacion: Optional[bool] = None

    observaciones: Optional[str] = None


class ConsentimientoOut(ConsentimientoBase):
    id: int
    registrado_por: Optional[UUID] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


# --- PERFIL SOCIOECONOMICO ---
class PerfilSocioeconomicoBase(BaseModel):
    productor_id: int
    escolaridad: Optional[str]
    superficie_total_ha: Optional[float]
    superficie_maiz_ha: Optional[float]
    otros_cultivos: Optional[str]
    decision_siembra: Optional[str]
    peso_kg: Optional[float]
    talla_cm: Optional[float]
    imc: float = None
    pct_grasa: Optional[float]
    circunferencia_cintura_cm: Optional[float]
    circunferencia_cadera_cm: Optional[float]
    diagnostico_enfermedad: Optional[str]

class PerfilSocioeconomicoCreate(PerfilSocioeconomicoBase):
    pass

class PerfilSocioeconomicoUpdate(PerfilSocioeconomicoBase):
    pass

class PerfilSocioeconomicoOut(PerfilSocioeconomicoBase):
    id: int
    created_at: Optional[str]
    updated_at: Optional[str]
    class Config:
        from_attributes = True


# --- SEGURIDAD ALIMENTARIA ---
class SeguridadAlimentariaBase(BaseModel):
    productor_id: int
    num_personas_hogar: Optional[int]
    num_hombres_adultos: Optional[int]
    num_mujeres_adultas: Optional[int]
    num_ninos: Optional[int]
    num_ninas: Optional[int]
    gasto_semanal_maiz: Optional[float]
    gasto_semanal_frijol: Optional[float]
    produce_suficiente_maiz: Optional[str]
    alimentacion_variada: Optional[bool]
    alimentacion_variada_razon: Optional[str]
    freq_tortilla: Optional[str]
    freq_tamales: Optional[str]
    freq_atole: Optional[str]
    freq_pozole: Optional[str]
    otros_alimentos: Optional[str]
    elcsa_preocupacion: Optional[int]
    elcsa_poca_variedad: Optional[int]
    elcsa_salto_comida: Optional[int]
    elcsa_comio_menos: Optional[int]
    elcsa_sintio_hambre: Optional[int]
    elcsa_dejo_comer_dia: Optional[int]

class SeguridadAlimentariaCreate(SeguridadAlimentariaBase):
    pass

class SeguridadAlimentariaUpdate(SeguridadAlimentariaBase):
    pass

class SeguridadAlimentariaOut(SeguridadAlimentariaBase):
    id: int
    created_at: Optional[str]
    updated_at: Optional[str]
    class Config:
        from_attributes = True


# --- RED INTERCAMBIO ---
class RedIntercambioBase(BaseModel):
    productor_id: int
    frecuencia_intercambio_semilla: Optional[str]
    participa_ferias_semillas: Optional[bool]
    ferias_descripcion: Optional[str]
    decision_cultivos: Optional[str]
    servicio_agua_entubada: Optional[bool]
    servicio_electricidad: Optional[bool]
    servicio_internet: Optional[bool]
    servicio_drenaje: Optional[bool]
    tiene_telefono_movil: Optional[bool]
    tiene_radio: Optional[bool]
    recibio_capacitacion: Optional[bool]
    capacitacion_fuente: Optional[str]

class RedIntercambioCreate(RedIntercambioBase):
    pass

class RedIntercambioUpdate(RedIntercambioBase):
    pass

class RedIntercambioOut(RedIntercambioBase):
    id: int
    created_at: Optional[str]
    updated_at: Optional[str]
    class Config:
        from_attributes = True

# --- PRODUCTOR PRACTICA ---
class ProductorPracticaCrear(BaseModel):
    productor_id: UUID
    practica_id: int


class ProductorPracticaActualizar(BaseModel):
    practica_id_nueva: int


class ProductorPracticaRespuesta(BaseModel):
    productor_id: UUID
    practica_id: int
    codigo: str
    nombre: str
    descripcion: Optional[str] = None
    tipo_id: Optional[int] = None

# --- PRODUCTOR LENGUA ---
class ProductorLenguaBase(BaseModel):
    productor_id: int
    lengua_id: int
    es_materna: Optional[bool]

class ProductorLenguaCreate(ProductorLenguaBase):
    pass

class ProductorLenguaUpdate(ProductorLenguaBase):
    pass

class ProductorLenguaOut(ProductorLenguaBase):
    class Config:
        from_attributes = True

# --- VULNERABILIDAD CLIMATICA ---
class VulnerabilidadClimaticaBase(BaseModel):
    # Agrega aquí los campos según el modelo
    pass

class VulnerabilidadClimaticaCreate(VulnerabilidadClimaticaBase):
    pass

class VulnerabilidadClimaticaUpdate(VulnerabilidadClimaticaBase):
    pass

class VulnerabilidadClimaticaOut(VulnerabilidadClimaticaBase):
    class Config:
        from_attributes = True


# --- NOTIFICACION ---
class NotificacionBase(BaseModel):
    usuario_id: Optional[int] = None
    titulo: str
    mensaje: str
    tipo: Optional[str] = "informacion"
    leida: Optional[bool] = False

class NotificacionCreate(NotificacionBase):
    pass

class NotificacionUpdate(BaseModel):
    titulo: Optional[str] = None
    mensaje: Optional[str] = None
    tipo: Optional[str] = None
    leida: Optional[bool] = None

class NotificacionOut(NotificacionBase):
    id: int
    fecha_envio: Optional[datetime]
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    class Config:
        from_attributes = True

# --- GEOLOCALIZACION PRODUCTOR ---
class GeolocalizacionProductorBase(BaseModel):
    # Agrega aquí los campos según el modelo
    pass

class GeolocalizacionProductorCreate(GeolocalizacionProductorBase):
    pass

class GeolocalizacionProductorUpdate(GeolocalizacionProductorBase):
    pass

class GeolocalizacionProductorOut(GeolocalizacionProductorBase):
    class Config:
        from_attributes = True

# --- CULTURALES ---
# --- SABER TRADICIONAL ---
class SaberTradicionalBase(BaseModel):
    productor_id: int
    comunidad_id: int
    categoria: Optional[str]
    descripcion: Optional[str]
    descripcion_lengua_orig: Optional[str]
    lengua_id: Optional[int]
    aprendio_de: Optional[str]
    generaciones_estimadas: Optional[int]
    esta_vigente: Optional[bool]
    razon_perdida: Optional[str]
    considera_importante: Optional[bool]
    importancia_descripcion: Optional[str]
    tiene_evidencia_audio: Optional[bool]
    tiene_evidencia_video: Optional[bool]
    tiene_evidencia_foto: Optional[bool]
    ruta_archivo_multimedia: Optional[str]
    fecha_registro: Optional[date]
    registrado_por: Optional[str]

class SaberTradicionalCreate(SaberTradicionalBase):
    pass

class SaberTradicionalUpdate(SaberTradicionalBase):
    pass

class SaberTradicionalOut(SaberTradicionalBase):
    id: int
    created_at: Optional[str]
    updated_at: Optional[str]
    class Config:
        from_attributes = True


# --- RITUAL AGRICOLA ---
class RitualAgricolaBase(BaseModel):
    comunidad_id: int
    nombre: str
    nombre_lengua_orig: Optional[str]
    lengua_id: Optional[int]
    tipo: Optional[str]
    mes_aproximado: Optional[int]
    vinculado_ciclo_agricola: Optional[str]
    descripcion: Optional[str]
    descripcion_lengua_orig: Optional[str]
    participantes: Optional[str]
    elementos_utilizados: Optional[str]
    lugar_realizacion: Optional[str]
    frecuencia_actual: Optional[str]
    esta_vigente: Optional[bool]
    razon_perdida: Optional[str]
    esfuerzos_recuperacion: Optional[str]
    tiene_evidencia_audio: Optional[bool]
    tiene_evidencia_video: Optional[bool]
    tiene_evidencia_foto: Optional[bool]
    ruta_archivo_multimedia: Optional[str]
    fecha_registro: Optional[date]
    registrado_por: Optional[str]

class RitualAgricolaCreate(RitualAgricolaBase):
    pass

class RitualAgricolaUpdate(RitualAgricolaBase):
    pass

class RitualAgricolaOut(RitualAgricolaBase):
    id: int
    created_at: Optional[str]
    updated_at: Optional[str]
    class Config:
        from_attributes = True


# --- NARRATIVA ORAL ---
class NarrativaOralBase(BaseModel):
    comunidad_id: int
    productor_id: int
    tipo: Optional[str]
    titulo: Optional[str]
    titulo_lengua_orig: Optional[str]
    lengua_id: Optional[int]
    contenido_resumen: Optional[str]
    contenido_transcripcion: Optional[str]
    contenido_lengua_orig: Optional[str]
    temas_principales: Optional[str]
    vinculo_maiz: Optional[str]
    circunstancia_narracion: Optional[str]
    audiencia_habitual: Optional[str]
    aprendio_de: Optional[str]
    generaciones_estimadas: Optional[int]
    esta_vigente: Optional[bool]
    tiene_audio: Optional[bool]
    tiene_video: Optional[bool]
    ruta_archivo_multimedia: Optional[str]
    fecha_registro: Optional[date]
    registrado_por: Optional[str]

class NarrativaOralCreate(NarrativaOralBase):
    pass

class NarrativaOralUpdate(NarrativaOralBase):
    pass

class NarrativaOralOut(NarrativaOralBase):
    id: int
    created_at: Optional[str]
    updated_at: Optional[str]
    class Config:
        from_attributes = True


# --- GASTRONOMIA TRADICIONAL ---
class GastronomiaTradicionalBase(BaseModel):
    comunidad_id: int
    nombre_platillo: str
    nombre_lengua_orig: Optional[str]
    lengua_id: Optional[int]
    # Agrega aquí los campos restantes según el modelo

class GastronomiaTradicionalCreate(GastronomiaTradicionalBase):
    pass

class GastronomiaTradicionalUpdate(GastronomiaTradicionalBase):
    pass

class GastronomiaTradicionalOut(GastronomiaTradicionalBase):
    id: int
    created_at: Optional[str]
    updated_at: Optional[str]
    class Config:
        from_attributes = True


# --- TRANSMISION CONOCIMIENTO ---
class TransmisionConocimientoBase(BaseModel):
    # Agrega aquí los campos según el modelo
    pass

class TransmisionConocimientoCreate(TransmisionConocimientoBase):
    pass

class TransmisionConocimientoUpdate(TransmisionConocimientoBase):
    pass

class TransmisionConocimientoOut(TransmisionConocimientoBase):
    id: int
    created_at: Optional[str]
    updated_at: Optional[str]
    class Config:
        from_attributes = True


# --- IDENTIDAD CULTURAL ---
class IdentidadCulturalBase(BaseModel):
    # Agrega aquí los campos según el modelo
    pass

class IdentidadCulturalCreate(IdentidadCulturalBase):
    pass

class IdentidadCulturalUpdate(IdentidadCulturalBase):
    pass

class IdentidadCulturalOut(IdentidadCulturalBase):
    id: int
    created_at: Optional[str]
    updated_at: Optional[str]
    class Config:
        from_attributes = True


# --- NOMBRE LENGUA ORIGINARIA ---
class NombreLenguaOriginariaBase(BaseModel):
    # Agrega aquí los campos según el modelo
    pass

class NombreLenguaOriginariaCreate(NombreLenguaOriginariaBase):
    pass

class NombreLenguaOriginariaUpdate(NombreLenguaOriginariaBase):
    pass

class NombreLenguaOriginariaOut(NombreLenguaOriginariaBase):
    id: int
    created_at: Optional[str]
    updated_at: Optional[str]
    class Config:
        from_attributes = True

class TecnicoCampoOut(BaseModel):
    id: UUID
    user_id: UUID
    especialidad: Optional[str] = None
    zona_asignada: Optional[str] = None
    activo: bool = True
    creado_en: datetime
    actualizado_en: datetime

    class Config:
        from_attributes = True

class TecnicoProductorCreate(BaseModel):
    tecnico_campo_id: UUID
    productor_id: UUID
    estado: Optional[str] = "activo"
    notas: Optional[str] = None


class TecnicoProductorOut(BaseModel):
    id: UUID
    tecnico_campo_id: UUID
    productor_id: UUID
    estado: str
    fecha_asignacion: datetime
    fecha_finalizacion: Optional[datetime] = None
    notas: Optional[str] = None
    motivo_finalizacion: Optional[str] = None
    asignado_por_usuario_id: Optional[UUID] = None
    finalizado_por_usuario_id: Optional[UUID] = None
    creado_en: datetime
    actualizado_en: datetime

    class Config:
        from_attributes = True             

class InvestigadorCrear(BaseModel):
    username: str
    email: EmailStr
    password: str
    nombre_completo: str

    institucion: Optional[str] = None
    especialidad: Optional[str] = None
    orcid: Optional[str] = None
    pais: Optional[str] = None
    notas: Optional[str] = None


class InvestigadorRespuesta(BaseModel):
    id: UUID
    user_id: UUID
    username: str
    email: EmailStr
    nombre_completo: str
    rol: str

    institucion: Optional[str] = None
    especialidad: Optional[str] = None
    orcid: Optional[str] = None
    pais: Optional[str] = None
    notas: Optional[str] = None

class TecnicoCampoCrear(BaseModel):
    username: str
    email: EmailStr
    password: str
    nombre_completo: str

    institucion: Optional[str] = None
    especialidad: Optional[str] = None
    notas: Optional[str] = None


class TecnicoCampoRespuesta(BaseModel):
    id: UUID
    user_id: UUID
    username: str
    email: EmailStr
    nombre_completo: str
    rol: str
    activo: bool

    institucion: Optional[str] = None
    especialidad: Optional[str] = None
    notas: Optional[str] = None

    class Config:
        from_attributes = True    