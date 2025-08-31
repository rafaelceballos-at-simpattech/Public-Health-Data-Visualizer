
# Script para subir solo archivos nuevos de la carpeta data a Azure Blob Storage
import os
import sys
import logging
from azure.storage.blob import BlobServiceClient
from azure.core.exceptions import ResourceNotFoundError
from dotenv import load_dotenv

# Configurar logging básico para tener una salida más informativa
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def main():
	"""Función principal para orquestar la subida de archivos a Azure Blob Storage."""
	# Cargar variables de entorno desde .env
	load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

	CONNECTION_STRING = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
	CONTAINER_NAME = os.getenv("AZURE_STORAGE_CONTAINER_NAME")
	DATA_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'data')

	# 1. Validate that critical environment variables exist
	if not CONNECTION_STRING or not CONTAINER_NAME:
		logging.error("Error: Environment variables AZURE_STORAGE_CONNECTION_STRING and AZURE_STORAGE_CONTAINER_NAME must be defined.")
		sys.exit(1)

	try:
		# 2. Conectar con Azure
		blob_service_client = BlobServiceClient.from_connection_string(CONNECTION_STRING)
		container_client = blob_service_client.get_container_client(CONTAINER_NAME)

		# 3. Get existing blobs, handling the case where the container does not exist
		logging.info(f"Getting existing blobs from container '{CONTAINER_NAME}'...")
		try:
			existing_blobs = {blob.name for blob in container_client.list_blobs()}
		except ResourceNotFoundError:
			logging.error(f"Error: The container '{CONTAINER_NAME}' does not exist.")
			sys.exit(1)

		# 4. Iterate and upload new files, handling the case where the folder does not exist
		if not os.path.isdir(DATA_FOLDER):
			logging.error(f"Error: Data directory '{DATA_FOLDER}' does not exist.")
			sys.exit(1)

		for filename in os.listdir(DATA_FOLDER):
			file_path = os.path.join(DATA_FOLDER, filename)
			if os.path.isfile(file_path):
				if filename not in existing_blobs:
					logging.info(f"Uploading: {filename}")
					try:
						with open(file_path, "rb") as data:
							# Use overwrite=False to avoid accidental overwrites
							container_client.upload_blob(name=filename, data=data, overwrite=False)
					except Exception as e:
						logging.error(f"Could not upload '{filename}'. Error: {e}")
				else:
					logging.info(f"Skipping '{filename}', already exists in the container.")
			else:
				logging.info(f"Skipping '{filename}', not a file.")

	except Exception as e:
		logging.error(f"An unexpected error occurred during execution: {e}")
		sys.exit(1)

	logging.info("Upload process finished.")

if __name__ == "__main__":
	main()
