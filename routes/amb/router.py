"""
Router: Eje Ambiental
Descripción: Gestión de catálogos ambientales de Agroplataforma.

==================== CATÁLOGOS AMBIENTALES ====================

1. TIPO DE EVENTO CLIMÁTICO
   GET     /tipo_evento_climatico                  → Listar tipos de eventos climáticos.
   GET     /tipo_evento_climatico/{tipo_id}        → Consultar un tipo de evento climático.
   POST    /tipo_evento_climatico                  → Registrar un tipo de evento climático.
   PUT     /tipo_evento_climatico/{tipo_id}        → Actualizar un tipo de evento climático.
   DELETE  /tipo_evento_climatico/{tipo_id}        → Eliminar un tipo de evento climático.

2. VARIABLE AMBIENTAL
   GET     /variable_ambiental                     → Listar variables ambientales.
   GET     /variable_ambiental/{variable_id}       → Consultar una variable ambiental.
   POST    /variable_ambiental                     → Registrar una variable ambiental.
   PUT     /variable_ambiental/{variable_id}       → Actualizar una variable ambiental.
   DELETE  /variable_ambiental/{variable_id}       → Eliminar una variable ambiental.

3. TIPO DE AMENAZA
   GET     /tipo_amenaza                           → Listar tipos de amenazas.
   GET     /tipo_amenaza/{amenaza_id}              → Consultar un tipo de amenaza.
   POST    /tipo_amenaza                           → Registrar un tipo de amenaza.
   PUT     /tipo_amenaza/{amenaza_id}              → Actualizar un tipo de amenaza.
   DELETE  /tipo_amenaza/{amenaza_id}              → Eliminar un tipo de amenaza.

4. CLASE DE USO DE SUELO
   GET     /clase_uso_suelo                        → Listar clases de uso de suelo.
   GET     /clase_uso_suelo/{clase_id}             → Consultar una clase de uso de suelo.
   POST    /clase_uso_suelo                        → Registrar una clase de uso de suelo.
   PUT     /clase_uso_suelo/{clase_id}             → Actualizar una clase de uso de suelo.
   DELETE  /clase_uso_suelo/{clase_id}             → Eliminar una clase de uso de suelo.

==================== RESUMEN ====================

Total de catálogos: 4
Total de endpoints: 20
"""
from fastapi import APIRouter, Depends, HTTPException, Query

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func
from sqlalchemy import text

from datetime import datetime

from database import get_db
from geoalchemy2.shape import from_shape, to_shape
from shapely.geometry import shape, mapping

from models.ambiental import ClaseUsoSuelo, TipoAmenaza, TipoEventoClimatico, VariableAmbiental 
from models.ambiental import EstacionMeteorologica, MedicionAmbiental, IndiceVegetacion, SerieNDVI, CondicionEdafica, Amenaza
from schemas.ambiental import EstacionMeteorologicaCreate, EstacionMeteorologicaUpdate, EstacionMeteorologicaOut, MedicionAmbientalCreate, MedicionAmbientalUpdate, MedicionAmbientalOut, IndiceVegetacionCreate, IndiceVegetacionUpdate, IndiceVegetacionOut, SerieNDVICreate, SerieNDVIUpdate, SerieNDVIOut, CondicionEdaficaCreate, CondicionEdaficaUpdate, CondicionEdaficaOut, AmenazaCreate, AmenazaUpdate, AmenazaOut

import json
import schemas.ambiental as schemas

router = APIRouter()

@router.get("/fuentes-informacion", tags=["Estacion Meteorologica"])
def listar_fuentes_informacion(db: Session = Depends(get_db)):
    resultado = db.execute(text("""
        SELECT *
        FROM catalogo.fuente_informacion
        ORDER BY id
    """))

    return [dict(fila) for fila in resultado.mappings().all()]

@router.post("/estaciones-meteorologicas", response_model=EstacionMeteorologicaOut, tags=["Estacion Meteorologica"], status_code=201)
def crear_estacion(datos: EstacionMeteorologicaCreate, db: Session = Depends(get_db)
):
    nueva_estacion = EstacionMeteorologica(
        **datos.model_dump()
    )

    try:
        db.add(nueva_estacion)
        db.commit()
        db.refresh(nueva_estacion)

        return nueva_estacion

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se pudo crear la estación meteorológica. Verifica las referencias relacionadas.")

@router.get("/estaciones-meteorologicas", tags=["Estacion Meteorologica"], response_model=list[EstacionMeteorologicaOut])
def listar_estaciones(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    if skip < 0 or limit < 1 or limit > 500:
        raise HTTPException(status_code=400, detail="Los parámetros de paginación no son válidos.")

    estaciones = (
        db.query(EstacionMeteorologica)
        .order_by(EstacionMeteorologica.id)
        .offset(skip)
        .limit(limit)
        .all()
    )

    return estaciones

@router.get("/estaciones-meteorologicas/{estacion_id}", tags=["Estacion Meteorologica"], response_model=EstacionMeteorologicaOut)
def obtener_estacion(estacion_id: int, db: Session = Depends(get_db)
):
    estacion = db.query(EstacionMeteorologica).filter(
        EstacionMeteorologica.id == estacion_id
    ).first()

    if not estacion:
        raise HTTPException(status_code=404, detail="Estación meteorológica no encontrada.")
    return estacion

@router.put("/estaciones-meteorologicas/{estacion_id}", tags=["Estacion Meteorologica"], response_model=EstacionMeteorologicaOut)
def actualizar_estacion(estacion_id: int, datos: EstacionMeteorologicaCreate, db: Session = Depends(get_db)
):
    estacion = db.query(EstacionMeteorologica).filter(
        EstacionMeteorologica.id == estacion_id
    ).first()

    if not estacion:
        raise HTTPException(status_code=404, detail="Estación meteorológica no encontrada.")
    try:
        datos_actualizados = datos.model_dump()

        for campo, valor in datos_actualizados.items():
            setattr(estacion, campo, valor)

        estacion.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(estacion)

        return estacion

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se pudo actualizar la estación meteorológica. Verifica los datos relacionados.")

@router.patch("/estaciones-meteorologicas/{estacion_id}", tags=["Estacion Meteorologica"], response_model=EstacionMeteorologicaOut)
def actualizar_estacion_parcial(estacion_id: int, datos: EstacionMeteorologicaUpdate, db: Session = Depends(get_db)
):
    estacion = db.query(EstacionMeteorologica).filter(
        EstacionMeteorologica.id == estacion_id
    ).first()

    if not estacion:
        raise HTTPException(status_code=404, detail="Estación meteorológica no encontrada.")

    try:
        datos_actualizados = datos.model_dump(exclude_unset=True)

        for campo, valor in datos_actualizados.items():
            setattr(estacion, campo, valor)

        estacion.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(estacion)

        return estacion

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se pudo actualizar la estación meteorológica. Verifica los datos relacionados.")

@router.delete("/estaciones-meteorologicas/{estacion_id}", tags=["Estacion Meteorologica"],)
def eliminar_estacion( estacion_id: int, db: Session = Depends(get_db)
):
    estacion = db.query(EstacionMeteorologica).filter(
        EstacionMeteorologica.id == estacion_id
    ).first()

    if not estacion:
        raise HTTPException(status_code=404, detail="Estación meteorológica no encontrada.")

    try:
        db.delete(estacion)
        db.commit()

        return {
            "mensaje": "Estación meteorológica eliminada correctamente.",
            "id": estacion_id
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se puede eliminar la estación porque tiene registros relacionados.")

@router.get("/fuentes-informacion", tags=["Medicion Ambiental"])
def listar_fuentes_informacion(db: Session = Depends(get_db)):
    resultado = db.execute(text("""
        SELECT *
        FROM catalogo.fuente_informacion
        ORDER BY id
    """))

    return [dict(fila) for fila in resultado.mappings().all()]

@router.post("/mediciones-ambientales", response_model=MedicionAmbientalOut, tags=["Medicion Ambiental"], status_code=201)
def crear_medicion(datos: MedicionAmbientalCreate, db: Session = Depends(get_db)
):
    nueva_medicion = MedicionAmbiental(
        **datos.model_dump()
    )

    try:
        db.add(nueva_medicion)
        db.commit()
        db.refresh(nueva_medicion)

        return nueva_medicion

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se pudo registrar la medición ambiental. Verifica las referencias relacionadas.")

@router.get("/mediciones-ambientales", tags=["Medicion Ambiental"], response_model=list[MedicionAmbientalOut])
def listar_mediciones(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    if skip < 0 or limit < 1 or limit > 500:
        raise HTTPException(status_code=400, detail="Los parámetros de paginación no son válidos.")

    mediciones = (
        db.query(MedicionAmbiental)
        .order_by(MedicionAmbiental.fecha_medicion.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return mediciones

@router.get("/mediciones-ambientales/{medicion_id}", tags=["Medicion Ambiental"], response_model=MedicionAmbientalOut)
def obtener_medicion(medicion_id: int, db: Session = Depends(get_db)
):
    medicion = db.query(MedicionAmbiental).filter(
        MedicionAmbiental.id == medicion_id
    ).first()

    if not medicion:
        raise HTTPException(status_code=404, detail="Medición ambiental no encontrada.")

    return medicion

@router.put("/mediciones-ambientales/{medicion_id}", tags=["Medicion Ambiental"], response_model=MedicionAmbientalOut)
def actualizar_medicion(medicion_id: int, datos: MedicionAmbientalCreate, db: Session = Depends(get_db)
):
    medicion = db.query(MedicionAmbiental).filter(
        MedicionAmbiental.id == medicion_id
    ).first()

    if not medicion:
        raise HTTPException(status_code=404, detail="Medición ambiental no encontrada.")

    try:
        datos_actualizados = datos.model_dump()

        for campo, valor in datos_actualizados.items():
            setattr(medicion, campo, valor)

        medicion.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(medicion)

        return medicion

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se pudo actualizar la medición ambiental. Verifica los datos relacionados.")

@router.patch("/mediciones-ambientales/{medicion_id}", tags=["Medicion Ambiental"], response_model=MedicionAmbientalOut)
def actualizar_medicion_parcial(medicion_id: int, datos: MedicionAmbientalUpdate, db: Session = Depends(get_db)
):
    medicion = db.query(MedicionAmbiental).filter(
        MedicionAmbiental.id == medicion_id
    ).first()

    if not medicion:
        raise HTTPException(
            status_code=404,
            detail="Medición ambiental no encontrada."
        )

    datos_actualizados = datos.model_dump(exclude_unset=True)

    ubicacion_final = datos_actualizados.get(
        "ubicacion_id",
        medicion.ubicacion_id
    )

    estacion_final = datos_actualizados.get(
        "estacion_id",
        medicion.estacion_id
    )

    if ubicacion_final is None and estacion_final is None:
        raise HTTPException(status_code=422, detail="Debe existir una ubicación o una estación meteorológica asociada a la medición.")

    try:
        for campo, valor in datos_actualizados.items():
            setattr(medicion, campo, valor)

        medicion.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(medicion)

        return medicion

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se pudo actualizar la medición ambiental. Verifica los datos relacionados.")

@router.delete("/mediciones-ambientales/{medicion_id}", tags=["Medicion Ambiental"])
def eliminar_medicion(medicion_id: int, db: Session = Depends(get_db)
):
    medicion = db.query(MedicionAmbiental).filter(
        MedicionAmbiental.id == medicion_id
    ).first()

    if not medicion:
        raise HTTPException(status_code=404, detail="Medición ambiental no encontrada.")

    try:
        db.delete(medicion)
        db.commit()

        return {
            "mensaje": "Medición ambiental eliminada correctamente.",
            "id": medicion_id
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se puede eliminar la medición ambiental porque existen registros relacionados.")


@router.get("/estados-vegetacion", tags=["Indice De Vegetacion"])
def listar_estados_vegetacion():
    return [
        {"valor": "muy_bajo", "descripcion": "Muy bajo"},
        {"valor": "bajo", "descripcion": "Bajo"},
        {"valor": "moderado", "descripcion": "Moderado"},
        {"valor": "alto", "descripcion": "Alto"},
        {"valor": "muy_alto", "descripcion": "Muy alto"}
    ]
    
@router.post("/indices-vegetacion", tags=["Indice De Vegetacion"], response_model=IndiceVegetacionOut, status_code=201)
def crear_indice_vegetacion(datos: IndiceVegetacionCreate, db: Session = Depends(get_db)
):
    nuevo_indice = IndiceVegetacion(
        **datos.model_dump()
    )

    try:
        db.add(nuevo_indice)
        db.commit()
        db.refresh(nuevo_indice)

        return nuevo_indice

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se pudo registrar el índice de vegetación. Verifica las referencias relacionadas.")

@router.get("/indices-vegetacion", tags=["Indice De Vegetacion"], response_model=list[IndiceVegetacionOut])
def listar_indices_vegetacion(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    if skip < 0 or limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail="Los parámetros de paginación no son válidos."
        )

    indices = (
        db.query(IndiceVegetacion)
        .order_by(IndiceVegetacion.fecha_calculo.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return indices

@router.get("/indices-vegetacion/{indice_id}", tags=["Indice De Vegetacion"], response_model=IndiceVegetacionOut)
def obtener_indice_vegetacion(indice_id: int, db: Session = Depends(get_db)
):
    indice = db.query(IndiceVegetacion).filter(
        IndiceVegetacion.id == indice_id
    ).first()

    if not indice:
        raise HTTPException(
            status_code=404,
            detail="Índice de vegetación no encontrado."
        )

    return indice

@router.put("/indices-vegetacion/{indice_id}", tags=["Indice De Vegetacion"], response_model=IndiceVegetacionOut)
def actualizar_indice_vegetacion(indice_id: int, datos: IndiceVegetacionCreate, db: Session = Depends(get_db)
):
    indice = db.query(IndiceVegetacion).filter(
        IndiceVegetacion.id == indice_id
    ).first()

    if not indice:
        raise HTTPException(
            status_code=404,
            detail="Índice de vegetación no encontrado."
        )

    try:
        datos_actualizados = datos.model_dump()

        for campo, valor in datos_actualizados.items():
            setattr(indice, campo, valor)

        indice.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(indice)

        return indice

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se pudo actualizar el índice de vegetación. Verifica los datos relacionados.")

@router.patch("/indices-vegetacion/{indice_id}", tags=["Indice De Vegetacion"], response_model=IndiceVegetacionOut)
def actualizar_indice_vegetacion_parcial(indice_id: int, datos: IndiceVegetacionUpdate, db: Session = Depends(get_db)
):
    indice = db.query(IndiceVegetacion).filter(
        IndiceVegetacion.id == indice_id
    ).first()

    if not indice:
        raise HTTPException(status_code=404, detail="Índice de vegetación no encontrado.")

    try:
        datos_actualizados = datos.model_dump(
            exclude_unset=True
        )

        for campo, valor in datos_actualizados.items():
            setattr(indice, campo, valor)

        indice.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(indice)

        return indice

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se pudo actualizar el índice de vegetación. Verifica los datos relacionados.")

@router.delete("/indices-vegetacion/{indice_id}", tags=["Indice De Vegetacion"])
def eliminar_indice_vegetacion(indice_id: int, db: Session = Depends(get_db)
):
    indice = db.query(IndiceVegetacion).filter(
        IndiceVegetacion.id == indice_id
    ).first()

    if not indice:
        raise HTTPException(status_code=404, detail="Índice de vegetación no encontrado.")

    try:
        db.delete(indice)
        db.commit()

        return {
            "mensaje": "Índice de vegetación eliminado correctamente.",
            "id": indice_id
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se pudo eliminar el índice de vegetación porque existen registros relacionados.")
        
@router.post("/series-ndvi", response_model=SerieNDVIOut, tags=["Serie NDVI"], status_code=201)
def crear_serie_ndvi(datos: SerieNDVICreate, db: Session = Depends(get_db)
):
    nueva_serie = SerieNDVI(
        **datos.model_dump()
    )

    try:
        db.add(nueva_serie)
        db.commit()
        db.refresh(nueva_serie)

        return nueva_serie

    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="No se pudo registrar la serie NDVI. Verifica que la parcela exista y que los datos sean válidos.")

@router.get("/series-ndvi", tags=["Serie NDVI"], response_model=list[SerieNDVIOut])
def listar_series_ndvi(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    if skip < 0 or limit < 1 or limit > 500:
        raise HTTPException(status_code=400, detail="Los parámetros de paginación no son válidos.")

    series = (
        db.query(SerieNDVI)
        .order_by(SerieNDVI.fecha.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return series

@router.get("/series-ndvi/{serie_id}", tags=["Serie NDVI"], response_model=SerieNDVIOut)
def obtener_serie_ndvi(serie_id: int, db: Session = Depends(get_db)
):
    serie = db.query(SerieNDVI).filter(
        SerieNDVI.id == serie_id
    ).first()

    if not serie:
        raise HTTPException(status_code=404, detail="Registro de Serie NDVI no encontrado.")

    return serie

@router.put("/series-ndvi/{serie_id}", tags=["Serie NDVI"], response_model=SerieNDVIOut)
def actualizar_serie_ndvi(serie_id: int, datos: SerieNDVICreate, db: Session = Depends(get_db)
):
    serie = db.query(SerieNDVI).filter(
        SerieNDVI.id == serie_id
    ).first()

    if not serie:
        raise HTTPException(
            status_code=404,
            detail="Registro de Serie NDVI no encontrado."
        )

    try:
        datos_actualizados = datos.model_dump()

        for campo, valor in datos_actualizados.items():
            setattr(serie, campo, valor)

        serie.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(serie)

        return serie

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo actualizar la serie NDVI. Verifica la parcela y los datos proporcionados."
        )

@router.patch("/series-ndvi/{serie_id}", tags=["Serie NDVI"], response_model=SerieNDVIOut)
def actualizar_serie_ndvi_parcial(serie_id: int, datos: SerieNDVIUpdate, db: Session = Depends(get_db)
):
    serie = db.query(SerieNDVI).filter(
        SerieNDVI.id == serie_id
    ).first()

    if not serie:
        raise HTTPException(status_code=404, detail="Registro de Serie NDVI no encontrado."
        )

    datos_actualizados = datos.model_dump(
        exclude_unset=True
    )

    parcela_final = datos_actualizados.get(
        "parcela_id",
        serie.parcela_id
    )

    if parcela_final is None:
        raise HTTPException(
            status_code=422,
            detail="La parcela es obligatoria para registrar una serie NDVI."
        )

    fecha_final = datos_actualizados.get(
        "fecha",
        serie.fecha
    )

    if fecha_final is None:
        raise HTTPException(
            status_code=422,
            detail="La fecha es obligatoria para registrar una serie NDVI."
        )

    try:
        for campo, valor in datos_actualizados.items():
            setattr(serie, campo, valor)

        serie.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(serie)

        return serie

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo actualizar la serie NDVI. Verifica la parcela y los datos proporcionados."
        )

@router.delete(
    "/series-ndvi/{serie_id}",
    tags=["Serie NDVI"]
)
def eliminar_serie_ndvi(
    serie_id: int,
    db: Session = Depends(get_db)
):
    serie = db.query(SerieNDVI).filter(
        SerieNDVI.id == serie_id
    ).first()

    if not serie:
        raise HTTPException(
            status_code=404,
            detail="Registro de Serie NDVI no encontrado."
        )

    try:
        db.delete(serie)
        db.commit()

        return {
            "mensaje": "Registro de Serie NDVI eliminado correctamente.",
            "id": serie_id
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo eliminar el registro de Serie NDVI porque existen registros relacionados."
        )
        
@router.post(
    "/condiciones-edaficas",
    tags=["Condicion Edafica"],
    response_model=CondicionEdaficaOut,
    status_code=201
)
def crear_condicion_edafica(
    datos: CondicionEdaficaCreate,
    db: Session = Depends(get_db)
):
    nueva_condicion = CondicionEdafica(
        **datos.model_dump()
    )

    try:
        db.add(nueva_condicion)
        db.commit()
        db.refresh(nueva_condicion)

        return nueva_condicion

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo registrar la condición edáfica. Verifica las referencias y los datos proporcionados."
        )

@router.get(
    "/condiciones-edaficas",
    tags=["Condicion Edafica"],
    response_model=list[CondicionEdaficaOut]
)
def listar_condiciones_edaficas(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    if skip < 0 or limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail="Los parámetros de paginación no son válidos."
        )

    condiciones = (
        db.query(CondicionEdafica)
        .order_by(CondicionEdafica.id.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return condiciones

@router.get(
    "/condiciones-edaficas/{condicion_id}",
    tags=["Condicion Edafica"],
    response_model=CondicionEdaficaOut
)
def obtener_condicion_edafica(
    condicion_id: int,
    db: Session = Depends(get_db)
):
    condicion = db.query(CondicionEdafica).filter(
        CondicionEdafica.id == condicion_id
    ).first()

    if not condicion:
        raise HTTPException(
            status_code=404,
            detail="Condición edáfica no encontrada."
        )

    return condicion

@router.put(
    "/condiciones-edaficas/{condicion_id}",
    tags=["Condicion Edafica"],
    response_model=CondicionEdaficaOut
)
def actualizar_condicion_edafica(
    condicion_id: int,
    datos: CondicionEdaficaCreate,
    db: Session = Depends(get_db)
):
    condicion = db.query(CondicionEdafica).filter(
        CondicionEdafica.id == condicion_id
    ).first()

    if not condicion:
        raise HTTPException(
            status_code=404,
            detail="Condición edáfica no encontrada."
        )

    try:
        datos_actualizados = datos.model_dump()

        for campo, valor in datos_actualizados.items():
            setattr(condicion, campo, valor)

        condicion.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(condicion)

        return condicion

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo actualizar la condición edáfica. Verifica las referencias y los datos proporcionados."
        )

@router.patch(
    "/condiciones-edaficas/{condicion_id}",
    tags=["Condicion Edafica"],
    response_model=CondicionEdaficaOut
)
def actualizar_condicion_edafica_parcial(
    condicion_id: int,
    datos: CondicionEdaficaUpdate,
    db: Session = Depends(get_db)
):
    condicion = db.query(CondicionEdafica).filter(
        CondicionEdafica.id == condicion_id
    ).first()

    if not condicion:
        raise HTTPException(
            status_code=404,
            detail="Condición edáfica no encontrada."
        )

    try:
        datos_actualizados = datos.model_dump(
            exclude_unset=True
        )

        for campo, valor in datos_actualizados.items():
            setattr(condicion, campo, valor)

        condicion.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(condicion)

        return condicion

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo actualizar la condición edáfica. Verifica las referencias y los datos proporcionados."
        )

@router.delete(
    "/condiciones-edaficas/{condicion_id}",
    tags=["Condicion Edafica"]
)
def eliminar_condicion_edafica(
    condicion_id: int,
    db: Session = Depends(get_db)
):
    condicion = db.query(CondicionEdafica).filter(
        CondicionEdafica.id == condicion_id
    ).first()

    if not condicion:
        raise HTTPException(
            status_code=404,
            detail="Condición edáfica no encontrada."
        )

    try:
        db.delete(condicion)
        db.commit()

        return {
            "mensaje": "Condición edáfica eliminada correctamente.",
            "id": condicion_id
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo eliminar la condición edáfica porque existen registros relacionados."
        )

def convertir_amenaza_respuesta(amenaza):
    datos = {
        columna.name: getattr(amenaza, columna.name)
        for columna in Amenaza.__table__.columns
    }

    if amenaza.poligono is not None:
        datos["poligono"] = mapping(to_shape(amenaza.poligono))
    else:
        datos["poligono"] = None

    return datos

def convertir_poligono_postgis(poligono):
    if poligono is None:
        return None

    try:
        geometria = shape(poligono)

        if geometria.geom_type != "MultiPolygon":
            raise ValueError(
                "El polígono debe ser de tipo MultiPolygon."
            )

        return from_shape(
            geometria,
            srid=4326
        )

    except (ValueError, TypeError):
        raise HTTPException(
            status_code=422,
            detail="El polígono GeoJSON no es válido o no corresponde a un MultiPolygon."
        )

@router.post(
    "/amenazas",
    tags=["Amenazas"],
    response_model=AmenazaOut,
    status_code=201
)
def crear_amenaza(
    datos: AmenazaCreate,
    db: Session = Depends(get_db)
):
    datos_amenaza = datos.model_dump()

    poligono = datos_amenaza.pop("poligono")

    nueva_amenaza = Amenaza(
        **datos_amenaza
    )

    try:
        nueva_amenaza.poligono = convertir_poligono_postgis(
            poligono
        )

        db.add(nueva_amenaza)
        db.commit()
        db.refresh(nueva_amenaza)

        return convertir_amenaza_respuesta(nueva_amenaza)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo registrar la amenaza. Verifica las referencias y los datos proporcionados."
        )

@router.get(
    "/amenazas",
    tags=["Amenazas"],
    response_model=list[AmenazaOut]
)
def listar_amenazas(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    if skip < 0 or limit < 1 or limit > 500:
        raise HTTPException(
            status_code=400,
            detail="Los parámetros de paginación no son válidos."
        )

    amenazas = (
        db.query(Amenaza)
        .order_by(Amenaza.fecha_deteccion.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return [
        convertir_amenaza_respuesta(amenaza)
        for amenaza in amenazas
    ]

@router.get(
    "/amenazas/{amenaza_id}",
    tags=["Amenazas"],
    response_model=AmenazaOut
)
def obtener_amenaza(
    amenaza_id: int,
    db: Session = Depends(get_db)
):
    amenaza = db.query(Amenaza).filter(
        Amenaza.id == amenaza_id
    ).first()

    if not amenaza:
        raise HTTPException(
            status_code=404,
            detail="Amenaza no encontrada."
        )

    return convertir_amenaza_respuesta(amenaza)

@router.put(
    "/amenazas/{amenaza_id}",
    tags=["Amenazas"],
    response_model=AmenazaOut
)
def actualizar_amenaza(
    amenaza_id: int,
    datos: AmenazaCreate,
    db: Session = Depends(get_db)
):
    amenaza = db.query(Amenaza).filter(
        Amenaza.id == amenaza_id
    ).first()

    if not amenaza:
        raise HTTPException(
            status_code=404,
            detail="Amenaza no encontrada."
        )

    datos_actualizados = datos.model_dump()

    poligono = datos_actualizados.pop("poligono")

    try:
        for campo, valor in datos_actualizados.items():
            setattr(amenaza, campo, valor)

        amenaza.poligono = convertir_poligono_postgis(
            poligono
        )

        amenaza.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(amenaza)

        return convertir_amenaza_respuesta(amenaza)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo actualizar la amenaza. Verifica las referencias y los datos proporcionados."
        )

@router.patch(
    "/amenazas/{amenaza_id}",
    tags=["Amenazas"],
    response_model=AmenazaOut
)
def actualizar_amenaza_parcial(
    amenaza_id: int,
    datos: AmenazaUpdate,
    db: Session = Depends(get_db)
):
    amenaza = db.query(Amenaza).filter(
        Amenaza.id == amenaza_id
    ).first()

    if not amenaza:
        raise HTTPException(
            status_code=404,
            detail="Amenaza no encontrada."
        )

    datos_actualizados = datos.model_dump(
        exclude_unset=True
    )

    try:
        if "poligono" in datos_actualizados:
            poligono = datos_actualizados.pop("poligono")

            amenaza.poligono = convertir_poligono_postgis(
                poligono
            )

        for campo, valor in datos_actualizados.items():
            setattr(amenaza, campo, valor)

        amenaza.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(amenaza)

        return convertir_amenaza_respuesta(amenaza)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo actualizar la amenaza. Verifica las referencias y los datos proporcionados."
        )


@router.delete(
    "/amenazas/{amenaza_id}",
    tags=["Amenazas"]
)
def eliminar_amenaza(
    amenaza_id: int,
    db: Session = Depends(get_db)
):
    amenaza = db.query(Amenaza).filter(
        Amenaza.id == amenaza_id
    ).first()

    if not amenaza:
        raise HTTPException(
            status_code=404,
            detail="Amenaza no encontrada."
        )

    try:
        db.delete(amenaza)
        db.commit()

        return {
            "mensaje": "Amenaza eliminada correctamente.",
            "id": amenaza_id
        }

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="No se pudo eliminar la amenaza porque existen registros relacionados."
        )                                
# -- EJE AMBIENTAL --

# # =================== CATALOGO: TIPO EVENTO CLIMATICO ===================
# @router.get("/tipo_evento_climatico")
# def listar_tipo_evento_climatico(
#     limit: int = Query(100, ge=1, le=1000),
#     offset: int = Query(0, ge=0),
#     db: Session = Depends(get_db)
# ):
#     query = db.query(TipoEventoClimatico)
#     total = query.count()
#     tipos = query.offset(offset).limit(limit).all()
#     return {"count": total, "results": tipos}

# @router.get("/tipo_evento_climatico/{tipo_id}", response_model=schemas.TipoEventoClimatico)
# def obtener_tipo_evento_climatico(tipo_id: int, db: Session = Depends(get_db)):
#     tipo = db.query(TipoEventoClimatico).filter(TipoEventoClimatico.id == tipo_id).first()
#     if not tipo:
#         raise HTTPException(status_code=404, detail="Tipo de evento climático no encontrado")
#     return tipo

# @router.post("/tipo_evento_climatico", response_model=schemas.TipoEventoClimatico)
# def crear_tipo_evento_climatico(tipo: schemas.TipoEventoClimaticoCreate, db: Session = Depends(get_db)):
#     db_tipo = TipoEventoClimatico(**tipo.dict())
#     db.add(db_tipo)
#     db.commit()
#     db.refresh(db_tipo)
#     return db_tipo

# @router.put("/tipo_evento_climatico/{tipo_id}", response_model=schemas.TipoEventoClimatico)
# def actualizar_tipo_evento_climatico(tipo_id: int, tipo: schemas.TipoEventoClimaticoCreate, db: Session = Depends(get_db)):
#     db_tipo = db.query(TipoEventoClimatico).filter(TipoEventoClimatico.id == tipo_id).first()
#     if not db_tipo:
#         raise HTTPException(status_code=404, detail="Tipo de evento climático no encontrado")
#     for key, value in tipo.dict().items():
#         setattr(db_tipo, key, value)
#     db.commit()
#     db.refresh(db_tipo)
#     return db_tipo

# @router.delete("/tipo_evento_climatico/{tipo_id}")
# def eliminar_tipo_evento_climatico(tipo_id: int, db: Session = Depends(get_db)):
#     db_tipo = db.query(TipoEventoClimatico).filter(TipoEventoClimatico.id == tipo_id).first()
#     if not db_tipo:
#         raise HTTPException(status_code=404, detail="Tipo de evento climático no encontrado")
#     db.delete(db_tipo)
#     db.commit()
#     return {"ok": True}

# # =================== CATALOGO: VARIABLE AMBIENTAL ===================
# @router.get("/variable_ambiental")
# def listar_variable_ambiental(
#     limit: int = Query(100, ge=1, le=1000),
#     offset: int = Query(0, ge=0),
#     db: Session = Depends(get_db)
# ):
#     query = db.query(VariableAmbiental)
#     total = query.count()
#     variables = query.offset(offset).limit(limit).all()
#     return {"count": total, "results": variables}

# @router.get("/variable_ambiental/{variable_id}", response_model=schemas.VariableAmbiental)
# def obtener_variable_ambiental(variable_id: int, db: Session = Depends(get_db)):
#     variable = db.query(VariableAmbiental).filter(VariableAmbiental.id == variable_id).first()
#     if not variable:
#         raise HTTPException(status_code=404, detail="Variable ambiental no encontrada")
#     return variable

# @router.post("/variable_ambiental", response_model=schemas.VariableAmbiental)
# def crear_variable_ambiental(variable: schemas.VariableAmbientalCreate, db: Session = Depends(get_db)):
#     db_variable = VariableAmbiental(**variable.dict())
#     db.add(db_variable)
#     db.commit()
#     db.refresh(db_variable)
#     return db_variable

# @router.put("/variable_ambiental/{variable_id}", response_model=schemas.VariableAmbiental)
# def actualizar_variable_ambiental(variable_id: int, variable: schemas.VariableAmbientalCreate, db: Session = Depends(get_db)):
#     db_variable = db.query(VariableAmbiental).filter(VariableAmbiental.id == variable_id).first()
#     if not db_variable:
#         raise HTTPException(status_code=404, detail="Variable ambiental no encontrada")
#     for key, value in variable.dict().items():
#         setattr(db_variable, key, value)
#     db.commit()
#     db.refresh(db_variable)
#     return db_variable

# @router.delete("/variable_ambiental/{variable_id}")
# def eliminar_variable_ambiental(variable_id: int, db: Session = Depends(get_db)):
#     db_variable = db.query(VariableAmbiental).filter(VariableAmbiental.id == variable_id).first()
#     if not db_variable:
#         raise HTTPException(status_code=404, detail="Variable ambiental no encontrada")
#     db.delete(db_variable)
#     db.commit()
#     return {"ok": True}

# # =================== CATALOGO:TIPO AMENAZA ===================
# @router.get("/tipo_amenaza")
# def listar_tipo_amenaza(
#     limit: int = Query(100, ge=1, le=1000),
#     offset: int = Query(0, ge=0),
#     db: Session = Depends(get_db)
# ):
#     query = db.query(TipoAmenaza)
#     total = query.count()
#     amenazas = query.offset(offset).limit(limit).all()
#     return {"count": total, "results": amenazas}

# @router.get("/tipo_amenaza/{amenaza_id}", response_model=schemas.TipoAmenaza)
# def obtener_tipo_amenaza(amenaza_id: int, db: Session = Depends(get_db)):
#     amenaza = db.query(TipoAmenaza).filter(TipoAmenaza.id == amenaza_id).first()
#     if not amenaza:
#         raise HTTPException(status_code=404, detail="Tipo de amenaza no encontrado")
#     return amenaza

# @router.post("/tipo_amenaza", response_model=schemas.TipoAmenaza)
# def crear_tipo_amenaza(amenaza: schemas.TipoAmenazaCreate, db: Session = Depends(get_db)):
#     db_amenaza = TipoAmenaza(**amenaza.dict())
#     db.add(db_amenaza)
#     db.commit()
#     db.refresh(db_amenaza)
#     return db_amenaza

# @router.put("/tipo_amenaza/{amenaza_id}", response_model=schemas.TipoAmenaza)
# def actualizar_tipo_amenaza(amenaza_id: int, amenaza: schemas.TipoAmenazaCreate, db: Session = Depends(get_db)):
#     db_amenaza = db.query(TipoAmenaza).filter(TipoAmenaza.id == amenaza_id).first()
#     if not db_amenaza:
#         raise HTTPException(status_code=404, detail="Tipo de amenaza no encontrado")
#     for key, value in amenaza.dict().items():
#         setattr(db_amenaza, key, value)
#     db.commit()
#     db.refresh(db_amenaza)
#     return db_amenaza

# @router.delete("/tipo_amenaza/{amenaza_id}")
# def eliminar_tipo_amenaza(amenaza_id: int, db: Session = Depends(get_db)):
#     db_amenaza = db.query(TipoAmenaza).filter(TipoAmenaza.id == amenaza_id).first()
#     if not db_amenaza:
#         raise HTTPException(status_code=404, detail="Tipo de amenaza no encontrado")
#     db.delete(db_amenaza)
#     db.commit()
#     return {"ok": True}

# # =================== CATALOGO: CLASE USO SUELO ===================
# @router.get("/clase_uso_suelo")
# def listar_clase_uso_suelo(
#     limit: int = Query(100, ge=1, le=1000),
#     offset: int = Query(0, ge=0),
#     db: Session = Depends(get_db)
# ):
#     query = db.query(ClaseUsoSuelo)
#     total = query.count()
#     clases = query.offset(offset).limit(limit).all()
#     return {"count": total, "results": clases}

# @router.get("/clase_uso_suelo/{clase_id}", response_model=schemas.ClaseUsoSuelo)
# def obtener_clase_uso_suelo(clase_id: int, db: Session = Depends(get_db)):
#     clase = db.query(ClaseUsoSuelo).filter(ClaseUsoSuelo.id == clase_id).first()
#     if not clase:
#         raise HTTPException(status_code=404, detail="Clase de uso de suelo no encontrada")
#     return clase

# @router.post("/clase_uso_suelo", response_model=schemas.ClaseUsoSuelo)
# def crear_clase_uso_suelo(clase: schemas.ClaseUsoSueloCreate, db: Session = Depends(get_db)):
#     db_clase = ClaseUsoSuelo(**clase.dict())
#     db.add(db_clase)
#     db.commit()
#     db.refresh(db_clase)
#     return db_clase

# @router.put("/clase_uso_suelo/{clase_id}", response_model=schemas.ClaseUsoSuelo)
# def actualizar_clase_uso_suelo(clase_id: int, clase: schemas.ClaseUsoSueloCreate, db: Session = Depends(get_db)):
#     db_clase = db.query(ClaseUsoSuelo).filter(ClaseUsoSuelo.id == clase_id).first()
#     if not db_clase:
#         raise HTTPException(status_code=404, detail="Clase de uso de suelo no encontrada")
#     for key, value in clase.dict().items():
#         setattr(db_clase, key, value)
#     db.commit()
#     db.refresh(db_clase)
#     return db_clase

# @router.delete("/clase_uso_suelo/{clase_id}")
# def eliminar_clase_uso_suelo(clase_id: int, db: Session = Depends(get_db)):
#     db_clase = db.query(ClaseUsoSuelo).filter(ClaseUsoSuelo.id == clase_id).first()
#     if not db_clase:
#         raise HTTPException(status_code=404, detail="Clase de uso de suelo no encontrada")
#     db.delete(db_clase)
#     db.commit()
#     return {"ok": True}
