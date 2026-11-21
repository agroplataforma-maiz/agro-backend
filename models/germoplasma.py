"""
Módulo: Modelos de germoplasma
Descripción:
    Define los modelos SQLAlchemy para los catálogos y el registro
    de germoplasma de maíz de la Agroplataforma.

==================== CATÁLOGOS ====================

1. RazaMaiz
   Tabla: catalogo.raza_maiz

2. ColorGrano
   Tabla: catalogo.color_grano

3. EstadoConservacion
   Tabla: catalogo.estado_conservacion

4. UsoMaiz
   Tabla: catalogo.uso_maiz

==================== REGISTRO PRINCIPAL ====================

5. Germoplasma
   Tabla: core.germoplasma
   → Registra accesiones de maíz, origen, características y conservación.
"""
from database import Base
from sqlalchemy import Column, Integer, String, Text, Boolean, TIMESTAMP, SmallInteger, Date, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID

from database import Base

class RazaMaiz(Base):
    __tablename__ = "raza_maiz"
    __table_args__ = {"schema": "catalogo"}

    id = Column(Integer, primary_key=True)
    codigo = Column(String(30), unique=True, nullable=False)
    nombre = Column(String(100), nullable=False)
    descripcion = Column(Text)
    region_origen = Column(String(100))
    tipo_ciclo = Column(String(50))
    es_nativa = Column(Boolean, default=True)
    creado_en = Column(TIMESTAMP(timezone=True), server_default=text("now()"), nullable=False)
    actualizado_en = Column(TIMESTAMP(timezone=True), server_default=text("now()"), nullable=False)

class ColorGrano(Base):
	__tablename__ = "color_grano"
	__table_args__ = {"schema": "catalogo"}

	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(50), unique=True, nullable=False)
	descripcion = Column(Text)
	es_nativo = Column(Boolean, default=True)
	creado_en = Column(TIMESTAMP(timezone=True), server_default=text("now()"), nullable=False)
	actualizado_en = Column(TIMESTAMP(timezone=True), server_default=text("now()"), nullable=False)
	

class EstadoConservacion(Base):
    __tablename__ = "estado_conservacion"
    __table_args__ = {"schema": "catalogo"}

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(50), unique=True, nullable=False)
    descripcion = Column(Text)
    nivel_riesgo = Column(SmallInteger)
    creado_en = Column(TIMESTAMP(timezone=True), server_default=text("now()"), nullable=False)
    actualizado_en = Column(TIMESTAMP(timezone=True), server_default=text("now()"), nullable=False)

class UsoMaiz(Base):
	__tablename__ = "uso_maiz"
	__table_args__ = {"schema": "catalogo"}
	
	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(100), unique=True, nullable=False)
	descripcion = Column(Text)
	created_at = Column(TIMESTAMP)
	updated_at = Column(TIMESTAMP)

class Germoplasma(Base):
    __tablename__ = "germoplasma"
    __table_args__ = {"schema": "core"}

    id = Column(UUID(as_uuid=True), primary_key=True, server_default=text("uuid_generate_v4()"),)
    identificador = Column(String(200), unique=True, nullable=False)
    codigo_accesion = Column(String(30), unique=True, nullable=False)
    nombre_local = Column(String(200), nullable=False)
    nombre_asignado_productor = Column(String(200), nullable=False)
    nombre_lengua_orig = Column(String(200))
    raza_id = Column(Integer, ForeignKey("catalogo.raza_maiz.id", onupdate="CASCADE", ondelete="SET NULL",),)
    color_grano_id = Column(Integer, ForeignKey("catalogo.color_grano.id", onupdate="CASCADE", ondelete="SET NULL",),)
    ciclo_vegetativo = Column(String(50))
    duracion_dias = Column(SmallInteger)
    estado_conservacion_id = Column(Integer, ForeignKey("catalogo.estado_conservacion.id", onupdate="CASCADE", ondelete="SET NULL",),)
    origen_muestra_id = Column(Integer, ForeignKey("trazabilidad.origen_material_agricola.id", onupdate="CASCADE", ondelete="SET NULL",),)
    comunidad_id = Column(UUID(as_uuid=True), ForeignKey("core.comunidad.id", onupdate="CASCADE", ondelete="RESTRICT",), nullable=False,)
    ubicacion_id = Column(UUID(as_uuid=True), ForeignKey("core.ubicacion.id", onupdate="CASCADE", ondelete="SET NULL",),)
    tecnico_id = Column(UUID(as_uuid=True), ForeignKey("sistema.usuario.id", onupdate="CASCADE", ondelete="SET NULL",), nullable=True,)
    productor_id = Column(UUID(as_uuid=True), ForeignKey("sistema.usuario.id", onupdate="CASCADE", ondelete="SET NULL",), nullable=True,)
    notas = Column(Text)
    estado = Column(String(20), nullable=False, server_default=text("'activo'"),)
    fecha_registro = Column(Date, server_default=text("CURRENT_DATE"),)
    creado_en = Column(TIMESTAMP(timezone=True), server_default=text("now()"),)
    actualizado_en = Column(TIMESTAMP(timezone=True), server_default=text("now()"),)
    fuente_id = Column(Integer, ForeignKey("trazabilidad.fuente.id", onupdate="CASCADE", ondelete="SET NULL",), nullable=True,)