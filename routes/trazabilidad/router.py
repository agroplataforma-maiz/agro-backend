"""
Router: Catálogos del Eje de Trazabilidad y Geodatos
Descripción:
    Administra los catálogos utilizados para clasificar productos de dron,
    formatos de archivo, capas SIG, fuentes de captura, fuentes de información,
    orígenes de muestras y orígenes de semillas.

    Proporciona operaciones de consulta, registro, actualización y eliminación
    de los elementos de cada catálogo, así como una ruta general de estado
    del módulo y una verificación de conexión con la base de datos.

==================== SECCIÓN 1: ESTADO DEL MÓDULO ====================

1. RUTAS GENERALES
   GET     /                       → Comprueba que el catálogo está funcionando.
   GET     /healthcheck            → Verifica la conexión con la base de datos mediante SELECT 1.

==================== SECCIÓN 2: CATÁLOGOS DE TRAZABILIDAD ====================

2. TIPO DE PRODUCTO DE DRON
   GET     /tipo_producto_dron              → Lista los tipos de productos de dron con paginación.
   GET     /tipo_producto_dron/{producto_id} → Obtiene un tipo de producto de dron por ID.
   POST    /tipo_producto_dron              → Registra un nuevo tipo de producto de dron.
   PUT     /tipo_producto_dron/{producto_id} → Actualiza un tipo de producto de dron.
   DELETE  /tipo_producto_dron/{producto_id} → Elimina un tipo de producto de dron.

3. FORMATO DE ARCHIVO
   GET     /formato_archivo                 → Lista los formatos de archivo con paginación.
   GET     /formato_archivo/{formato_id}    → Obtiene un formato de archivo por ID.
   POST    /formato_archivo                 → Registra un nuevo formato de archivo.
   PUT     /formato_archivo/{formato_id}    → Actualiza un formato de archivo.
   DELETE  /formato_archivo/{formato_id}    → Elimina un formato de archivo.

4. TIPO DE CAPA SIG
   GET     /tipo_capa_sig                   → Lista los tipos de capas SIG con paginación.
   GET     /tipo_capa_sig/{capa_id}         → Obtiene un tipo de capa SIG por ID.
   POST    /tipo_capa_sig                   → Registra un nuevo tipo de capa SIG.
   PUT     /tipo_capa_sig/{capa_id}         → Actualiza un tipo de capa SIG.
   DELETE  /tipo_capa_sig/{capa_id}         → Elimina un tipo de capa SIG.

5. FUENTE DE CAPTURA
   GET     /fuente_captura                  → Lista las fuentes de captura con paginación.
   GET     /fuente_captura/{fuente_id}      → Obtiene una fuente de captura por ID.
   POST    /fuente_captura                  → Registra una nueva fuente de captura.
   PUT     /fuente_captura/{fuente_id}      → Actualiza una fuente de captura.
   DELETE  /fuente_captura/{fuente_id}      → Elimina una fuente de captura.

6. FUENTE DE INFORMACIÓN
   GET     /fuente_informacion              → Lista las fuentes de información con paginación.
   GET     /fuente_informacion/{fuente_id}  → Obtiene una fuente de información por ID.
   POST    /fuente_informacion              → Registra una nueva fuente de información.
   PUT     /fuente_informacion/{fuente_id}  → Actualiza una fuente de información.
   DELETE  /fuente_informacion/{fuente_id}  → Elimina una fuente de información.

7. ORIGEN DE MUESTRA
   GET     /origen_muestra                  → Lista los orígenes de muestras con paginación.
   GET     /origen_muestra/{origen_id}      → Obtiene un origen de muestra por ID.
   POST    /origen_muestra                  → Registra un nuevo origen de muestra.
   PUT     /origen_muestra/{origen_id}      → Actualiza un origen de muestra.
   DELETE  /origen_muestra/{origen_id}      → Elimina un origen de muestra.

8. ORIGEN DE SEMILLA
   GET     /origen_semilla                  → Lista los orígenes de semillas con paginación.
   GET     /origen_semilla/{origen_id}      → Obtiene un origen de semilla por ID.
   POST    /origen_semilla                  → Registra un nuevo origen de semilla.
   PUT     /origen_semilla/{origen_id}      → Actualiza un origen de semilla.
   DELETE  /origen_semilla/{origen_id}      → Elimina un origen de semilla.

==================== RESUMEN ====================

Total de secciones: 2
Total de grupos funcionales: 8
Total de catálogos: 7
Total de endpoints declarados: 37
Total de rutas únicas: 37

Distribución por método HTTP:
- GET:    16
- POST:    7
- PUT:     7
- DELETE:  7

Características:
- Los siete catálogos cuentan con operaciones CRUD completas.
- Los listados utilizan paginación mediante limit y offset.
- Límite predeterminado: 100 registros.
- Límite máximo: 1000 registros.
- Las operaciones utilizan SQLAlchemy y PostgreSQL.
- Los modelos pertenecen al módulo models.trazabilidad.
- Los esquemas de respuesta y creación pertenecen a schemas.trazabilidad.
"""
from pydoc import text

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db

from models.trazabilidad import FormatoArchivo, FuenteCaptura, FuenteInformacion, OrigenMuestra, OrigenSemilla, TipoCapaSIG, TipoProductoDron

import schemas.trazabilidad as trazabilidad

router = APIRouter()

@router.get("/")
def get_catalogo():
    return {"modulo": "Catálogo funcionando"}

@router.get("/healthcheck", tags=["health"])
def healthcheck(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok"}
    except Exception as e:
        return {"status": "error", "detail": str(e)}
    


# -- EJE DE TRAZABILIDAD Y GEODATOS --

# =================== CATALOGO: TIPO PRODUCTO DRON ===================
from fastapi import Query

@router.get("/tipo_producto_dron")
def listar_tipo_producto_dron(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(TipoProductoDron)
    total = query.count()
    productos = query.offset(offset).limit(limit).all()
    return {"count": total, "results": productos}

@router.get("/tipo_producto_dron/{producto_id}", response_model=trazabilidad.TipoProductoDron)
def obtener_tipo_producto_dron(producto_id: int, db: Session = Depends(get_db)):
    producto = db.query(TipoProductoDron).filter(TipoProductoDron.id == producto_id).first()
    if not producto:
        raise HTTPException(status_code=404, detail="Tipo de producto de dron no encontrado")
    return producto

@router.post("/tipo_producto_dron", response_model=trazabilidad.TipoProductoDron)
def crear_tipo_producto_dron(producto: trazabilidad.TipoProductoDronCreate, db: Session = Depends(get_db)):
    db_producto = TipoProductoDron(**producto.dict())
    db.add(db_producto)
    db.commit()
    db.refresh(db_producto)
    return db_producto

@router.put("/tipo_producto_dron/{producto_id}", response_model=trazabilidad.TipoProductoDron)
def actualizar_tipo_producto_dron(producto_id: int, producto: trazabilidad.TipoProductoDronCreate, db: Session = Depends(get_db)):
    db_producto = db.query(TipoProductoDron).filter(TipoProductoDron.id == producto_id).first()
    if not db_producto:
        raise HTTPException(status_code=404, detail="Tipo de producto de dron no encontrado")
    for key, value in producto.dict().items():
        setattr(db_producto, key, value)
    db.commit()
    db.refresh(db_producto)
    return db_producto

@router.delete("/tipo_producto_dron/{producto_id}")
def eliminar_tipo_producto_dron(producto_id: int, db: Session = Depends(get_db)):
    db_producto = db.query(TipoProductoDron).filter(TipoProductoDron.id == producto_id).first()
    if not db_producto:
        raise HTTPException(status_code=404, detail="Tipo de producto de dron no encontrado")
    db.delete(db_producto)
    db.commit()
    return {"ok": True}

# =================== CATALOGO: FORMATO ARCHIVO ===================
@router.get("/formato_archivo")
def listar_formato_archivo(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(FormatoArchivo)
    total = query.count()
    formatos = query.offset(offset).limit(limit).all()
    return {"count": total, "results": formatos}

@router.get("/formato_archivo/{formato_id}", response_model=trazabilidad.FormatoArchivo)
def obtener_formato_archivo(formato_id: int, db: Session = Depends(get_db)):
    formato = db.query(FormatoArchivo).filter(FormatoArchivo.id == formato_id).first()
    if not formato:
        raise HTTPException(status_code=404, detail="Formato de archivo no encontrado")
    return formato

@router.post("/formato_archivo", response_model=trazabilidad.FormatoArchivo)
def crear_formato_archivo(formato: trazabilidad.FormatoArchivoCreate, db: Session = Depends(get_db)):
    db_formato = FormatoArchivo(**formato.dict())
    db.add(db_formato)
    db.commit()
    db.refresh(db_formato)
    return db_formato

@router.put("/formato_archivo/{formato_id}", response_model=trazabilidad.FormatoArchivo)
def actualizar_formato_archivo(formato_id: int, formato: trazabilidad.FormatoArchivoCreate, db: Session = Depends(get_db)):
    db_formato = db.query(FormatoArchivo).filter(FormatoArchivo.id == formato_id).first()
    if not db_formato:
        raise HTTPException(status_code=404, detail="Formato de archivo no encontrado")
    for key, value in formato.dict().items():
        setattr(db_formato, key, value)
    db.commit()
    db.refresh(db_formato)
    return db_formato

@router.delete("/formato_archivo/{formato_id}")
def eliminar_formato_archivo(formato_id: int, db: Session = Depends(get_db)):
    db_formato = db.query(FormatoArchivo).filter(FormatoArchivo.id == formato_id).first()
    if not db_formato:
        raise HTTPException(status_code=404, detail="Formato de archivo no encontrado")
    db.delete(db_formato)
    db.commit()
    return {"ok": True}

# =================== CATALOGO: TIPO CAPA SIG ===================
@router.get("/tipo_capa_sig")
def listar_tipo_capa_sig(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(TipoCapaSIG)
    total = query.count()
    capas = query.offset(offset).limit(limit).all()
    return {"count": total, "results": capas}

@router.get("/tipo_capa_sig/{capa_id}", response_model=trazabilidad.TipoCapaSIG)
def obtener_tipo_capa_sig(capa_id: int, db: Session = Depends(get_db)):
    capa = db.query(TipoCapaSIG).filter(TipoCapaSIG.id == capa_id).first()
    if not capa:
        raise HTTPException(status_code=404, detail="Tipo de capa SIG no encontrado")
    return capa

@router.post("/tipo_capa_sig", response_model=trazabilidad.TipoCapaSIG)
def crear_tipo_capa_sig(capa: trazabilidad.TipoCapaSIGCreate, db: Session = Depends(get_db)):
    db_capa = TipoCapaSIG(**capa.dict())
    db.add(db_capa)
    db.commit()
    db.refresh(db_capa)
    return db_capa

@router.put("/tipo_capa_sig/{capa_id}", response_model=trazabilidad.TipoCapaSIG)
def actualizar_tipo_capa_sig(capa_id: int, capa: trazabilidad.TipoCapaSIGCreate, db: Session = Depends(get_db)):
    db_capa = db.query(TipoCapaSIG).filter(TipoCapaSIG.id == capa_id).first()
    if not db_capa:
        raise HTTPException(status_code=404, detail="Tipo de capa SIG no encontrado")
    for key, value in capa.dict().items():
        setattr(db_capa, key, value)
    db.commit()
    db.refresh(db_capa)
    return db_capa

@router.delete("/tipo_capa_sig/{capa_id}")
def eliminar_tipo_capa_sig(capa_id: int, db: Session = Depends(get_db)):
    db_capa = db.query(TipoCapaSIG).filter(TipoCapaSIG.id == capa_id).first()
    if not db_capa:
        raise HTTPException(status_code=404, detail="Tipo de capa SIG no encontrado")
    db.delete(db_capa)
    db.commit()
    return {"ok": True}

# =================== CATALOGO: FUENTE CAPTURA ===================
@router.get("/fuente_captura")
def listar_fuente_captura(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(FuenteCaptura)
    total = query.count()
    fuentes = query.offset(offset).limit(limit).all()
    return {"count": total, "results": fuentes}

@router.get("/fuente_captura/{fuente_id}", response_model=trazabilidad.FuenteCaptura)
def obtener_fuente_captura(fuente_id: int, db: Session = Depends(get_db)):
    fuente = db.query(FuenteCaptura).filter(FuenteCaptura.id == fuente_id).first()
    if not fuente:
        raise HTTPException(status_code=404, detail="Fuente de captura no encontrada")
    return fuente

@router.post("/fuente_captura", response_model=trazabilidad.FuenteCaptura)
def crear_fuente_captura(fuente: trazabilidad.FuenteCapturaCreate, db: Session = Depends(get_db)):
    db_fuente = FuenteCaptura(**fuente.dict())
    db.add(db_fuente)
    db.commit()
    db.refresh(db_fuente)
    return db_fuente

@router.put("/fuente_captura/{fuente_id}", response_model=trazabilidad.FuenteCaptura)
def actualizar_fuente_captura(fuente_id: int, fuente: trazabilidad.FuenteCapturaCreate, db: Session = Depends(get_db)):
    db_fuente = db.query(FuenteCaptura).filter(FuenteCaptura.id == fuente_id).first()
    if not db_fuente:
        raise HTTPException(status_code=404, detail="Fuente de captura no encontrada")
    for key, value in fuente.dict().items():
        setattr(db_fuente, key, value)
    db.commit()
    db.refresh(db_fuente)
    return db_fuente

@router.delete("/fuente_captura/{fuente_id}")
def eliminar_fuente_captura(fuente_id: int, db: Session = Depends(get_db)):
    db_fuente = db.query(FuenteCaptura).filter(FuenteCaptura.id == fuente_id).first()
    if not db_fuente:
        raise HTTPException(status_code=404, detail="Fuente de captura no encontrada")
    db.delete(db_fuente)
    db.commit()
    return {"ok": True}

# =================== CATALOGO: FUENTE INFORMACION ===================
from fastapi import Query

@router.get("/fuente_informacion")
def listar_fuente_informacion(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(FuenteInformacion)
    total = query.count()
    fuentes = query.offset(offset).limit(limit).all()
    return {"count": total, "results": fuentes}

@router.get("/fuente_informacion/{fuente_id}", response_model=trazabilidad.FuenteInformacion)
def obtener_fuente_informacion(fuente_id: int, db: Session = Depends(get_db)):
    fuente = db.query(FuenteInformacion).filter(FuenteInformacion.id == fuente_id).first()
    if not fuente:
        raise HTTPException(status_code=404, detail="Fuente de información no encontrada")
    return fuente

@router.post("/fuente_informacion", response_model=trazabilidad.FuenteInformacion)
def crear_fuente_informacion(fuente: trazabilidad.FuenteInformacionCreate, db: Session = Depends(get_db)):
    db_fuente = FuenteInformacion(**fuente.dict())
    db.add(db_fuente)
    db.commit()
    db.refresh(db_fuente)
    return db_fuente

@router.put("/fuente_informacion/{fuente_id}", response_model=trazabilidad.FuenteInformacion)
def actualizar_fuente_informacion(fuente_id: int, fuente: trazabilidad.FuenteInformacionCreate, db: Session = Depends(get_db)):
    db_fuente = db.query(FuenteInformacion).filter(FuenteInformacion.id == fuente_id).first()
    if not db_fuente:
        raise HTTPException(status_code=404, detail="Fuente de información no encontrada")
    for key, value in fuente.dict().items():
        setattr(db_fuente, key, value)
    db.commit()
    db.refresh(db_fuente)
    return db_fuente

@router.delete("/fuente_informacion/{fuente_id}")
def eliminar_fuente_informacion(fuente_id: int, db: Session = Depends(get_db)):
    db_fuente = db.query(FuenteInformacion).filter(FuenteInformacion.id == fuente_id).first()
    if not db_fuente:
        raise HTTPException(status_code=404, detail="Fuente de información no encontrada")
    db.delete(db_fuente)
    db.commit()
    return {"ok": True}

# =================== CATALOGO: ORIGEN MUESTRA ===================
@router.get("/origen_muestra")
def listar_origen_muestra(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(OrigenMuestra)
    total = query.count()
    origenes = query.offset(offset).limit(limit).all()
    return {"count": total, "results": origenes}

@router.get("/origen_muestra/{origen_id}", response_model=trazabilidad.OrigenMuestra)
def obtener_origen_muestra(origen_id: int, db: Session = Depends(get_db)):
    origen = db.query(OrigenMuestra).filter(OrigenMuestra.id == origen_id).first()
    if not origen:
        raise HTTPException(status_code=404, detail="Origen de muestra no encontrado")
    return origen

@router.post("/origen_muestra", response_model=trazabilidad.OrigenMuestra)
def crear_origen_muestra(origen: trazabilidad.OrigenMuestraCreate, db: Session = Depends(get_db)):
    db_origen = OrigenMuestra(**origen.dict())
    db.add(db_origen)
    db.commit()
    db.refresh(db_origen)
    return db_origen

@router.put("/origen_muestra/{origen_id}", response_model=trazabilidad.OrigenMuestra)
def actualizar_origen_muestra(origen_id: int, origen: trazabilidad.OrigenMuestraCreate, db: Session = Depends(get_db)):
    db_origen = db.query(OrigenMuestra).filter(OrigenMuestra.id == origen_id).first()
    if not db_origen:
        raise HTTPException(status_code=404, detail="Origen de muestra no encontrado")
    for key, value in origen.dict().items():
        setattr(db_origen, key, value)
    db.commit()
    db.refresh(db_origen)
    return db_origen

@router.delete("/origen_muestra/{origen_id}")
def eliminar_origen_muestra(origen_id: int, db: Session = Depends(get_db)):
    db_origen = db.query(OrigenMuestra).filter(OrigenMuestra.id == origen_id).first()
    if not db_origen:
        raise HTTPException(status_code=404, detail="Origen de muestra no encontrado")
    db.delete(db_origen)
    db.commit()
    return {"ok": True}

# =================== CATALOGO: ORIGEN SEMILLA ===================
@router.get("/origen_semilla")
def listar_origen_semilla(
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    query = db.query(OrigenSemilla)
    total = query.count()
    origenes = query.offset(offset).limit(limit).all()
    return {"count": total, "results": origenes}

@router.get("/origen_semilla/{origen_id}", response_model=trazabilidad.OrigenSemilla)
def obtener_origen_semilla(origen_id: int, db: Session = Depends(get_db)):
    origen = db.query(OrigenSemilla).filter(OrigenSemilla.id == origen_id).first()
    if not origen:
        raise HTTPException(status_code=404, detail="Origen de semilla no encontrado")
    return origen

@router.post("/origen_semilla", response_model=trazabilidad.OrigenSemilla)
def crear_origen_semilla(origen: trazabilidad.OrigenSemillaCreate, db: Session = Depends(get_db)):
    db_origen = OrigenSemilla(**origen.dict())
    db.add(db_origen)
    db.commit()
    db.refresh(db_origen)
    return db_origen

@router.put("/origen_semilla/{origen_id}", response_model=trazabilidad.OrigenSemilla)
def actualizar_origen_semilla(origen_id: int, origen: trazabilidad.OrigenSemillaCreate, db: Session = Depends(get_db)):
    db_origen = db.query(OrigenSemilla).filter(OrigenSemilla.id == origen_id).first()
    if not db_origen:
        raise HTTPException(status_code=404, detail="Origen de semilla no encontrado")
    for key, value in origen.dict().items():
        setattr(db_origen, key, value)
    db.commit()
    db.refresh(db_origen)
    return db_origen

@router.delete("/origen_semilla/{origen_id}")
def eliminar_origen_semilla(origen_id: int, db: Session = Depends(get_db)):
    db_origen = db.query(OrigenSemilla).filter(OrigenSemilla.id == origen_id).first()
    if not db_origen:
        raise HTTPException(status_code=404, detail="Origen de semilla no encontrado")
    db.delete(db_origen)
    db.commit()
    return {"ok": True}