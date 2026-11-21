"""
Esquemas Pydantic: Eje Geográfico

Descripción:
Define los esquemas de validación, creación y respuesta para el registro
del historial de parcelas y las actividades realizadas durante las visitas
de campo. Permite documentar antecedentes agrícolas, prácticas utilizadas
y observaciones relacionadas con el manejo de las parcelas.

==================== MÓDULO HISTORIAL DE PARCELA ====================

1. HISTORIAL DE PARCELA
   - HistorialParcelaBase
   - HistorialParcelaCreate
   - HistorialParcelaRespuesta

==================== MÓDULO ACTIVIDAD DE CAMPO ====================

2. ACTIVIDAD DE CAMPO
   - ActividadCampoBase
   - ActividadCampoCreate
   - ActividadCampoRespuesta

==================== FUNCIONALIDAD ====================

- Historial agrícola: permite registrar los años de cultivo, antecedentes
  de cultivos anteriores y continuidad del cultivo de maíz nativo.
- Uso de fertilizantes: contempla si se han utilizado fertilizantes y
  permite registrar detalles sobre su aplicación histórica.
- Trazabilidad: permite identificar al usuario que registra la información
  y asociar una fuente de información.
- Actividades de campo: permite registrar prácticas agrícolas realizadas
  durante una visita de campo.
- Registro de actividades: contempla fecha, descripción, observaciones
  y responsable del registro.
- Identificadores: utiliza UUID para relacionar parcelas y usuarios,
  e identificadores enteros para visitas, prácticas y registros.
- Compatibilidad ORM: utiliza from_attributes = True en los esquemas de
  respuesta para permitir la conversión de objetos ORM a modelos Pydantic.
"""
from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime
from uuid import UUID


# =================== HISTORIAL DE PARCELA ===================

class HistorialParcelaBase(BaseModel):
    parcela_id: UUID
    anios_cultivando: Optional[int] = None
    siempre_maiz_nativo: Optional[bool] = False
    cultivos_anteriores: Optional[str] = None
    uso_fertilizantes_hist: Optional[bool] = False
    detalle_fertilizantes: Optional[str] = None
    registrado_por: Optional[UUID] = None
    fuente_id: Optional[int] = None
    fecha_registro: Optional[date] = None


class HistorialParcelaCreate(HistorialParcelaBase):
    pass


class HistorialParcelaRespuesta(HistorialParcelaBase):
    id: int
    creado_en: Optional[datetime] = None
    actualizado_en: Optional[datetime] = None

    class Config:
        from_attributes = True

# =================== ACTIVIDAD DE CAMPO ===================

class ActividadCampoBase(BaseModel):
    visita_id: int
    practica_id: int
    fecha_actividad: Optional[date] = None
    descripcion: Optional[str] = None
    observaciones: Optional[str] = None
    registrado_por: Optional[UUID] = None


class ActividadCampoCreate(ActividadCampoBase):
    pass


class ActividadCampoRespuesta(ActividadCampoBase):
    id: int
    creado_en: Optional[datetime] = None
    actualizado_en: Optional[datetime] = None

    class Config:
        from_attributes = True        