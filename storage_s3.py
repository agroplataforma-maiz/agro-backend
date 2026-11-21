"""
Almacenamiento S3/R2: Gestión de Archivos Multimedia

Descripción:
Configura la conexión con un servicio de almacenamiento compatible
con Amazon S3, como AWS S3 o Cloudflare R2. Proporciona funciones
para subir archivos, generar enlaces temporales de acceso y eliminar
objetos almacenados en un bucket.

El módulo centraliza las operaciones de almacenamiento utilizadas
por los diferentes componentes de la Agroplataforma para gestionar
imágenes y otros archivos multimedia.

==================== CONFIGURACIÓN ====================

1. VARIABLES DE ENTORNO

- AWS_BUCKET:
  Nombre del bucket donde se almacenan los archivos.

- AWS_ENDPOINT:
  Dirección del servicio de almacenamiento S3/R2.

- AWS_ACCESS_KEY_ID:
  Identificador de acceso al servicio.

- AWS_SECRET_ACCESS_KEY:
  Clave secreta de acceso al servicio.

- AWS_DEFAULT_REGION:
  Región del servicio.
  Valor predeterminado: auto.

2. CLIENTE S3

- s3_client:
  Instancia del cliente boto3 utilizada para ejecutar operaciones
  sobre el almacenamiento.

  Se configura con el endpoint, las credenciales de acceso,
  la clave secreta y la región correspondiente.

==================== FUNCIONES ====================

1. subir_archivo(archivo, object_key, content_type)

   Permite subir un archivo al bucket configurado.

   Parámetros:
   - archivo: objeto de archivo que se desea almacenar.
   - object_key: ruta o identificador del objeto dentro del bucket.
   - content_type: tipo MIME del archivo.

   Funcionamiento:
   - Utiliza upload_fileobj() para transferir el archivo.
   - Establece el ContentType mediante ExtraArgs.
   - Retorna el object_key del archivo almacenado.

2. generar_url_temporal(object_key, expiracion=900)

   Genera una URL temporal para acceder a un archivo almacenado.

   Parámetros:
   - object_key: identificador del archivo dentro del bucket.
   - expiracion: tiempo de validez del enlace en segundos.
     Valor predeterminado: 900 segundos (15 minutos).

   Funcionamiento:
   - Utiliza generate_presigned_url() con la operación get_object.
   - Incluye el bucket y la clave del archivo.
   - Retorna una URL firmada con tiempo de expiración.

3. eliminar_archivo(object_key)

   Elimina un archivo del almacenamiento S3/R2.

   Parámetros:
   - object_key: ruta del objeto dentro del bucket.

   Funcionamiento:
   - Comprueba que AWS_BUCKET esté configurado.
   - Verifica que object_key no esté vacío.
   - Ejecuta delete_object() para eliminar el archivo.
   - Retorna True cuando la operación se completa correctamente.

==================== VALIDACIONES Y CONFIGURACIÓN ====================

- Configuración mediante variables de entorno:
  Permite establecer las credenciales y los parámetros del servicio
  sin escribirlos directamente en el código.

- Tipo de contenido:
  La función subir_archivo recibe el tipo MIME y lo establece
  como ContentType durante la carga.

- Expiración de enlaces:
  Las URL temporales tienen una duración configurable,
  con un valor predeterminado de 15 minutos.

- Validación de eliminación:
  La función eliminar_archivo genera un ValueError cuando
  no está configurado AWS_BUCKET o cuando object_key está vacío.

- Manejo de errores:
  Las excepciones generadas por boto3 durante las operaciones
  de almacenamiento no se capturan dentro de estas funciones,
  por lo que se propagan al código que las invoca.
"""
import os

import boto3


AWS_BUCKET = os.getenv("AWS_BUCKET")
AWS_ENDPOINT = os.getenv("AWS_ENDPOINT")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_DEFAULT_REGION = os.getenv("AWS_DEFAULT_REGION", "auto")


s3_client = boto3.client(
    "s3",
    endpoint_url=AWS_ENDPOINT,
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=AWS_DEFAULT_REGION,
    )

# SUBIR IMAGEN

def subir_archivo(
    archivo,
    object_key: str,
    content_type: str,
):
    s3_client.upload_fileobj(
        archivo,
        AWS_BUCKET,
        object_key,
        ExtraArgs={
            "ContentType": content_type,
        },
    )

    return object_key

# GENERAR URL TEMPORAL

def generar_url_temporal(
    object_key: str,
    expiracion: int = 900,
):
    return s3_client.generate_presigned_url(
        "get_object",
        Params={
            "Bucket": AWS_BUCKET,
            "Key": object_key,
        },
        ExpiresIn=expiracion,
    )

# ELIMINAR UNA IMAGEN    

def eliminar_archivo(object_key: str):
    """
    Elimina un archivo del almacenamiento S3/R2.

    Args:
        object_key: Ruta del objeto dentro del bucket.

    Returns:
        True si la operación se completa correctamente.
    """
    if not AWS_BUCKET:
        raise ValueError("AWS_BUCKET no está configurado")

    if not object_key:
        raise ValueError("La clave del archivo está vacía")

    s3_client.delete_object(
        Bucket=AWS_BUCKET,
        Key=object_key,
    )

    return True