"""
Conexión MongoDB: Base de Datos Agroplataforma

Descripción:
Configura la conexión con MongoDB para la base de datos NoSQL
de la Agroplataforma. Define el cliente de conexión, selecciona
la base de datos y establece las referencias a las colecciones
utilizadas para almacenar información multimedia, fenotípica,
agronómica, ambiental, geoespacial y de trazabilidad.

También incluye una función para verificar la disponibilidad
de la conexión con el servidor MongoDB.

==================== CONFIGURACIÓN ====================

1. VARIABLES DE ENTORNO

- MONGO_URI:
  Define la dirección de conexión al servidor MongoDB.
  Valor predeterminado: mongodb://agro-mongodb:27017

- MONGO_DB:
  Define el nombre de la base de datos utilizada.
  Valor predeterminado: agroplataforma_nosql

2. CLIENTE MONGODB

- mongo_client:
  Instancia de MongoClient utilizada para establecer la conexión
  con el servidor MongoDB.

- serverSelectionTimeoutMS:
  Establece un tiempo máximo de espera de 5000 milisegundos
  para seleccionar un servidor disponible.

- mongo_db:
  Referencia a la base de datos seleccionada mediante
  la configuración MONGO_DB.

==================== COLECCIONES ====================

1. MULTIMEDIA Y TRAZABILIDAD
   - multimedia_collection
     Colección: trazabilidad_multimedia

   - medios_parcela_collection
     Colección: medios_parcela

   - medios_culturales_collection
     Colección: medios_culturales

2. INFORMACIÓN FENOTÍPICA
   - evidencias_fenotipicas_collection
     Colección: evidencias_fenotipicas

   - caracterizacion_maiz_collection
     Colección: caracterizaciones_maiz

   - multimedia_fenotipica_collection
     Colección: multimedia_fenotipica

   - observaciones_fenologicas_collection
     Colección: observaciones_fenologicas

   - multimedia_observaciones_fenologicas_collection
     Colección: multimedia_observaciones_fenologicas

3. GERMOPLASMA
   - germoplasma_imagenes_collection
     Colección: germoplasma_imagenes

4. INFORMACIÓN AGRONÓMICA
   - informacion_agronomica_collection
     Colección: informacion_agronomica

5. INFORMACIÓN AMBIENTAL
   - informacion_ambiental_collection
     Colección: informacion_ambiental

6. INFORMACIÓN GEOESPACIAL
   - informacion_geoespacial_collection
     Colección: informacion_geoespacial

7. HISTORIAL TEMPORAL
   - historial_temporal_collection
     Colección: historial_temporal

8. CONTADORES
   - contadores_collection
     Colección: contadores

==================== FUNCIONALIDAD ====================

- Conexión con MongoDB:
  Inicializa el cliente de MongoDB utilizando la dirección
  configurada mediante la variable de entorno MONGO_URI.

- Selección de base de datos:
  Obtiene la referencia a la base de datos agroplataforma_nosql
  o al nombre configurado mediante MONGO_DB.

- Acceso a colecciones:
  Define referencias reutilizables para las colecciones utilizadas
  por los diferentes módulos de la Agroplataforma.

- Verificación de conexión:
  La función verificar_mongo() ejecuta el comando ping
  sobre el servidor MongoDB.

  Si la operación se realiza correctamente, retorna True.
  Si ocurre un error de conexión, la excepción se propaga
  al código que invoque la función.
"""
import os

from pymongo import MongoClient

MONGO_URI = os.getenv("MONGO_URI", "mongodb://agro-mongodb:27017")

MONGO_DB = os.getenv("MONGO_DB", "agroplataforma_nosql")

mongo_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)

mongo_db = mongo_client[MONGO_DB]


# ==========================================================
# COLECCIONES
# ==========================================================

multimedia_collection = mongo_db["trazabilidad_multimedia"]
medios_parcela_collection = mongo_db["medios_parcela"]
medios_culturales_collection = mongo_db["medios_culturales"]
saber_tradicional_collection = mongo_db["saber_tradicional"]
rituales_agricolas_collection = mongo_db["rituales_agricolas"]
narrativas_orales_collection = mongo_db["narrativas_orales"]
gastronomia_tradicional_collection = mongo_db["gastronomia_tradicional"]
transmision_conocimiento_collection = mongo_db["transmision_conocimiento"]
identidad_cultural_collection = mongo_db["identidad_cultural"]
nombre_lengua_originaria_collection = mongo_db["nombre_lengua_originaria"]
medios_culturales_collection = mongo_db["medios_culturales"]
usos_maiz_collection = mongo_db["usos_maiz"]
evidencias_fenotipicas_collection = mongo_db["evidencias_fenotipicas"]
germoplasma_imagenes_collection = mongo_db["germoplasma_imagenes"]
caracterizacion_maiz_collection = mongo_db["caracterizaciones_maiz"]
informacion_agronomica_collection = mongo_db["informacion_agronomica"]
informacion_ambiental_collection = mongo_db["informacion_ambiental"]
informacion_geoespacial_collection = mongo_db["informacion_geoespacial"]
historial_temporal_collection = mongo_db["historial_temporal"]
contadores_collection = mongo_db["contadores"]
multimedia_fenotipica_collection = mongo_db["multimedia_fenotipica"]
observaciones_fenologicas_collection = mongo_db["observaciones_fenologicas"]
multimedia_observaciones_fenologicas_collection = mongo_db["multimedia_observaciones_fenologicas"]

def verificar_mongo():
    mongo_client.admin.command("ping")
    return True
