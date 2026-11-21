"""
Router: Exportación de información
Descripción: Permite consultar los módulos disponibles y exportar información
              de la Agroplataforma en formatos JSON, CSV y Excel.
              Las exportaciones están restringidas al administrador.

==================== MÓDULOS DISPONIBLES ====================

1. CONSULTA DE MÓDULOS
   GET     /modulos                     → Lista los módulos disponibles para exportación.

==================== EXPORTACIÓN JSON ====================

2. EXPORTACIÓN JSON
   GET     /{modulo}/json               → Exporta información de un módulo en formato JSON.
                                          Actualmente implementado para productores.

==================== EXPORTACIÓN CSV ====================

3. EXPORTACIÓN CSV
   GET     /{modulo}/csv                → Exporta las tablas configuradas de un módulo
                                          en archivos CSV agrupados dentro de un ZIP.

==================== EXPORTACIÓN EXCEL ====================

4. EXPORTACIÓN EXCEL
   GET     /{modulo}/excel              → Exporta las tablas configuradas de un módulo
                                          en un archivo Excel con hojas independientes.

==================== FORMATOS Y ORIGEN DE DATOS ====================

- JSON: Exportación implementada actualmente para productores.
- CSV: Exportación de tablas PostgreSQL en archivos ZIP.
- Excel: Exportación de tablas PostgreSQL en hojas independientes.
- PostgreSQL: Productores, parcelas, germoplasma, social, cultural,
              fenotípico, agronómico, geográfico, ambiental y trazabilidad.
- MongoDB: Multimedia aparece como módulo disponible, pero su exportación
           todavía no está implementada para CSV ni Excel.

==================== SEGURIDAD ====================

- Todos los endpoints requieren autenticación con rol administrador.

==================== RESUMEN ====================

Total de endpoints: 4
Módulos disponibles: 11
Formatos de exportación: JSON, CSV y Excel
Rol autorizado: administrador

"""
import json
import csv
import io
import zipfile

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from fastapi.encoders import jsonable_encoder

from sqlalchemy import Table, MetaData, select, func
from sqlalchemy.orm import Session

from database import get_db
from models.core import Productor

from core.security import requiere_rol
from schemas.usuarios import Rol
from openpyxl import Workbook

router = APIRouter()

admin_required = requiere_rol(Rol.administrador)


# ==========================================================
# MÓDULOS DISPONIBLES PARA EXPORTACIÓN
# ==========================================================

MODULOS_EXPORTABLES = {
    "productores": {
        "nombre": "Productores",
        "origen": "postgresql"
    },
    "parcelas": {
        "nombre": "Parcelas",
        "origen": "postgresql"
    },
    "germoplasma": {
        "nombre": "Germoplasma",
        "origen": "postgresql"
    },
    "social": {
        "nombre": "Información social",
        "origen": "postgresql"
    },
    "cultural": {
        "nombre": "Información cultural",
        "origen": "postgresql"
    },
    "fenotipico": {
        "nombre": "Información fenotípica",
        "origen": "postgresql"
    },
    "agronomico": {
        "nombre": "Información agronómica",
        "origen": "postgresql"
    },
    "geografico": {
        "nombre": "Información geográfica",
        "origen": "postgresql"
    },
    "ambiental": {
        "nombre": "Información ambiental",
        "origen": "postgresql"
    },
    "trazabilidad": {
        "nombre": "Trazabilidad",
        "origen": "postgresql"
    },
    "multimedia_mongo": {
        "nombre": "Multimedia",
        "origen": "mongodb"
    }
}


@router.get("/modulos")
def listar_modulos(
    usuario: dict = Depends(admin_required)
):
    return {
        "mensaje": "Módulos disponibles para exportación",
        "modulos": MODULOS_EXPORTABLES
    }

# ==========================================================
# EXPORTACIÓN JSON
# ==========================================================

@router.get("/{modulo}/json")
def exportar_json(
    modulo: str,
    db: Session = Depends(get_db),
    usuario: dict = Depends(admin_required)
):
    if modulo not in MODULOS_EXPORTABLES:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=404,
            detail="Módulo de exportación no encontrado"
        )

    if modulo == "productores":

        registros = db.query(Productor).all()

        datos = []

        for registro in registros:
            fila = {
                columna.name: getattr(registro, columna.name)
                for columna in Productor.__table__.columns
            }

            datos.append(fila)

        contenido = json.dumps(
            jsonable_encoder(datos),
            ensure_ascii=False,
            indent=4
        )

        return Response(
            content=contenido,
            media_type="application/json",
            headers={
                "Content-Disposition":
                    'attachment; filename="productores.json"'
            }
        )

    from fastapi import HTTPException

    raise HTTPException(
        status_code=501,
        detail=f"La exportación JSON del módulo '{modulo}' todavía no está implementada"
    )

# ==========================================================
# TABLAS DISPONIBLES PARA EXPORTACIÓN CSV
# ==========================================================

TABLAS_POR_MODULO = {

    "productores": [
        ("core", "productor"),
        ("social", "productor_usuario"),
        ("social", "productor_lengua"),
        ("social", "productor_practica"),
        ("social", "tecnico_productor"),
    ],

    "parcelas": [
        ("core", "parcela"),
        ("core", "ubicacion"),
        ("core", "siembra"),
        ("geo", "historial_parcela"),
        ("geo", "visita_campo"),
        ("geo", "observacion_campo"),
        ("geo", "actividad_campo"),
    ],

    "germoplasma": [
        ("core", "germoplasma"),
        ("core", "productor_germoplasma"),
    ],

    "social": [
        ("social", "consentimiento"),
        ("social", "economia_cultivo"),
        ("social", "entrevista"),
        ("social", "geolocalizacion_productor"),
        ("social", "guias_entrevista"),
        ("social", "informante"),
        ("social", "investigador"),
        ("social", "perfil_socioeconomico"),
        ("social", "preguntas_guia"),
        ("social", "respuestas_entrevista"),
        ("social", "red_intercambio"),
        ("social", "seguridad_alimentaria"),
        ("social", "sistema_semilla"),
        ("social", "tecnico_campo"),
        ("social", "vulnerabilidad_climatica"),
    ],

    "cultural": [
        ("cultural", "gastronomia_productor"),
        ("cultural", "gastronomia_tradicional"),
        ("cultural", "identidad_cultural"),
        ("cultural", "medio_cultural"),
        ("cultural", "narrativa_oral"),
        ("cultural", "nombre_lengua_originaria"),
        ("cultural", "ritual_agricola"),
        ("cultural", "ritual_productor"),
        ("cultural", "saber_tradicional"),
        ("cultural", "sesion_entrevista"),
        ("cultural", "transmision_conocimiento"),
        ("cultural", "uso_maiz"),
    ],

    "fenotipico": [
        ("fenotipico", "evaluacion_fenotipica"),
        ("fenotipico", "evidencia"),
        ("fenotipico", "muestra_nutrimental"),
        ("fenotipico", "resultado_nutrimental"),
        ("fenotipico", "submuestra_nutrimental"),
        ("fenotipico", "valores_fenotipicos"),
    ],

    "agronomico": [
        ("agro", "registros_agronomicos"),
        ("agro", "variedad"),
    ],

    "geografico": [
        ("geo", "actividad_campo"),
        ("geo", "cambio_uso_suelo"),
        ("geo", "capa_sig"),
        ("geo", "historial_parcela"),
        ("geo", "imagen_satelital"),
        ("geo", "observacion_campo"),
        ("geo", "producto_dron"),
        ("geo", "visita_campo"),
        ("geo", "vuelo_dron"),
        ("geo", "zona_prioritaria"),
    ],

    "ambiental": [
        ("ambiental", "amenaza"),
        ("ambiental", "condicion_edafica"),
        ("ambiental", "estacion_meteorologica"),
        ("ambiental", "indice_vegetacion"),
        ("ambiental", "medicion_ambiental"),
        ("ambiental", "serie_ndvi"),
    ],

    "trazabilidad": [
        ("trazabilidad", "formato_archivo"),
        ("trazabilidad", "fuente"),
        ("trazabilidad", "multimedia"),
        ("trazabilidad", "origen_material_agricola"),
        ("trazabilidad", "tipo_capa_sig"),
        ("trazabilidad", "tipo_producto_dron"),
    ],
}

# ==========================================================
# FUNCIONES AUXILIARES PARA CSV
# ==========================================================

COLUMNAS_EXCLUIDAS = {
    "hashed_password",
    "password",
    "password_hash",
    "api_key",
    "secret",
    "access_token",
    "refresh_token",
}


def convertir_valor(valor):

    if valor is None:
        return ""

    if isinstance(valor, (datetime, date)):
        return valor.isoformat()

    if isinstance(valor, (UUID, Decimal)):
        return str(valor)

    if isinstance(valor, (dict, list)):
        return json.dumps(valor, ensure_ascii=False, default=str)

    if isinstance(valor, bytes):
        return valor.decode("utf-8", errors="replace")

    return str(valor)


def obtener_datos_tabla(db: Session, esquema: str, nombre_tabla: str):

    metadata = MetaData()

    tabla = Table(
        nombre_tabla,
        metadata,
        schema=esquema,
        autoload_with=db.get_bind()
    )

    columnas = []
    expresiones = []

    for columna in tabla.columns:

        if columna.name.lower() in COLUMNAS_EXCLUIDAS:
            continue

        columnas.append(columna.name)

        tipo = columna.type.__class__.__name__.lower()

        if "geometry" in tipo or "geography" in tipo:
            expresiones.append(
                func.ST_AsText(columna).label(columna.name)
            )
        else:
            expresiones.append(columna)

    consulta = select(*expresiones)

    resultados = db.execute(consulta).mappings().all()

    return columnas, resultados

# ==========================================================
# EXPORTACIÓN CSV
# ==========================================================

@router.get("/{modulo}/csv")
def exportar_csv(
    modulo: str,
    db: Session = Depends(get_db),
    usuario: dict = Depends(admin_required)
):

    if modulo not in MODULOS_EXPORTABLES:
        raise HTTPException(
            status_code=404,
            detail="Módulo de exportación no encontrado"
        )

    if MODULOS_EXPORTABLES[modulo]["origen"] != "postgresql":
        raise HTTPException(
            status_code=501,
            detail="Este módulo todavía no tiene exportación CSV"
        )

    tablas = TABLAS_POR_MODULO.get(modulo)

    if not tablas:
        raise HTTPException(
            status_code=501,
            detail="No hay tablas configuradas para este módulo"
        )

    archivo_zip = io.BytesIO()

    try:

        with zipfile.ZipFile(
            archivo_zip,
            mode="w",
            compression=zipfile.ZIP_DEFLATED
        ) as zip_file:

            for esquema, nombre_tabla in tablas:

                columnas, registros = obtener_datos_tabla(
                    db,
                    esquema,
                    nombre_tabla
                )

                contenido_csv = io.StringIO()

                escritor = csv.DictWriter(
                    contenido_csv,
                    fieldnames=columnas,
                    extrasaction="ignore"
                )

                escritor.writeheader()

                for registro in registros:

                    fila = {
                        columna: convertir_valor(registro[columna])
                        for columna in columnas
                    }

                    escritor.writerow(fila)

                nombre_archivo = f"{esquema}_{nombre_tabla}.csv"

                zip_file.writestr(
                    nombre_archivo,
                    "\ufeff" + contenido_csv.getvalue()
                )

        archivo_zip.seek(0)

        return Response(
            content=archivo_zip.getvalue(),
            media_type="application/zip",
            headers={
                "Content-Disposition":
                    f'attachment; filename="{modulo}_csv.zip"'
            }
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Error al exportar CSV: {str(error)}"
        )

def convertir_valor_excel(valor):

    if valor is None:
        return None

    if isinstance(valor, datetime):

        if valor.tzinfo is not None:
            valor = valor.replace(tzinfo=None)

        return valor

    if isinstance(valor, date):
        return valor

    if isinstance(valor, (UUID, Decimal)):
        return str(valor)

    if isinstance(valor, bytes):
        return valor.decode("utf-8", errors="replace")

    if isinstance(valor, (dict, list)):
        return json.dumps(
            valor,
            ensure_ascii=False,
            default=str
        )

    if isinstance(valor, (str, int, float, bool)):
        return valor

    return str(valor)

# ==========================================================
# EXPORTACIÓN EXCEL
# ==========================================================

@router.get("/{modulo}/excel")
def exportar_excel(
    modulo: str,
    db: Session = Depends(get_db),
    usuario: dict = Depends(admin_required)
):

    if modulo not in MODULOS_EXPORTABLES:
        raise HTTPException(
            status_code=404,
            detail="Módulo de exportación no encontrado"
        )

    if MODULOS_EXPORTABLES[modulo]["origen"] != "postgresql":
        raise HTTPException(
            status_code=501,
            detail="Este módulo todavía no tiene exportación Excel"
        )

    tablas = TABLAS_POR_MODULO.get(modulo)

    if not tablas:
        raise HTTPException(
            status_code=501,
            detail="No hay tablas configuradas para este módulo"
        )

    libro = Workbook()
    libro.remove(libro.active)

    nombres_hojas = set()

    try:

        for esquema, nombre_tabla in tablas:

            columnas, registros = obtener_datos_tabla(
                db,
                esquema,
                nombre_tabla
            )

            nombre_hoja = f"{esquema}_{nombre_tabla}"[:31]

            nombre_original = nombre_hoja
            contador = 1

            while nombre_hoja in nombres_hojas:
                sufijo = f"_{contador}"
                nombre_hoja = nombre_original[:31-len(sufijo)] + sufijo
                contador += 1

            nombres_hojas.add(nombre_hoja)

            hoja = libro.create_sheet(title=nombre_hoja)

            hoja.append(columnas)

            for registro in registros:

                fila = [
                    convertir_valor_excel(registro[columna])
                    for columna in columnas
                ]

                hoja.append(fila)

            hoja.freeze_panes = "A2"

            hoja.auto_filter.ref = hoja.dimensions

        archivo = io.BytesIO()

        libro.save(archivo)
        archivo.seek(0)

        return Response(
            content=archivo.getvalue(),
            media_type=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),
            headers={
                "Content-Disposition":
                    f'attachment; filename="{modulo}.xlsx"'
            }
        )

    except Exception as error:

        raise HTTPException(
            status_code=500,
            detail=f"Error al exportar Excel: {str(error)}"
        )