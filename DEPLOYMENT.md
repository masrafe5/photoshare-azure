# PhotoShare — Azure Deployment Guide

## Architecture Overview

```
Azure Web App (Django/Gunicorn)
├── Azure CosmosDB → Event analytics & scalable data
├── Azure Blob Storage → Photo file storage
├── WhiteNoise → Static file serving
└── SQLite (dev) / Azure DB for PostgreSQL (prod)
```

## Quick Local Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run migrations
python manage.py migrate

# 3. Seed demo users
python manage.py seed_data

# 4. Start server
python manage.py runserver
```

**Demo Credentials:**
| Role     | Username      | Password    |
|----------|---------------|-------------|
| Admin    | admin         | admin123    |
| Creator  | alice_photos  | creator123  |
| Creator  | bob_lens      | creator123  |
| Viewer   | viewer1       | viewer123   |

## Azure Deployment Steps

### 1. Create Azure Resources

```bash
# Resource Group
az group create --name photoshare-rg --location uksouth

# App Service Plan (Free tier)
az appservice plan create \
  --name photoshare-plan \
  --resource-group photoshare-rg \
  --sku B1 --is-linux

# Web App (Python 3.12)
az webapp create \
  --name your-photoshare-app \
  --resource-group photoshare-rg \
  --plan photoshare-plan \
  --runtime "PYTHON|3.12"

# CosmosDB Account (free tier)
az cosmosdb create \
  --name photoshare-cosmos \
  --resource-group photoshare-rg \
  --kind GlobalDocumentDB \
  --enable-free-tier true

# CosmosDB Database
az cosmosdb sql database create \
  --account-name photoshare-cosmos \
  --resource-group photoshare-rg \
  --name photoshare

# Blob Storage Account
az storage account create \
  --name photosharestorage \
  --resource-group photoshare-rg \
  --sku Standard_LRS

# Create blob container
az storage container create \
  --name photos \
  --account-name photosharestorage \
  --public-access blob
```

### 2. Configure App Settings

```bash
# Get your keys
COSMOS_KEY=$(az cosmosdb keys list \
  --name photoshare-cosmos \
  --resource-group photoshare-rg \
  --query primaryMasterKey -o tsv)

STORAGE_CONN=$(az storage account show-connection-string \
  --name photosharestorage \
  --resource-group photoshare-rg -o tsv)

# Set environment variables on Web App
az webapp config appsettings set \
  --name your-photoshare-app \
  --resource-group photoshare-rg \
  --settings \
    SECRET_KEY="$(python -c 'import secrets; print(secrets.token_urlsafe(50))')" \
    DEBUG=False \
    ALLOWED_HOSTS="your-photoshare-app.azurewebsites.net" \
    COSMOS_ENDPOINT="https://photoshare-cosmos.documents.azure.com:443/" \
    COSMOS_KEY="$COSMOS_KEY" \
    COSMOS_DATABASE="photoshare" \
    AZURE_STORAGE_CONNECTION_STRING="$STORAGE_CONN" \
    AZURE_STORAGE_CONTAINER="photos" \
    USE_AZURE_STORAGE="True"
```

### 3. Deploy Code

```bash
# Configure deployment
az webapp config set \
  --name your-photoshare-app \
  --resource-group photoshare-rg \
  --startup-file "startup.sh"

# Deploy via ZIP
zip -r deploy.zip . -x "*.git*" -x "__pycache__/*" -x "*.pyc" -x "media/*"

az webapp deployment source config-zip \
  --name your-photoshare-app \
  --resource-group photoshare-rg \
  --src deploy.zip
```

### 4. Post-Deployment Setup

```bash
# SSH into the app or run via Kudu console:
python manage.py migrate
python manage.py collectstatic --no-input
python manage.py create_creator admin_user admin@yoursite.com SecurePass123!
python manage.py createsuperuser
```

## URL Structure

| URL | Description |
|-----|-------------|
| `/` | Landing page (public) |
| `/login/` | Login (all users) |
| `/register/` | Consumer self-registration |
| `/creator/` | Creator upload dashboard |
| `/consumer/` | Consumer discovery feed |
| `/photo/<id>/` | Photo detail page |
| `/search/` | Search endpoint |
| `/admin/` | Admin panel |
| `/api/photos/` | REST: List photos |
| `/api/photos/<id>/` | REST: Photo detail |
| `/api/search/?q=...` | REST: Search |
| `/api/stats/` | REST: Platform stats |

## Scalability Features

- **Static files**: WhiteNoise with compression & caching
- **Media files**: Azure Blob Storage (CDN-ready)
- **Caching**: Local memory cache (upgrade to Redis for production)
- **Database**: SQLite for dev, swap DATABASES in settings for CosmosDB/PostgreSQL
- **Analytics**: CosmosDB event logging via `log_event_to_cosmos()`

## Creating Creator Accounts (Admin Only)

Creator accounts cannot be self-registered. Use one of:

1. **Management command**: `python manage.py create_creator username email password`
2. **Admin panel**: `/admin/` → Users → Add User → set Role = Creator
3. **Django shell**: 
   ```python
   from core.models import User
   User.objects.create_user('creator1', 'c@example.com', 'pass', role='creator')
   ```
