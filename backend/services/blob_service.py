from azure.storage.blob import (
    BlobServiceClient,
    generate_blob_sas,
    BlobSasPermissions
)
from dotenv import load_dotenv
import os
import uuid
from datetime import datetime, timedelta

load_dotenv()

connection_string = os.getenv("AZURE_STORAGE_CONNECTION_STRING")
container_name = os.getenv("CONTAINER_NAME")

blob_service_client = BlobServiceClient.from_connection_string(
    connection_string
)

container_client = blob_service_client.get_container_client(container_name)


def upload_image(file):
    extension = file.filename.split(".")[-1]
    blob_name = f"{uuid.uuid4()}.{extension}"

    blob_client = container_client.get_blob_client(blob_name)

    blob_client.upload_blob(file.file, overwrite=True)

    account_name = blob_service_client.account_name
    account_key = blob_service_client.credential.account_key

    sas_token = generate_blob_sas(
        account_name=account_name,
        container_name=container_name,
        blob_name=blob_name,
        account_key=account_key,
        permission=BlobSasPermissions(read=True),
        expiry=datetime.utcnow() + timedelta(hours=1),
    )

    return f"{blob_client.url}?{sas_token}"