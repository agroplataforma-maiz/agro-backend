"""
Esquemas Pydantic: Catálogos Geoespaciales y Fuentes de Información

Descripción:
Define los esquemas Pydantic para administrar catálogos relacionados
con productos obtenidos mediante drones, formatos de archivos,
capas de sistemas de información geográfica (SIG), fuentes de captura,
fuentes de información y procedencia de semillas y muestras.

Cada catálogo incluye esquemas base, creación y respuesta, permitiendo
registrar nombres, descripciones y fechas de creación y actualización.

==================== ENUMERACIONES ====================

No se definen enumeraciones en este archivo.

==================== MODELOS ====================

1. TIPO DE PRODUCTO DE DRON
   - TipoProductoDronBase
   - TipoProductoDronCreate
   - TipoProductoDron

2. FORMATO DE ARCHIVO
   - FormatoArchivoBase
   - FormatoArchivoCreate
   - FormatoArchivo

3. TIPO DE CAPA SIG
   - TipoCapaSIGBase
   - TipoCapaSIGCreate
   - TipoCapaSIG

4. FUENTE DE CAPTURA
   - FuenteCapturaBase
   - FuenteCapturaCreate
   - FuenteCaptura

5. FUENTE DE INFORMACIÓN
   - FuenteInformacionBase
   - FuenteInformacionCreate
   - FuenteInformacion

6. ORIGEN DE SEMILLA
   - OrigenSemillaBase
   - OrigenSemillaCreate
   - OrigenSemilla

7. ORIGEN DE MUESTRA
   - OrigenMuestraBase
   - OrigenMuestraCreate
   - OrigenMuestra

==================== FUNCIONALIDAD ====================

- Tipo de producto de dron:
  Permite registrar los tipos de productos generados mediante
  levantamientos con drones, incluyendo nombre y descripción.

- Formato de archivo:
  Administra los formatos de archivos utilizados para almacenar
  información y productos digitales.

- Tipo de capa SIG:
  Permite clasificar las capas utilizadas en sistemas de información
  geográfica mediante un nombre y una descripción.

- Fuente de captura:
  Registra los medios o procedimientos mediante los cuales se obtiene
  información durante las actividades de captura de datos.

- Fuente de información:
  Permite identificar la procedencia de la información mediante
  nombre, descripción y tipo de fuente.

- Origen de semilla:
  Administra las categorías relacionadas con la procedencia
  de las semillas registradas en la plataforma.

- Origen de muestra:
  Permite clasificar la procedencia de las muestras utilizadas
  en los procesos de registro y análisis.

==================== VALIDACIONES Y CONFIGURACIÓN ====================

- Campos obligatorios:
  Los siete catálogos requieren el campo nombre de tipo str.

- Campos opcionales:
  La descripción es opcional en todos los catálogos.
  El campo tipo también es opcional en FuenteInformacion.

- Identificadores:
  Los esquemas de respuesta utilizan identificadores de tipo int.

- Fechas:
  Los esquemas de respuesta incluyen created_at y updated_at,
  ambos de tipo datetime | None.

- Compatibilidad ORM:
  Los siete esquemas de respuesta utilizan from_attributes = True
  para permitir la lectura de atributos de objetos.

- Herencia:
  Los esquemas Create heredan de sus respectivos esquemas Base,
  mientras que los esquemas de respuesta incorporan identificadores
  y fechas de registro.
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class TipoProductoDronBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class TipoProductoDronCreate(TipoProductoDronBase):
	pass
class TipoProductoDron(TipoProductoDronBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class FormatoArchivoBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class FormatoArchivoCreate(FormatoArchivoBase):
	pass
class FormatoArchivo(FormatoArchivoBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class TipoCapaSIGBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class TipoCapaSIGCreate(TipoCapaSIGBase):
	pass
class TipoCapaSIG(TipoCapaSIGBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class FuenteCapturaBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class FuenteCapturaCreate(FuenteCapturaBase):
	pass
class FuenteCaptura(FuenteCapturaBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class FuenteInformacionBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
	tipo: Optional[str] = None
class FuenteInformacionCreate(FuenteInformacionBase):
	pass
class FuenteInformacion(FuenteInformacionBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class OrigenSemillaBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class OrigenSemillaCreate(OrigenSemillaBase):
	pass
class OrigenSemilla(OrigenSemillaBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True

class OrigenMuestraBase(BaseModel):
	nombre: str
	descripcion: Optional[str] = None
class OrigenMuestraCreate(OrigenMuestraBase):
	pass
class OrigenMuestra(OrigenMuestraBase):
	id: int
	created_at: datetime | None
	updated_at: datetime | None
	class Config:
		from_attributes = True