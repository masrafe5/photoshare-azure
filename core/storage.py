"""Azure Blob Storage integration for PhotoShare"""
import os
import uuid
from django.conf import settings


def upload_to_azure(file_obj):
    """Upload a file to Azure Blob Storage. Returns public URL or None."""
    if not settings.USE_AZURE_STORAGE or not settings.AZURE_STORAGE_CONNECTION_STRING:
        return None

    try:
        from azure.storage.blob import BlobServiceClient, ContentSettings
        client = BlobServiceClient.from_connection_string(settings.AZURE_STORAGE_CONNECTION_STRING)
        container_client = client.get_container_client(settings.AZURE_STORAGE_CONTAINER)

        ext = os.path.splitext(file_obj.name)[1].lower()
        blob_name = f"photos/{uuid.uuid4().hex}{ext}"

        content_type = 'image/jpeg'
        if ext in ['.png']:
            content_type = 'image/png'
        elif ext in ['.gif']:
            content_type = 'image/gif'
        elif ext in ['.webp']:
            content_type = 'image/webp'

        file_obj.seek(0)
        container_client.upload_blob(
            name=blob_name,
            data=file_obj,
            content_settings=ContentSettings(content_type=content_type),
            overwrite=True
        )

        account_name = client.account_name
        return f"https://{account_name}.blob.core.windows.net/{settings.AZURE_STORAGE_CONTAINER}/{blob_name}"

    except Exception as e:
        print(f"Azure upload failed: {e}")
        return None


def get_cosmos_client():
    """Get Azure CosmosDB client."""
    if not settings.COSMOS_ENDPOINT or not settings.COSMOS_KEY:
        return None
    try:
        from azure.cosmos import CosmosClient
        return CosmosClient(settings.COSMOS_ENDPOINT, credential=settings.COSMOS_KEY)
    except Exception as e:
        print(f"CosmosDB connection failed: {e}")
        return None


def log_event_to_cosmos(event_type, data):
    """Log analytics events to CosmosDB."""
    client = get_cosmos_client()
    if not client:
        return

    try:
        import uuid
        from datetime import datetime
        db = client.get_database_client(settings.COSMOS_DATABASE)
        container = db.get_container_client('events')
        container.create_item({
            'id': str(uuid.uuid4()),
            'type': event_type,
            'data': data,
            'timestamp': datetime.utcnow().isoformat(),
        })
    except Exception as e:
        print(f"CosmosDB log failed: {e}")
