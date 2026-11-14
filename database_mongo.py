import os

from pymongo import MongoClient


MONGO_URI = os.getenv(
    "MONGO_URI",
    "mongodb://agro-mongodb:27017"
)

MONGO_DB = os.getenv(
    "MONGO_DB",
    "agroplataforma_nosql"
)


mongo_client = MongoClient(
    MONGO_URI,
    serverSelectionTimeoutMS=5000
)

mongo_db = mongo_client[MONGO_DB]


# ==========================================================
# COLECCIONES
# ==========================================================

multimedia_collection = mongo_db[
    "trazabilidad_multimedia"
]

medios_parcela_collection = mongo_db[
    "medios_parcela"
]

medios_culturales_collection = mongo_db[
    "medios_culturales"
]

evidencias_fenotipicas_collection = mongo_db[
    "evidencias_fenotipicas"
]

germoplasma_imagenes_collection = mongo_db[
"germoplasma_imagenes"
]

caracterizacion_maiz_collection = mongo_db[
    "caracterizaciones_maiz"
]

informacion_agronomica_collection = mongo_db[
    "informacion_agronomica"
]

informacion_ambiental_collection = mongo_db[
    "informacion_ambiental"
]

informacion_geoespacial_collection = mongo_db[
    "informacion_geoespacial"]

historial_temporal_collection = mongo_db[
    "historial_temporal"
]

contadores_collection = mongo_db[
    "contadores"
]

multimedia_fenotipica_collection = mongo_db[
    "multimedia_fenotipica"
]

observaciones_fenologicas_collection = mongo_db[
    "observaciones_fenologicas"
]

multimedia_observaciones_fenologicas_collection = mongo_db[
    "multimedia_observaciones_fenologicas"
]

def verificar_mongo():
    mongo_client.admin.command("ping")
    return True
