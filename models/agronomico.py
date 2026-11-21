"""
Módulo: Modelos agronómicos
Descripción:
    Define los modelos SQLAlchemy de los catálogos agronómicos
    de la Agroplataforma.

==================== MODELOS ====================

1. TipoPractica
   Tabla: catalogo.tipo_practica
   → Clasifica las prácticas agrícolas.

2. PracticaAgricola
   Tabla: catalogo.practica_agricola
   → Registra prácticas agrícolas y su tipo asociado.

3. SistemaManejo
   Tabla: catalogo.sistema_manejo
   → Define sistemas de manejo agrícola.

4. SistemaCultivo
   Tabla: catalogo.sistema_cultivo
   → Define sistemas de cultivo.

5. MetodoAlmacenamiento
   Tabla: catalogo.metodo_almacenamiento
   → Registra métodos de almacenamiento.
"""
from database import Base
from sqlalchemy import Column, Integer, String, Text, Boolean, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship


# ==========================================================
# AGRONOMICO
# ==========================================================

class TipoPractica(Base):
	__tablename__ = "tipo_practica"
	__table_args__ = {"schema": "catalogo"}

	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(50), unique=True, nullable=False)
	descripcion = Column(Text)
	practicas = relationship("PracticaAgricola", back_populates="tipo")

class PracticaAgricola(Base):
	__tablename__ = "practica_agricola"
	__table_args__ = {"schema": "catalogo"}

	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(150), nullable=False)
	descripcion = Column(Text)
	tipo_id = Column(Integer, ForeignKey("catalogo.tipo_practica.id"))
	tipo = relationship("TipoPractica", back_populates="practicas")

class SistemaManejo(Base):
	__tablename__ = "sistema_manejo"
	__table_args__ = {"schema": "catalogo"}

	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(100), unique=True, nullable=False)
	descripcion = Column(Text)
	es_tradicional = Column(Boolean)
	created_at = Column(TIMESTAMP)
	updated_at = Column(TIMESTAMP)

class SistemaCultivo(Base):
	__tablename__ = "sistema_cultivo"
	__table_args__ = {"schema": "catalogo"}

	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(50), unique=True, nullable=False)
	descripcion = Column(Text)
	created_at = Column(TIMESTAMP)
	updated_at = Column(TIMESTAMP)

class MetodoAlmacenamiento(Base):
	__tablename__ = "metodo_almacenamiento"
	__table_args__ = {"schema": "catalogo"}
	
	id = Column(Integer, primary_key=True, index=True)
	nombre = Column(String(50), unique=True, nullable=False)
	descripcion = Column(Text)
	created_at = Column(TIMESTAMP)
	updated_at = Column(TIMESTAMP)

