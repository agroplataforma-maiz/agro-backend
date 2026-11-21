"""
Esquemas Pydantic: Eje Agronómico

Descripción:
Define los esquemas de validación, creación y respuesta para los catálogos
de prácticas agrícolas y sistemas de manejo, cultivo y almacenamiento.
Incluye esquemas para respuestas anidadas de prácticas agrícolas con su
tipo de práctica relacionado.

==================== MODELOS ====================

1. TIPO DE PRÁCTICA
   - TipoPracticaBase
   - TipoPracticaCreate
   - TipoPractica

2. PRÁCTICA AGRÍCOLA
   - PracticaAgricolaBase
   - PracticaAgricolaCreate
   - PracticaAgricola

3. SISTEMA DE MANEJO
   - SistemaManejoBase
   - SistemaManejoCreate
   - SistemaManejo

4. SISTEMA DE CULTIVO
   - SistemaCultivoBase
   - SistemaCultivoCreate
   - SistemaCultivo

5. MÉTODO DE ALMACENAMIENTO
   - MetodoAlmacenamientoBase
   - MetodoAlmacenamientoCreate
   - MetodoAlmacenamiento

6. RESPUESTAS ANIDADAS
   - TipoPracticaNested
   - PracticaAgricolaConTipo

==================== FUNCIONALIDAD ====================

- Esquemas Base: definen los campos y tipos de datos de cada modelo.
- Esquemas Create: permiten validar los datos para la creación de registros.
- Esquemas de respuesta: incorporan identificadores y fechas de registro
  cuando corresponde.
- Respuestas anidadas: permiten incluir la información del tipo de práctica
  dentro de la respuesta de una práctica agrícola.
- Compatibilidad ORM: utiliza from_attributes = True para permitir la
  conversión de objetos ORM de SQLAlchemy a esquemas Pydantic.
"""
from typing import Dict
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# =================== AGRONÓMICO ===================
class TipoPracticaBase(BaseModel):
	nombre: str
class TipoPracticaCreate(TipoPracticaBase):
	pass
class TipoPractica(TipoPracticaBase):
	id: int
	class Config:
		from_attributes = True

class PracticaAgricolaBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
	tipo_id: Optional[int] = None
class PracticaAgricolaCreate(PracticaAgricolaBase):
	pass
class PracticaAgricola(PracticaAgricolaBase):
	id: int
	class Config:
		from_attributes = True

class SistemaManejoBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
	es_tradicional: Optional[bool] = None
class SistemaManejoCreate(SistemaManejoBase):
	pass
class SistemaManejo(SistemaManejoBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class SistemaCultivoBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class SistemaCultivoCreate(SistemaCultivoBase):
	pass
class SistemaCultivo(SistemaCultivoBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class MetodoAlmacenamientoBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class MetodoAlmacenamientoCreate(MetodoAlmacenamientoBase):
	pass
class MetodoAlmacenamiento(MetodoAlmacenamientoBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

# Esquema para respuesta anidada de tipo_practica en PracticaAgricola
class TipoPracticaNested(BaseModel):
	nombre: str | None = None
	descripcion: str | None = None

class PracticaAgricolaConTipo(BaseModel):
	id: int
	nombre: str
	descripcion: str | None = None
	tipo_practica: TipoPracticaNested

	class Config:
		from_attributes = True