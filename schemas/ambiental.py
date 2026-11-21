"""
Esquemas Pydantic: Eje Ambiental

Descripción:
Define los esquemas de validación, creación y respuesta para los catálogos
ambientales relacionados con el uso del suelo, eventos climáticos,
variables ambientales y tipos de amenazas.

==================== MODELOS ====================

1. CLASE DE USO DE SUELO
   - ClaseUsoSueloBase
   - ClaseUsoSueloCreate
   - ClaseUsoSuelo

2. TIPO DE EVENTO CLIMÁTICO
   - TipoEventoClimaticoBase
   - TipoEventoClimaticoCreate
   - TipoEventoClimatico

3. VARIABLE AMBIENTAL
   - VariableAmbientalBase
   - VariableAmbientalCreate
   - VariableAmbiental

4. TIPO DE AMENAZA
   - TipoAmenazaBase
   - TipoAmenazaCreate
   - TipoAmenaza

==================== FUNCIONALIDAD ====================

- Esquemas Base: definen los campos y tipos de datos de cada catálogo.
- Esquemas Create: permiten validar los datos para la creación de registros.
- Esquemas de respuesta: incorporan identificadores y fechas de registro.
- Campos opcionales: permiten registrar información ambiental sin obligar
  a proporcionar todos los atributos.
- Compatibilidad ORM: utiliza from_attributes = True para permitir la
  conversión de objetos ORM de SQLAlchemy a esquemas Pydantic.
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# =================== AMBIENTAL ===================
class ClaseUsoSueloBase(BaseModel):
	codigo: str
	nombre: str
	categoria_general: Optional[str] = None
	descripcion: Optional[str] = None
	relevante_maiz: Optional[bool] = None
	activo: Optional[bool] = None
class ClaseUsoSueloCreate(ClaseUsoSueloBase):
	pass
class ClaseUsoSuelo(ClaseUsoSueloBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class TipoEventoClimaticoBase(BaseModel):
	nombre: str
	severidad_base: Optional[int] = None
	descripcion: Optional[str] = None
class TipoEventoClimaticoCreate(TipoEventoClimaticoBase):
	pass
class TipoEventoClimatico(TipoEventoClimaticoBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class VariableAmbientalBase(BaseModel):
	nombre: str
	unidad: Optional[str] = None
	valor_min: Optional[float] = None
	valor_max: Optional[float] = None
class VariableAmbientalCreate(VariableAmbientalBase):
	pass
class VariableAmbiental(VariableAmbientalBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class TipoAmenazaBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class TipoAmenazaCreate(TipoAmenazaBase):
	pass
class TipoAmenaza(TipoAmenazaBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True