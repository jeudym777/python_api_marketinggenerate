# Image Generator API 🎨

Backend profesional en Python con FastAPI para generar contenido publicitario con IA. Integra OpenAI para generar frases publicitarias y Freepik API para generar imágenes asociadas.

## 🎯 Objetivo

Sistema de generación de contenido publicitario que:
- Genera frases publicitarias variadas y efectivas usando OpenAI GPT-4
- Crea imágenes relacionadas para cada frase usando Freepik API
- Guarda metadata localmente para consulta posterior
- Expone API REST preparada para integración con n8n (HTTP Request)

## 🏗️ Arquitectura

```
┌─────────────────────────────────────────┐
│         FastAPI Application             │
│     (uvicorn - Puerto configurable)     │
└──────────────────┬──────────────────────┘
                   │
        ┌──────────┼──────────┐
        │          │          │
   ┌────▼────┐ ┌──▼─────┐ ┌─▼───────┐
   │ Health  │ │Generate│ │ Jobs    │
   │ Routers │ │Routers │ │Routers  │
   └─────────┘ └────────┘ └─────────┘
        │          │         │
        └──────────┼─────────┘
                   │
        ┌──────────▼──────────┐
        │GenerationService    │
        │(Orquestación)       │
        └──────────┬──────────┘
             │     │      │
      ┌──────┴─────┼──────┴────┐
      │            │           │
   ┌──▼──┐    ┌────▼────┐  ┌──▼────┐
   │Open │    │ Freepik │  │Storage│
   │AI   │    │ Service │  │Svc    │
   └─────┘    └─────────┘  └───────┘
```

### Separación de responsabilidades:
- **Routers**: Manejo HTTP, validación de requests
- **Services**: Lógica de negocio y orquestación
- **Schemas**: Validación de datos con Pydantic
- **Utils**: Helpers, logging, prompts, configuración
- **Storage**: Persistencia local de metadata

## 📋 Requisitos

- Python 3.11+
- pip o conda
- OpenAI API Key
- Freepik API Key

## 🚀 Inicio Rápido

### 1. Clonar/Descargar el proyecto

```bash
cd IMAGEN_GENERATOR
```

### 2. Crear virtualenv (opcional pero recomendado)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python -m venv venv
source venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

```bash
# Copiar archivo de ejemplo
cp .env.example .env

# Editar .env con tus credenciales
```

Edita `.env` con:
```env
OPENAI_API_KEY=sk-your-key-here
FREEPIK_API_KEY=your-freepik-key-here
APP_ENV=development
APP_HOST=0.0.0.0
APP_PORT=8000
LOG_LEVEL=INFO
STORAGE_DIR=./storage
```

### 5. Ejecutar la aplicación

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

O simplemente:
```bash
python app/main.py
```

### 6. Acceder a la API

- **Health Check**: http://localhost:8000/health
- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📡 Endpoints

### 1. Health Check

```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-04-16T10:30:00.000000",
  "version": "1.0.0"
}
```

### 2. Generar Batch

```http
POST /api/v1/batch/generate
```

**Request:**
```json
{
  "company_label": "Café Premium",
  "manual_text": "Café de especialidad de alta calidad",
  "brand_axes": ["emocional", "cercano", "moderno"],
  "num_phrases": 5,
  "image_options": {
    "aspect_ratio": "square_1_1",
    "style_instructions": "realista, limpio, publicitario"
  }
}
```

**Response:**
```json
{
  "success": true,
  "message": "Batch generado correctamente",
  "data": {
    "job_id": "uuid-xxxxx",
    "input": {
      "company_label": "Café Premium",
      "manual_text": "Café de especialidad...",
      "brand_axes": ["emocional", "cercano", "moderno"],
      "num_phrases": 5
    },
    "phrases": [
      {
        "phrase_id": "uuid-xxxxx",
        "text": "Vive la experiencia del café auténtico",
        "tone": "emocional",
        "objective": "awareness",
        "status": "generated"
      }
    ],
    "images": [
      {
        "image_id": "uuid-xxxxx",
        "phrase_id": "uuid-xxxxx",
        "prompt_used": "High-quality specialty coffee...",
        "provider": "freepik",
        "image_url": "https://...",
        "local_path": "jobs/uuid-xxxxx/images/uuid-xxxxx",
        "status": "generated"
      }
    ],
    "summary": {
      "total_phrases": 5,
      "total_images": 5,
      "status": "completed"
    }
  }
}
```

### 3. Obtener Job

```http
GET /api/v1/jobs/{job_id}
```

**Response:**
```json
{
  "success": true,
  "message": "Job recuperado exitosamente",
  "data": {
    "job_id": "uuid-xxxxx",
    "company_label": "Café Premium",
    "num_phrases": 5,
    "total_phrases": 5,
    "total_images": 5,
    "status": "completed",
    "created_at": "2024-04-16T10:30:00",
    "completed_at": "2024-04-16T10:35:00"
  }
}
```

### 4. Listar Jobs

```http
GET /api/v1/jobs?skip=0&limit=10
```

### 5. Resumen de Job

```http
GET /api/v1/jobs/{job_id}/summary
```

### 6. Estadísticas de Almacenamiento

```http
GET /api/v1/storage/stats
```

## 🔑 Variables de Entorno

```env
# Application
APP_ENV=development|production
APP_HOST=0.0.0.0
APP_PORT=8000
LOG_LEVEL=INFO|DEBUG|WARNING|ERROR

# API Keys
OPENAI_API_KEY=sk-...
FREEPIK_API_KEY=...

# OpenAI Configuration
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.7

# Storage
STORAGE_DIR=./storage

# Freepik
FREEPIK_API_URL=https://api.freepik.com/v1/
```

## 📁 Estructura del Proyecto

```
IMAGEN_GENERATOR/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app factory
│   ├── config.py              # Settings y configuración
│   ├── database.py            # SQLite initialization
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── health.py          # Health check endpoints
│   │   ├── generation.py      # Generation endpoints
│   │   └── jobs.py            # Job management endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   ├── openai_service.py     # OpenAI integration
│   │   ├── freepik_service.py    # Freepik integration
│   │   ├── storage_service.py    # File storage management
│   │   ├── job_service.py        # Job metadata queries
│   │   └── generation_service.py # Main orchestration
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── common.py          # Base schemas
│   │   ├── generation.py      # Generation schemas
│   │   └── job.py             # Job schemas
│   └── utils/
│       ├── __init__.py
│       ├── logger.py          # Logging configuration
│       ├── prompts.py         # AI prompts templates
│       └── helpers.py         # Common utilities
├── storage/                    # Local storage (created automatically)
│   └── jobs/
│       └── {job_id}/
│           ├── images/
│           └── metadata/
├── requirements.txt
├── .env.example
└── README.md
```

## 🔄 Flujo de Generación

1. **Cliente envía request** POST `/api/v1/batch/generate`
2. **GenerationService** crea job_id único
3. **OpenAIService** genera frases publicitarias
4. **Para cada frase**:
   - OpenAI genera prompt visual
   - FreepikService genera imagen
5. **StorageService** guarda metadata
6. **Respuesta** retorna completa con phrases, images, summary
7. **Cliente puede consultar** GET `/api/v1/jobs/{job_id}`

## 🔧 Configuración Recomendada para Producción

```env
APP_ENV=production
APP_HOST=0.0.0.0
APP_PORT=8000
LOG_LEVEL=WARNING
OPENAI_MODEL=gpt-4
OPENAI_TEMPERATURE=0.7
```

Ejecutar con gunicorn:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 app.main:app
```

## 🔗 Integración con n8n

La API está preparada para integración con n8n usando **HTTP Request nodes**:

### Ejemplo de Workflow en n8n:

```
1. [Trigger] - HTTP webhook o schedule
2. [HTTP Request] - POST /api/v1/batch/generate
3. [Function] - Procesar respuesta
4. [Save to Sheet] - Guardar en Google Sheets
5. [Send Email] - Notificar resultados
```

**URL base**: `http://tu-servidor:8000`

**Headers recomendados**:
```
Content-Type: application/json
```

## ⚠️ Manejo de Errores

La API retorna:

- **200 OK**: Operación exitosa
- **400 Bad Request**: Datos inválidos
- **404 Not Found**: Recurso no encontrado
- **500 Internal Server Error**: Error del servidor

Todos incluyen JSON con `success`, `message` y `details`.

## 📊 Logging

Los logs incluyen:
- Timestamp
- Nivel (INFO, WARNING, ERROR, DEBUG)
- Nombre del logger
- Mensaje

Configura el nivel en `.env` con `LOG_LEVEL`.

## 🚨 Troubleshooting

### "OPENAI_API_KEY not configured"
- Verifica que `.env` tenga `OPENAI_API_KEY=sk-...`
- Verifica que la API key sea válida

### "Freepik API error"
- Verifica `FREEPIK_API_KEY` en `.env`
- Checks Freepik API documentation para cambios

### Puerto 8000 en uso
```bash
# Cambiar puerto en .env
APP_PORT=8001
```

### Storage lleno
```bash
# Limpiar storage antiguo
rm -rf storage/jobs/{old_job_ids}

# Ver estadísticas
GET /api/v1/storage/stats
```

## 📚 Recursos Adicionales

- **FastAPI Docs**: https://fastapi.tiangolo.com/
- **OpenAI API**: https://platform.openai.com/docs/api-reference
- **Freepik API**: https://api.freepik.com/docs
- **n8n**: https://n8n.io/

## 📝 Licencia

MIT License - Libre para uso comercial y personal.

## 👨‍💻 Contribuciones

Las pull requests son bienvenidas. Para cambios importantes, abre un issue primero para discutir cambios propuestos.

---

**Última actualización**: Abril 2024
**Versión**: 1.0.0
