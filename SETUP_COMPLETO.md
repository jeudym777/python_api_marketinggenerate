# 🎨 Generador de Contenido Publicitario - Guía de Configuración Completa

Guía paso a paso para ejecutar la aplicación completa (Backend + Frontend).

## 📋 Requisitos Previos

- Python 3.10+
- Node.js 16+ y npm
- Git (opcional)
- Conexión a internet

## 🚀 Setup Rápido

### Backend (FastAPI + Python)

Ya está configurado. Solo necesitas asegurar que está corriendo:

```bash
# Terminal 1 - Desde la raíz del proyecto
cd c:\Users\jeudy\Documents\PYTHON_PROYECTS\IMAGEN_GENERATOR
python run.bat
# o
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend estará disponible en: **http://localhost:8000**
- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Frontend (React + TypeScript)

```bash
# Terminal 2 - Desde la carpeta frontend
cd c:\Users\jeudy\Documents\PYTHON_PROYECTS\IMAGEN_GENERATOR\frontend
npm install
npm run dev
```

Frontend estará disponible en: **http://localhost:5173**

## 📁 Estructura del Proyecto

```
IMAGEN_GENERATOR/
├── app/                          # Backend FastAPI
│   ├── __init__.py
│   ├── main.py                   # Punto de entrada
│   ├── config.py                 # Configuración
│   ├── database.py               # Base de datos
│   ├── routers/
│   │   ├── generation.py         # Endpoint: POST /batch/generate
│   │   ├── approval.py           # Endpoints: POST /approve/manual, /approve/ai
│   │   ├── regeneration.py       # Endpoint: POST /images/regenerate
│   │   ├── health.py             # Endpoint: GET /health
│   │   └── jobs.py               # Endpoints: GET /jobs, /jobs/{id}
│   ├── services/
│   │   ├── generation_service.py
│   │   ├── openai_service.py
│   │   ├── freepik_service.py
│   │   ├── storage_service.py
│   │   └── job_service.py
│   ├── schemas/
│   ├── utils/
│   └── storage/                  # Almacenamiento local de imágenes y datos
├── frontend/                      # Frontend React
│   ├── src/
│   │   ├── components/           # Componentes React reutilizables
│   │   ├── pages/                # Páginas
│   │   ├── services/             # Servicios API
│   │   ├── types/                # Tipos TypeScript
│   │   ├── styles/               # Estilos CSS
│   │   ├── App.tsx               # Componente raíz
│   │   └── main.tsx              # Entry point
│   ├── package.json
│   ├── vite.config.ts
│   ├── tsconfig.json
│   └── README.md
├── .env                          # Variables de entorno ✓ Ya configurado
├── requirements.txt              # Dependencias Python
├── ui.html                       # UI anterior (HTML puro)
└── README.md
```

## 🔐 Variables de Entorno

Tu `.env` ya está configurado con:

```
OPENAI_API_KEY=sk-proj-...
FREEPIK_API_KEY=FPSX...
```

**⚠️ IMPORTANTE:** No subas `.env` a Git. Ya está en `.gitignore`.

## 🔄 Flujo de la Aplicación

### 1. Generación de Contenido

```
Usuario relena formulario
        ↓
Frontend: POST /api/v1/batch/generate
        ↓
Backend: 
  · OpenAI genera 3-20 frases
  · Para cada frase:
    - OpenAI genera prompt visual
    - Freepik genera imagen
  · Guarda todo en storage/jobs/{job_id}/
        ↓
Respuesta JSON con frases e imágenes
        ↓
Frontend muestra grid con cards
```

### 2. Aprobación Manual

```
Usuario hace clic "Aprobar Manual"
        ↓
Frontend: POST /api/v1/approve/manual
        ↓
Backend: Registra aprobación (futura: save to DB)
        ↓
Frontend: Actualiza estado de card a "approved_manual"
```

### 3. Aprobación con IA

```
Usuario hace clic "Aprobar IA"
        ↓
Frontend: POST /api/v1/approve/ai
  payload: {
    job_id,
    phrase_id,
    image_id,
    phrase_text,
    client_context
  }
        ↓
Backend:
  · OpenAI evalúa coherencia imagen-frase
  · Devuelve: approved (bool), score (%), reasons (list)
        ↓
Frontend: Muestra modal con resultado
  · Si aprobada → estado "approved_ai"
  · Si rechazada → estado "rejected_ai" + opción "Regenerar"
```

### 4. Regeneración de Imágenes

```
Usuario hace clic "Regenerar"
        ↓
Frontend: POST /api/v1/images/regenerate
  payload: {
    job_id,
    phrase_id,
    image_id,
    phrase_text,
    client_context,
    rejection_reasons: ["reason1", "reason2"]
  }
        ↓
Backend:
  · Crea prompt visual mejorado (incorpora razones de rechazo)
  · Freepik genera nueva imagen
  · Devuelve nueva imagen
        ↓
Frontend: Reemplaza imagen en card, estado → "regenerated"
```

## 📊 Endpoints Backend

| Método | Endpoint | Descripción | Status |
|--------|----------|-------------|--------|
| GET | `/health` | Health check | ✓ Existente |
| POST | `/api/v1/batch/generate` | Generar frases e imágenes | ✓ Existente |
| GET | `/api/v1/jobs` | Listar jobs | ✓ Existente |
| GET | `/api/v1/jobs/{job_id}` | Obtener detalles de job | ✓ Existente |
| POST | `/api/v1/approve/manual` | Aprobación manual | ✓ NUEVO |
| POST | `/api/v1/approve/ai` | Aprobación con IA | ✓ NUEVO |
| POST | `/api/v1/images/regenerate` | Regenerar imagen | ✓ NUEVO |

## 💻 Frontend - Componentes Principales

```
GeneratorPage (Página Principal)
├── GenerationForm           # Formulario de input
└── ResultsGrid             # Grid de resultados
    └── PhraseImageCard[]   # (Uno por frase)
        ├── StatusBadge
        ├── Botones de acción
        └── ApprovalModal
```

## 📦 Estados de Imagen

```
generated              → Recién generada (botones: Manual | IA | Rechazar)
approved_manual        → ✓ Aprobada por usuario
approved_ai            → ✓✓ Aprobada por IA
rejected_manual        → ✗ Rechazada por usuario (botón: Regenerar)
rejected_ai            → ⚠ No aprobada por IA (botón: Regenerar)
regenerated            → ↻ Regenerada
loading_approval       → ⏳ Evaluando...
loading_regeneration   → ⏳ Regenerando...
error                  → ❌ Error en proceso
```

## 🧪 Pruebas Manuales

### Caso 1: Generación exitosa

1. Abre http://localhost:5173
2. Modifica empresa, frases, contexto (opcional)
3. Haz clic "Generar Frases e Imágenes"
4. Espera 30-60 segundos
5. Verás grid con frases e imágenes

### Caso 2: Aprobación manual

1. En una card, haz clic "✓ Aprobar Manual"
2. Verás la card con borde verde
3. Estado: "Aprobado Manual"

### Caso 3: Aprobación IA

1. En una card, haz clic "🤖 Aprobar IA"
2. Espera evaluación (10-15 segundos)
3. Se abre modal con resultado
4. Si rechaza, opción "↻ Regenerar"

### Caso 4: Regeneración

1. Desde modal de rechazo, haz clic "↻ Regenerar"
2. O desde card rechazada, haz clic "↻ Regenerar imagen"
3. Espera nueva generación (15-30 segundos)
4. Imagen se reemplaza, estado: "Regenerated"

## 🐛 Troubleshooting

### Frontend no conecta con backend

```
Error: Failed to fetch (o CORS error)
```

**Solución:**
- Verifica backend está corriendo en puerto 8000
- Abre http://localhost:8000/health
- Si no funciona, reinicia backend

### OpenAI API error (401)

```
Error: OpenAI authentication failed
```

**Solución:**
- Verifica OPENAI_API_KEY en .env
- La clave debe comenzar con `sk-proj-`
- Cópiala exactamente del OpenAI dashboard

### Freepik API error (405)

```
Freepik API HTTP error: 405
```

**Solución:**
- Verifica FREEPIK_API_KEY en .env
- La clave debe ser válida
- Comprueba cuota de API no agotada

### Imágenes no cargan

```
Error cargando imagen (placeholder)
```

**Solución:**
- Verifica que storage/jobs/{job_id}/ existe
- Las imágenes deben estar en storage/
- Comprueba URLs en JSON response

## 🚢 Despliegue a Producción

### Frontend

```bash
cd frontend
npm run build  # Genera dist/
# Subir dist/ a servidor web (Vercel, Netlify, etc)
```

### Backend

```bash
# Usar gunicorn + uvicorn
pip install gunicorn

gunicorn app.main:app \
  --worker-class uvicorn.workers.UvicornWorker \
  --workers 4 \
  --bind 0.0.0.0:8000
```

## 📚 Próximas Mejoras

- [ ] Base de datos persistente (en lugar de JSON)
- [ ] Exportar a PDF/DOCX
- [ ] Historial de generaciones
- [ ] Edición inline de frases
- [ ] Presets de brand axes
- [ ] Dark mode
- [ ] Soporte multiidioma
- [ ] Webhooks para integración n8n
- [ ] Sistema de permisos/usuarios
- [ ] Marketplace de templates

## 📞 Soporte

- Backend issues → Revisar logs en terminal
- Frontend issues → Abrir DevTools (F12) y revisar consola
- API issues → Probar endpoints en http://localhost:8000/docs

## 🎯 Resumén Rápido

**Backend está:** ✓ Corriendo en puerto 8000
**Frontend creado:** ✓ React + TypeScript + Tailwind
**Endpoints nuevos:** ✓ approval + regeneration
**UI:** ✓ Componentes modulares y reutilizables

**Listo para:** 
- ✓ Probar generación completa
- ✓ Integrar con n8n
- ✓ Agregar más funcionalidades
- ✓ Deployar a producción
