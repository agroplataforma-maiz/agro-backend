"""
Módulo: Modelos culturales
Descripción:
    Define los modelos SQLAlchemy para gestionar los catálogos y registros
    culturales relacionados con el maíz y las comunidades.

==================== CATÁLOGOS ====================

1. TipoRitualAgricola
   Tabla: catalogo.tipo_ritual_agricola

2. TipoNarrativaOral
   Tabla: catalogo.tipo_narrativa_oral

3. CategoriaSaberAgricola
   Tabla: catalogo.categoria_saber_agricola

4. Ocasion
   Tabla: catalogo.ocasion

5. MecanismoTransmision
   Tabla: catalogo.mecanismo_transmision

6. VinculoMaiz
   Tabla: catalogo.vinculo_maiz

==================== REGISTROS CULTURALES ====================

7. SaberTradicional
   Tabla: cultural.saber_tradicional

8. RitualAgricola
   Tabla: cultural.ritual_agricola

9. NarrativaOral
   Tabla: cultural.narrativa_oral

10. GastronomiaTradicional
    Tabla: cultural.gastronomia_tradicional

11. TransmisionConocimiento
    Tabla: cultural.transmision_conocimiento

12. IdentidadCultural
    Tabla: cultural.identidad_cultural

13. NombreLenguaOriginaria
    Tabla: cultural.nombre_lengua_originaria
"""
from sqlalchemy import Boolean, Column, Date, ForeignKey, Integer, SmallInteger, String, Text, TIMESTAMP, func, CheckConstraint, text, UniqueConstraint
from database import Base
from sqlalchemy.dialects.postgresql import UUID

# =================== CULTURAL ===================
class TipoRitualAgricola(Base):
	__tablename__ = "tipo_ritual_agricola"
	__table_args__ = {"schema": "catalogo"}

	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(60), unique=True, nullable=False)
	descripcion = Column(Text)
	created_at = Column(TIMESTAMP)
	updated_at = Column(TIMESTAMP)

class NarrativaOral(Base):
    __tablename__ = "narrativa_oral"
    __table_args__ = (
        CheckConstraint(
            "generaciones_estimadas >= 0",
            name="narrativa_oral_generaciones_estimadas_check"
        ),
        {"schema": "cultural"}
    )
    id = Column(Integer, primary_key=True, autoincrement=True)
    comunidad_id = Column(UUID(as_uuid=True), ForeignKey("core.comunidad.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    productor_id = Column(UUID(as_uuid=True), ForeignKey("core.productor.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    tipo_narrativa_oral_id = Column(Integer, ForeignKey("catalogo.tipo_narrativa_oral.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    titulo = Column(String(300))
    titulo_lengua_orig = Column(String(300))
    lengua_id = Column(Integer, ForeignKey("catalogo.lengua.id"))
    contenido_resumen = Column(Text, nullable=False)
    contenido_transcripcion = Column(Text)
    contenido_lengua_orig = Column(Text)
    temas_principales = Column(Text)
    vinculo_maiz_id = Column(Integer, ForeignKey("catalogo.vinculo_maiz.id", onupdate="CASCADE", ondelete="SET NULL"))
    descripcion_vinculo_maiz = Column(Text)
    circunstancia_narracion = Column(Text)
    audiencia_habitual = Column(String(100))
    aprendio_de = Column(String(100))
    generaciones_estimadas = Column(SmallInteger)
    esta_vigente = Column(Boolean, default=True, server_default=text("true"))
    tiene_audio = Column(Boolean, default=False, server_default=text("false"))
    tiene_video = Column(Boolean, default=False, server_default=text("false"))
    ruta_archivo_multimedia = Column(String(500))
    fecha_registro = Column(Date, server_default=text("CURRENT_DATE"))
    registrado_por = Column(String(150))
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now())

class CategoriaSaberAgricola(Base):
	__tablename__ = "categoria_saber_agricola"
	__table_args__ = {"schema": "catalogo"}

	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(80), unique=True, nullable=False)
	descripcion = Column(Text)
	created_at = Column(TIMESTAMP)
	updated_at = Column(TIMESTAMP)

class Ocasion(Base):
	__tablename__ = "ocasion"
	__table_args__ = {"schema": "catalogo"}

	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(80), unique=True, nullable=False)
	descripcion = Column(Text)
	created_at = Column(TIMESTAMP)
	updated_at = Column(TIMESTAMP)

class MecanismoTransmision(Base):
	__tablename__ = "mecanismo_transmision"
	__table_args__ = {"schema": "catalogo"}

	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(50), unique=True, nullable=False)
	descripcion = Column(Text)
    # productor_id eliminado, ya no es parte del modelo
	created_at = Column(TIMESTAMP)
	updated_at = Column(TIMESTAMP)

class VinculoMaiz(Base):
	__tablename__ = "vinculo_maiz"
	__table_args__ = {"schema": "catalogo"}

	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(50), unique=True, nullable=False)
	descripcion = Column(Text)
	created_at = Column(TIMESTAMP)
	updated_at = Column(TIMESTAMP)
 
 # Modelos culturales (solo ejemplo, puedes expandir igual que los sociales)
class SaberTradicional(Base):
    __tablename__ = "saber_tradicional"
    __table_args__ = {'schema': 'cultural'}

    id = Column(Integer, primary_key=True)
    # Relaciones principales
    productor_id = Column(UUID(as_uuid=True), ForeignKey("core.productor.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False)
    comunidad_id = Column(UUID(as_uuid=True), ForeignKey("core.comunidad.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False)
    categoria_saber_agricola_id = Column(Integer, ForeignKey("catalogo.categoria_saber_agricola.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False)
    # Información del saber tradicional
    descripcion = Column(Text, nullable=False)
    descripcion_lengua_orig = Column(Text)
    lengua_id = Column(Integer, ForeignKey("catalogo.lengua.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False)
    # Transmisión generacional
    aprendio_de = Column(String(50))
    generaciones_estimadas = Column(SmallInteger)
    # Vigencia e importancia
    esta_vigente = Column(Boolean, default=True, server_default="true")
    razon_perdida = Column(Text)
    considera_importante = Column(Boolean, default=True, server_default="true")
    importancia_descripcion = Column(Text)
    # Evidencias multimedia
    tiene_evidencia_audio = Column(Boolean, default=False, server_default="false")
    tiene_evidencia_video = Column(Boolean, default=False, server_default="false")
    tiene_evidencia_foto = Column(Boolean, default=False, server_default="false")
    ruta_archivo_multimedia = Column(String(500))
    # Registro y auditoría
    fecha_registro = Column(Date, server_default=func.current_date())
    registrado_por = Column(String(150))
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now())


# --- MODELOS CULTURALES FALTANTES ---
class RitualAgricola(Base):
    __tablename__ = "ritual_agricola"
    __table_args__ = {'schema': 'cultural'}

    id = Column(Integer, primary_key=True)
    comunidad_id = Column(UUID(as_uuid=True), ForeignKey("core.comunidad.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False)
    nombre = Column(String(200), nullable=False)
    nombre_lengua_orig = Column(String(200))
    lengua_id = Column(Integer, ForeignKey("catalogo.lengua.id"))
    tipo_ritual_agricola_id = Column(Integer, ForeignKey("catalogo.tipo_ritual_agricola.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False)
    mes_aproximado = Column(SmallInteger)
    vinculado_ciclo_agricola = Column(String(30))
    descripcion = Column(Text, nullable=False)
    descripcion_lengua_orig = Column(Text)
    participantes = Column(Text)
    elementos_utilizados = Column(Text)
    lugar_realizacion = Column(String(200))
    frecuencia_actual = Column(String(30))
    esta_vigente = Column(Boolean, default=True, server_default="true")
    razon_perdida = Column(Text)
    esfuerzos_recuperacion = Column(Text)
    tiene_evidencia_audio = Column(Boolean, default=False, server_default="false")
    tiene_evidencia_video = Column(Boolean, default=False, server_default="false")
    tiene_evidencia_foto = Column(Boolean, default=False, server_default="false")
    ruta_archivo_multimedia = Column(String(500))
    fecha_registro = Column(Date, server_default=func.current_date())
    registrado_por = Column(String(150))
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now())

# class NarrativaOral(Base):
#     __tablename__ = "narrativa_oral"
#     __table_args__ = {'schema': 'cultural'}

#     id = Column(Integer, primary_key=True)
#     comunidad_id = Column(Integer, ForeignKey('catalogo.comunidad.id'))
#     productor_id = Column(UUID(as_uuid=True), ForeignKey("core.productor.id", ondelete="CASCADE", onupdate="CASCADE"))
#     tipo_narrativa_oral_id = Column(Integer, ForeignKey('catalogo.tipo_narrativa_oral.id'))
#     titulo = Column(String(200))
#     titulo_lengua_orig = Column(String(200))
#     lengua_id = Column(Integer, ForeignKey('catalogo.lengua.id'))
#     contenido_resumen = Column(Text)
#     contenido_transcripcion = Column(Text)
#     contenido_lengua_orig = Column(Text)
#     temas_principales = Column(Text)
#     vinculo_maiz_id = Column(Integer, ForeignKey('catalogo.vinculo_maiz.id'))
#     descripcion_vinculo_maiz = Column(Text)
#     circunstancia_narracion = Column(Text)
#     audiencia_habitual = Column(String(200))
#     aprendio_de = Column(String(80))
#     generaciones_estimadas = Column(SmallInteger)
#     esta_vigente = Column(Boolean, default=True)
#     tiene_audio = Column(Boolean, default=False)
#     tiene_video = Column(Boolean, default=False)
#     ruta_archivo_multimedia = Column(String(500))
#     fecha_registro = Column(Date)
#     registrado_por = Column(String(150))
#     created_at = Column(TIMESTAMP)
#     updated_at = Column(TIMESTAMP)

# ==========================================================
# GASTRONOMÍA TRADICIONAL
# ==========================================================

class GastronomiaTradicional(Base):
    __tablename__ = "gastronomia_tradicional"

    __table_args__ = (
        CheckConstraint(
            "frecuencia_preparacion IN "
            "('diaria', 'semanal', 'mensual', 'estacional', 'festiva', 'en_desuso')",
            name="gastronomia_tradicional_frecuencia_preparacion_check"
        ),
        {"schema": "cultural"}
)
    id = Column(Integer, primary_key=True, autoincrement=True)
    comunidad_id = Column(UUID(as_uuid=True), ForeignKey("core.comunidad.id", onupdate="CASCADE", ondelete="CASCADE"), nullable=False)
    nombre_platillo = Column(String(200), nullable=False)
    nombre_lengua_orig = Column(String(200))
    lengua_id = Column(Integer, ForeignKey("catalogo.lengua.id"))
    uso_maiz_id = Column(Integer, ForeignKey("catalogo.uso_maiz.id", onupdate="CASCADE", ondelete="SET NULL"))
    ocasion_id = Column(Integer, ForeignKey("catalogo.evento_contexto.id", onupdate="CASCADE", ondelete="SET NULL"))
    ingredientes_principales = Column(Text)
    descripcion_preparacion = Column(Text)
    descripcion_lengua_orig = Column(Text)
    variedad_maiz_preferida = Column(String(200))
    color_grano_preferido = Column(String(100))
    significado_cultural = Column(Text)
    vinculo_ritual = Column(Boolean, default=False, server_default=text("false"))
    ritual_asociado = Column(String(200))
    frecuencia_preparacion = Column(String(30))
    esta_vigente = Column(Boolean, default=True, server_default=text("true"))
    razon_perdida = Column(Text)
    tiene_foto = Column(Boolean, default=False, server_default=text("false"))
    tiene_video = Column(Boolean, default=False, server_default=text("false"))
    ruta_archivo_multimedia = Column(String(500))
    fecha_registro = Column(Date, server_default=text("CURRENT_DATE"))
    registrado_por = Column(String(150))
    created_at = Column(TIMESTAMP, server_default=func.now())
    updated_at = Column(TIMESTAMP, server_default=func.now())

# ==========================================================
# RELACIÓN GASTRONOMÍA - PRODUCTOR
# ==========================================================

class GastronomiaProductor(Base):
    __tablename__ = "gastronomia_productor"
    __table_args__ = {"schema": "cultural"}
    gastronomia_id = Column(Integer, ForeignKey("cultural.gastronomia_tradicional.id", onupdate="CASCADE", ondelete="CASCADE"), primary_key=True, nullable=False)
    productor_id = Column(UUID(as_uuid=True), ForeignKey("core.productor.id", onupdate="CASCADE", ondelete="CASCADE"), primary_key=True, nullable=False)
    es_preparador = Column(Boolean, default=True, server_default=text("true"))

class TransmisionConocimiento(Base):
    __tablename__ = "transmision_conocimiento"
    __table_args__ = {"schema": "cultural"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    productor_id = Column(UUID(as_uuid=True), ForeignKey("core.productor.id"))
    recibio_conocimiento_familiar = Column(Boolean, default=False, server_default=text("false"))
    generacion_transmisora = Column(String(50))
    edad_inicio_aprendizaje = Column(SmallInteger)
    transmite_a_hijos = Column(Boolean, default=False, server_default=text("false"))
    transmite_a_nietos = Column(Boolean, default=False, server_default=text("false"))
    transmite_a_comunidad = Column(Boolean, default=False, server_default=text("false"))
    transmite_a_jovenes = Column(Boolean, default=False, server_default=text("false"))
    mecanismo_transmision_id = Column(Integer, ForeignKey("catalogo.mecanismo_transmision.id", onupdate="CASCADE", ondelete="SET NULL"))
    descripcion_transmision = Column(Text)
    hay_barreras = Column(Boolean, default=False, server_default=text("false"))
    barrera_migracion_jovenes = Column(Boolean, default=False, server_default=text("false"))
    barrera_desinteres = Column(Boolean, default=False, server_default=text("false"))
    barrera_escolarizacion = Column(Boolean, default=False, server_default=text("false"))
    barrera_cambio_cultivos = Column(Boolean, default=False, server_default=text("false"))
    barrera_perdida_lengua = Column(Boolean, default=False, server_default=text("false"))
    barreras_otras = Column(Text)
    percibe_riesgo_perdida = Column(Boolean, default=False, server_default=text("false"))
    nivel_riesgo_percibido = Column(String(20))
    descripcion_riesgo = Column(Text)
    tiene_iniciativas_preservacion = Column(Boolean, default=False, server_default=text("false"))
    descripcion_iniciativas = Column(Text)
    propuestas_preservacion = Column(Text)
    fecha_registro = Column(Date, server_default=text("CURRENT_DATE"))
    registrado_por = Column(String(150))
    created_at = Column(TIMESTAMP, server_default=text("now()"))
    updated_at = Column(TIMESTAMP, server_default=text("now()"))

class IdentidadCultural(Base):
    __tablename__ = "identidad_cultural"
    __table_args__ = {"schema": "cultural"}

    id = Column(Integer, primary_key=True, autoincrement=True)
    productor_id = Column(UUID(as_uuid=True), ForeignKey("core.productor.id"))
    se_identifica_etnia = Column(Boolean, default=False, server_default=text("false"))
    etnia_nombre = Column(String(100))
    habla_lengua_originaria = Column(Boolean, default=False, server_default=text("false"))
    lengua_id = Column(Integer, ForeignKey("catalogo.lengua.id"))
    nivel_dominio_lengua = Column(String(20))
    maiz_es_parte_identidad = Column(Boolean, default=False, server_default=text("false"))
    descripcion_vinculo_identidad = Column(Text)
    descripcion_vinculo_lengua_orig = Column(Text)
    se_siente_orgulloso_maiz_nativo = Column(Boolean, default=False, server_default=text("false"))
    razon_orgullo = Column(Text)
    valora_diversidad_variedades = Column(Boolean, default=False, server_default=text("false"))
    descripcion_valoracion = Column(Text)
    se_siente_guardian_semillas = Column(Boolean, default=False, server_default=text("false"))
    descripcion_responsabilidad = Column(Text)
    percibe_perdida_cultura_maiz = Column(Boolean, default=False, server_default=text("false"))
    descripcion_perdida_cultural = Column(Text)
    factores_perdida = Column(Text)
    apoyos_para_identidad = Column(Text)
    fecha_registro = Column(Date, server_default=text("CURRENT_DATE"))
    registrado_por = Column(String(150))
    created_at = Column(TIMESTAMP, server_default=text("now()"))
    updated_at = Column(TIMESTAMP, server_default=text("now()"))

class NombreLenguaOriginaria(Base):
    __tablename__ = "nombre_lengua_originaria"

    __table_args__ = (
        UniqueConstraint(
            "germoplasma_id",
            "lengua_id",
            "nombre",
            name="nombre_lengua_originaria_germoplasma_id_lengua_id_nombre_key"
        ),
        {"schema": "cultural"}
    )
    id = Column(Integer, primary_key=True, autoincrement=True)
    germoplasma_id = Column(UUID(as_uuid=True), ForeignKey("core.germoplasma.id"))
    lengua_id = Column(Integer, ForeignKey("catalogo.lengua.id"))
    comunidad_id = Column(UUID(as_uuid=True), ForeignKey("core.comunidad.id"))
    nombre = Column(String(300), nullable=False)
    transcripcion_fonetica = Column(String(300))
    escritura_oficial = Column(String(300))
    significado_literal = Column(Text)
    significado_cultural = Column(Text)
    contexto_uso = Column(Text)
    tiene_variantes = Column(Boolean, default=False, server_default=text("false"))
    variantes = Column(Text)
    informante_id = Column(UUID(as_uuid=True), ForeignKey("core.productor.id"))
    es_nombre_vigente = Column(Boolean, default=True, server_default=text("true"))
    notas_linguisticas = Column(Text)
    fecha_registro = Column(Date, server_default=text("CURRENT_DATE"))
    registrado_por = Column(String(150))
    created_at = Column(TIMESTAMP, server_default=text("now()"))
    updated_at = Column(TIMESTAMP, server_default=text("now()"))