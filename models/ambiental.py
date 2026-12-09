"""
Módulo: Modelos ambientales
Descripción:
    Define los modelos SQLAlchemy de los catálogos ambientales
    de la Agroplataforma.

==================== MODELOS ====================

1. ClaseUsoSuelo
   Tabla: catalogo.clase_uso_suelo
   → Clasifica los usos del suelo.

2. VariableAmbiental
   Tabla: catalogo.variable_ambiental
   → Define variables ambientales y sus rangos de valores.

3. TipoEventoClimatico
   Tabla: catalogo.tipo_evento_climatico
   → Clasifica eventos climáticos y su severidad.

4. TipoAmenaza
   Tabla: catalogo.tipo_amenaza
   → Registra los tipos de amenazas ambientales.
"""
from sqlalchemy import Column, Integer, String, Boolean, Text, SmallInteger, DECIMAL, TIMESTAMP, Date, Numeric, ForeignKey, CheckConstraint, Index, text
from database import Base
from sqlalchemy.dialects.postgresql import UUID
from geoalchemy2 import Geometry

from database import Base
# =================== AMBIENTAL ===================
class ClaseUsoSuelo(Base):
    __tablename__ = "clase_uso_suelo"
    __table_args__ = {"schema": "catalogo"}
    
    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(String(20), unique=True, nullable=False)
    nombre = Column(String(100), nullable=False)
    categoria_general = Column(String(100))
    descripcion = Column(Text)
    relevante_maiz = Column(Boolean, default=False)
    activo = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP)
    updated_at = Column(TIMESTAMP)

class VariableAmbiental(Base):
    __tablename__ = "variable_ambiental"
    __table_args__ = {"schema": "catalogo"}

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), unique=True, nullable=False)
    unidad = Column(String(50))
    valor_min = Column(DECIMAL)
    valor_max = Column(DECIMAL)
    created_at = Column(TIMESTAMP)
    updated_at = Column(TIMESTAMP)

class TipoEventoClimatico(Base):
    __tablename__ = "tipo_evento_climatico"
    __table_args__ = {"schema": "catalogo"}

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), unique=True, nullable=False)
    severidad_base = Column(SmallInteger)
    descripcion = Column(Text)
    created_at = Column(TIMESTAMP)
    updated_at = Column(TIMESTAMP)

class TipoAmenaza(Base):
	__tablename__ = "tipo_amenaza"
	__table_args__ = {"schema": "catalogo"}

	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(80), unique=True, nullable=False)
	descripcion = Column(Text)
	created_at = Column(TIMESTAMP)
	updated_at = Column(TIMESTAMP)
 
class EstacionMeteorologica(Base):
    __tablename__ = "estacion_meteorologica"
    __table_args__ = (
        CheckConstraint(
            "tipo IN ('fisica', 'virtual', 'satelital', 'API')",
            name="estacion_meteorologica_tipo_check"
        ),
        CheckConstraint(
            "fecha_instalacion IS NULL OR fecha_instalacion <= CURRENT_DATE",
            name="estacion_meteorologica_fecha_check"
        ),
        Index("idx_estacion_activa", "activa"),
        {"schema": "ambiental"}
    )
    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(200), nullable=False)
    tipo = Column(String(30), nullable=False)
    fuente_informacion_id = Column(Integer, ForeignKey("catalogo.fuente_informacion.id", ondelete="SET NULL", onupdate="CASCADE"))
    municipio_id = Column(Integer, ForeignKey("catalogo.municipio.id", ondelete="SET NULL", onupdate="CASCADE"))
    ubicacion_id = Column(UUID(as_uuid=True), ForeignKey("core.ubicacion.id", ondelete="SET NULL", onupdate="CASCADE"))
    activa = Column(Boolean, default=True, server_default=text("true"))
    fecha_instalacion = Column(Date)
    created_at = Column(TIMESTAMP, server_default=text("now()"))
    updated_at = Column(TIMESTAMP, server_default=text("now()"))

class MedicionAmbiental(Base):
    __tablename__ = "medicion_ambiental"
    __table_args__ = (
        CheckConstraint(
            "temperatura_c BETWEEN -80 AND 60",
            name="medicion_ambiental_temperatura_check"
        ),
        CheckConstraint(
            "humedad_pct BETWEEN 0 AND 100",
            name="medicion_ambiental_humedad_check"
        ),
        CheckConstraint(
            "precipitacion_mm >= 0",
            name="medicion_ambiental_precipitacion_check"
        ),
        CheckConstraint(
            "radiacion_solar >= 0",
            name="medicion_ambiental_radiacion_check"
        ),
        CheckConstraint(
            "velocidad_viento >= 0",
            name="medicion_ambiental_velocidad_check"
        ),
        CheckConstraint(
            "direccion_viento >= 0 AND direccion_viento < 360",
            name="medicion_ambiental_direccion_check"
        ),
        CheckConstraint(
            "presion_atm_hpa BETWEEN 800 AND 1100",
            name="medicion_ambiental_presion_check"
        ),
        CheckConstraint(
            "ubicacion_id IS NOT NULL OR estacion_id IS NOT NULL",
            name="medicion_ambiental_ubicacion_estacion_check"
        ),
        {"schema": "ambiental"}
    )
    id = Column(Integer, primary_key=True, index=True)
    ubicacion_id = Column(UUID(as_uuid=True), ForeignKey("core.ubicacion.id", ondelete="SET NULL", onupdate="CASCADE"))
    estacion_id = Column(Integer, ForeignKey("ambiental.estacion_meteorologica.id", ondelete="SET NULL", onupdate="CASCADE"))
    temperatura_c = Column(Numeric(5, 2))
    humedad_pct = Column(Numeric(5, 2))
    precipitacion_mm = Column(Numeric(7, 2))
    radiacion_solar = Column(Numeric(8, 2))
    velocidad_viento = Column(Numeric(6, 2))
    direccion_viento = Column(Numeric(5, 2))
    presion_atm_hpa = Column(Numeric(7, 2))
    fecha_medicion = Column(TIMESTAMP, nullable=False)
    fuente_informacion_id = Column(Integer, ForeignKey("catalogo.fuente_informacion.id", ondelete="SET NULL", onupdate="CASCADE"))
    created_at = Column(TIMESTAMP, server_default=text("now()"))
    updated_at = Column(TIMESTAMP, server_default=text("now()"))

class IndiceVegetacion(Base):
    __tablename__ = "indice_vegetacion"
    __table_args__ = (
        CheckConstraint("ndvi BETWEEN -1 AND 1"),
        CheckConstraint("ndwi BETWEEN -1 AND 1"),
        CheckConstraint("gndvi BETWEEN -1 AND 1"),
        CheckConstraint("ndmi BETWEEN -1 AND 1"),
        CheckConstraint("evi BETWEEN -1 AND 1"),
        CheckConstraint("lai >= 0"),
        CheckConstraint(
            "estado_vegetacion IN "
            "('muy_bajo', 'bajo', 'moderado', 'alto', 'muy_alto')"
        ),
        {"schema": "ambiental"}
    )
    id = Column(Integer, primary_key=True, index=True)
    imagen_id = Column(Integer, ForeignKey("geo.imagen_satelital.id", ondelete="CASCADE", onupdate="CASCADE"))
    ubicacion_id = Column(UUID(as_uuid=True), ForeignKey("core.ubicacion.id", ondelete="SET NULL", onupdate="CASCADE"))
    parcela_id = Column(UUID(as_uuid=True), ForeignKey("core.parcela.id", ondelete="SET NULL", onupdate="CASCADE"))
    fecha_calculo = Column(Date, nullable=False)
    ndvi = Column(Numeric(6, 4))
    ndwi = Column(Numeric(6, 4))
    gndvi = Column(Numeric(6, 4))
    ndmi = Column(Numeric(6, 4))
    evi = Column(Numeric(6, 4))
    lai = Column(Numeric(6, 4))
    estado_vegetacion = Column(String(30))
    estres_hidrico = Column(Boolean, default=False, server_default=text("false"))
    estres_termico = Column(Boolean, default=False, server_default=text("false"))
    plataforma = Column(String(100))
    script_version = Column(String(20))
    notas = Column(Text)
    created_at = Column(TIMESTAMP, server_default=text("now()"))
    updated_at = Column(TIMESTAMP, server_default=text("now()"))

class SerieNDVI(Base):
    __tablename__ = "serie_ndvi"
    __table_args__ = (
        CheckConstraint("ndvi_promedio BETWEEN -1 AND 1"),
        CheckConstraint("ndvi_max BETWEEN -1 AND 1"),
        CheckConstraint("ndvi_min BETWEEN -1 AND 1"),
        CheckConstraint("ndvi_std >= 0"),
        CheckConstraint("nubosidad_pct BETWEEN 0 AND 100"),
        {"schema": "ambiental"}
    )
    id = Column(Integer, primary_key=True, index=True)
    parcela_id = Column(UUID(as_uuid=True), ForeignKey("core.parcela.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False)
    fecha = Column(Date, nullable=False)
    ndvi_promedio = Column(Numeric(6, 4))
    ndvi_max = Column(Numeric(6, 4))
    ndvi_min = Column(Numeric(6, 4))
    ndvi_std = Column(Numeric(6, 4))
    nubosidad_pct = Column(Numeric(5, 2))
    fuente = Column(String(50))
    created_at = Column(TIMESTAMP, server_default=text("now()"))
    updated_at = Column(TIMESTAMP, server_default=text("now()"))
    

class CondicionEdafica(Base):
    __tablename__ = "condicion_edafica"
    __table_args__ = (
        CheckConstraint(
            "textura IN ('arcilloso', 'limoso', 'arenoso', 'franco', 'otro')"
        ),
        CheckConstraint("ph BETWEEN 0 AND 14"),
        CheckConstraint("materia_organica_pct >= 0"),
        CheckConstraint(
            "disponibilidad_agua IN "
            "('temporal', 'riego', 'mixto', 'escasa', 'no_disponible')"
        ),
        CheckConstraint("distancia_fuente_agua_m >= 0"),
        CheckConstraint(
            "cobertura_vegetal IN "
            "('menor_25', '25_50', '50_75', 'mayor_75')"
        ),
        CheckConstraint(
            "condicion_humedad_suelo IN "
            "('seco', 'moderadamente', 'humedo', 'saturado')"
        ),
        CheckConstraint(
            "presencia_erosion IN "
            "('ninguna', 'leve', 'moderada', 'severa')"
        ),
        CheckConstraint("pendiente_estimada_pct BETWEEN 0 AND 100"),
        {"schema": "ambiental"}
    )
    id = Column(Integer, primary_key=True, index=True)
    parcela_id = Column(UUID(as_uuid=True), ForeignKey("core.parcela.id", ondelete="CASCADE", onupdate="CASCADE"))
    tipo_suelo = Column(String(100))
    textura = Column(String(50))
    ph = Column(Numeric(4, 2))
    materia_organica_pct = Column(Numeric(5, 2))
    nitrogeno_ppm = Column(Numeric(8, 2))
    fosforo_ppm = Column(Numeric(8, 2))
    potasio_ppm = Column(Numeric(8, 2))
    capacidad_campo_pct = Column(Numeric(5, 2))
    disponibilidad_agua = Column(String(30))
    hay_fuente_agua_cercana = Column(Boolean, default=False, server_default=text("false"))
    distancia_fuente_agua_m = Column(Numeric(8, 2))
    cobertura_vegetal = Column(String(20))
    cobertura_arborea = Column(Text)
    condicion_humedad_suelo = Column(String(20))
    presencia_erosion = Column(String(20))
    pendiente_estimada_pct = Column(Numeric(5, 2))
    fuente_informacion_id = Column(Integer, ForeignKey("catalogo.fuente_informacion.id", ondelete="SET NULL", onupdate="CASCADE"))
    fecha_muestreo = Column(Date)
    created_at = Column(TIMESTAMP, server_default=text("now()"))
    updated_at = Column(TIMESTAMP, server_default=text("now()"))

class Amenaza(Base):
    __tablename__ = "amenaza"
    __table_args__ = (
        CheckConstraint(
            "nivel_riesgo IN ('bajo', 'medio', 'alto', 'critico')"
        ),
        CheckConstraint(
            "distancia_transgenicos_m >= 0"
        ),
        CheckConstraint(
            "fuente_deteccion IN "
            "('imagen_satelital', 'vuelo_dron', "
            "'entrevista_campo', 'reporte_institucional', "
            "'modelo_ML', 'otro')"
        ),
        CheckConstraint("area_afectada_ha >= 0"),
        {"schema": "ambiental"}
    )
    id = Column(Integer, primary_key=True, index=True)
    tipo_amenaza_id = Column(Integer, ForeignKey("catalogo.tipo_amenaza.id", ondelete="SET NULL", onupdate="CASCADE"))
    descripcion = Column(Text)
    nivel_riesgo = Column(String(20), nullable=False)
    presencia_transgenicos = Column(Boolean, default=False, server_default=text("false"))
    distancia_transgenicos_m = Column(Numeric(8, 2))
    riesgo_deforestacion = Column(Boolean, default=False, server_default=text("false"))
    obs_amenazas_campo = Column(Text)
    colindancias = Column(Text)
    fuente_deteccion = Column(String(50))
    fecha_deteccion = Column(Date, nullable=False)
    municipio_id = Column(Integer, ForeignKey("catalogo.municipio.id", ondelete="SET NULL", onupdate="CASCADE"))
    ubicacion_id = Column(UUID(as_uuid=True), ForeignKey("core.ubicacion.id", ondelete="SET NULL", onupdate="CASCADE"))
    area_afectada_ha = Column(Numeric(12, 4))
    poligono = Column(Geometry("MULTIPOLYGON", srid=4326))
    esta_activa = Column(Boolean, default=True, server_default=text("true"))
    acciones_propuestas = Column(Text)
    created_at = Column(TIMESTAMP, server_default=text("now()"))
    updated_at = Column(TIMESTAMP, server_default=text("now()"))