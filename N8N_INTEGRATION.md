# Guía de Integración con n8n

Esta guía te muestra cómo conectar este backend con n8n para automatizar la generación de contenido publicitario.

## 📋 Tabla de Contenidos

1. [Flujo Básico](#flujo-básico)
2. [Configuración en n8n](#configuración-en-n8n)
3. [Ejemplos de Workflows](#ejemplos-de-workflows)
4. [Mapeo de Variables](#mapeo-de-variables)
5. [Troubleshooting](#troubleshooting)

## Flujo Básico

```
┌─────────────────────────────────────────────────────────────────┐
│                           n8n Workflow                          │
└─────────────────────────────────────────────────────────────────┘
                                │
                                │
                    ┌───────────▼──────────────┐
                    │  1. HTTP Request POST   │
                    │ /api/v1/batch/generate  │
                    └───────────┬──────────────┘
                                │
                    ┌───────────▼──────────────┐
                    │  2. Extraer job_id      │
                    │  de respuesta            │
                    └───────────┬──────────────┘
                                │
                    ┌───────────▼──────────────┐
                    │  3. Guardar job_id en   │
                    │  variable de flujo      │
                    └───────────┬──────────────┘
                                │
                    ┌───────────▼──────────────┐
                    │  4. (Opcional) Esperar  │
                    │  segundos para procesar │
                    └───────────┬──────────────┘
                                │
                    ┌───────────▼──────────────┐
                    │  5. HTTP Request GET    │
                    │  /api/v1/jobs/{job_id}  │
                    └───────────┬──────────────┘
                                │
                    ┌───────────▼──────────────┐
                    │  6. Procesar datos      │
                    │  (frases e imágenes)    │
                    └───────────┬──────────────┘
                                │
                    ┌───────────▼──────────────┐
                    │  7. Guardar a destino   │
                    │  (Sheet, DB, Email)     │
                    └───────────┴──────────────┘
```

## Configuración en n8n

### Paso 1: Crear HTTP Request Node (Generar)

**Tipo**: HTTP Request  
**Nombre**: "Generar batch de frases e imágenes"  
**URL**: `http://localhost:8000/api/v1/batch/generate`  
**Método**: POST  
**Headers**:
```
Content-Type: application/json
```

**Body** (modo JSON):
```json
{
  "company_label": "{{ $node.Trigger.json.company }}",
  "num_phrases": "{{ $node.Trigger.json.num_phrases }}",
  "manual_text": "{{ $node.Trigger.json.description }}",
  "brand_axes": ["{{ $node.Trigger.json.axis1 }}", "{{ $node.Trigger.json.axis2 }}"],
  "image_options": {
    "aspect_ratio": "square_1_1",
    "style_instructions": "realista, limpio, publicitario"
  }
}
```

**Response Format**: Auto (JSON)

### Paso 2: Crear HTTP Request Node (Obtener)

**Tipo**: HTTP Request  
**Nombre**: "Obtener resultados del job"  
**URL**: `http://localhost:8000/api/v1/jobs/{{ $node["Generar batch de frases e imágenes"].json.data.job_id }}`  
**Método**: GET

**Response Format**: Auto (JSON)

### Paso 3: Crear Function Node (Procesar)

**Código**:
```javascript
// Extraer datos del job
const jobData = $input.all()[0].json;
const phrases = jobData.data.phrases;
const images = jobData.data.images;

// Crear array con pares frase-imagen
const results = phrases.map((phrase, index) => {
  const image = images[index] || {};
  return {
    phrase: phrase.text,
    tone: phrase.tone,
    objective: phrase.objective,
    image_url: image.image_url,
    prompt_used: image.prompt_used,
    provider: image.provider,
    phrase_id: phrase.phrase_id,
    image_id: image.image_id
  };
});

return results;
```

### Paso 4: Guardar a Google Sheets

Conectar Function Node a Google Sheets Append node:
- **Sheet**: Tu hoja
- **Values**: 
  - Column A: `{{ $node.Process.json.phrase }}`
  - Column B: `{{ $node.Process.json.tone }}`
  - Column C: `{{ $node.Process.json.objective }}`
  - Column D: `{{ $node.Process.json.image_url }}`

### Paso 5: Enviar Notificación (Opcional)

Conectar a Slack, Email o cualquier otro servicio:
```
Se generaron {{ $sum(1) }} frases publicitarias con imágenes
Job ID: {{ $node["Generar batch de frases e imágenes"].json.data.job_id }}
```

## Ejemplos de Workflows

### Ejemplo 1: Generar y Guardar en Sheets

```
Webhook Trigger
    ↓
HTTP Request (POST /api/v1/batch/generate)
    ↓
Wait (5 segundos)
    ↓
HTTP Request (GET /api/v1/jobs/{job_id})
    ↓
Function (Procesar respuesta)
    ↓
Google Sheets Append
    ↓
Slack Notify
```

### Ejemplo 2: Generar desde Formulario

```
Form Trigger
    ↓
HTTP Request (POST /api/v1/batch/generate)
    ↓
HTTP Request (GET /api/v1/jobs/{job_id})
    ↓
Send Email a usuario
    (con attachment: screenshots de imágenes)
```

### Ejemplo 3: Batch Processing

```
Database Query (obtener empresas)
    ↓
Loop (para cada empresa)
    ├── HTTP Request (POST /api/v1/batch/generate)
    ├── HTTP Request (GET /api/v1/jobs/{job_id})
    └── Google Sheets Append
    ↓
Resumen enviado por email
```

## Mapeo de Variables

### De Trigger a Batch Generate

```
Datos disponibles en n8n         Mapeo a nuestro API
─────────────────────────────────────────────────────
$node.Trigger.json.company        → company_label
$node.Trigger.json.description    → manual_text
$node.Trigger.json.axes           → brand_axes []
$node.Trigger.json.num_phrases    → num_phrases
$node.Trigger.json.style          → image_options.style_instructions
```

### De Response a Variables

```
Ruta JSON en respuesta           Variable n8n
───────────────────────────────────────────────────
.data.job_id                     → $node[...].json.data.job_id
.data.phrases[]                  → Iterable para loops
.data.images[]                   → Iterable para loops
.data.phrases[0].text           → Primera frase
.data.images[0].image_url       → Primera imagen URL
.data.summary.total_phrases     → Contador total
```

## Expresiones Útiles en n8n

### Obtener job_id de response

```
{{ $node["Generar batch"].json.data.job_id }}
```

### Iterar sobre frases

```
{{ $node["Obtener resultados"].json.data.phrases.map(p => p.text).join("; ") }}
```

### Contar imágenes generadas

```
{{ $node["Obtener resultados"].json.data.summary.total_images }}
```

### Crear URLs de imágenes para embed

```
{{ $node["Obtener resultados"].json.data.images.map(img => ({
  url: img.image_url,
  text: img.phrase_id
})) }}
```

## Configuración de Errores

### Reintentos Automáticos

En HTTP Request node, habilitar reintentos:
- **Retry on Network Error**: ON
- **Retries**: 3
- **Delay Between Retries**: 1000ms

### Error Handling

Agregar nodo Switch después de HTTP Request:
```
if success == true
  ↓ Continuar flujo
else
  ↓ Slack notification con error
  ↓ Log error
```

## Seguridad

### Para Producción

1. **Agregar Autenticación API Key a nuestro backend**:

En `app/routers/generation.py`:
```python
from fastapi import Header, HTTPException

async def generate_batch(
    request: GenerationRequest,
    x_api_key: str = Header(None)
):
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401)
    # continuar...
```

2. **En n8n, agregar header**:
```
X-API-Key: {{ env.API_KEY }}
```

3. **Usar variable de entorno en n8n para API key**

### HTTPS

- Cambiar URLs a `https://`
- Obtener certificado SSL
- Configurar en servidor

## Rate Limiting

Si necesitas limitar requests desde n8n:

1. Agregar middleware a FastAPI:
```python
from slowapi import Limiter

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/v1/batch/generate")
@limiter.limit("10/minute")  # 10 requests por minuto
```

2. En n8n, agregar delays entre request:
```
Wait 1 segundos entre requests
```

## Troubleshooting

### Error 500 en n8n

**Check**:
- ¿Backend está corriendo?
- ¿API keys son válidas?
- Ver logs del backend

### Job ID es null

**Solución**:
- Response no llegó correctamente
- Cambiar a modo DEBUG en backend LOG_LEVEL=DEBUG
- Verificar respuesta completa

### Imágenes no aparecen

**Razones**:
- Freepik retornó error silencioso
- image_url es null
- Ver respuesta completa en Function node

### Timeout

**Solución**:
- Aumentar timeout en HTTP Request: Timeout = 30
- Agregar Wait 5 segundos entre requests

### Rate limit de OpenAI

**Solución**:
- Reducir num_phrases
- Agregar delays entre workflows
- Cambiar a gpt-3.5-turbo (más barato)

## Monitoreo

### Loguear todas las generaciones

Agregar Google Sheets node al final:
- Timestamp: NOW()
- Company: `{{ $node.Trigger.json.company }}`
- Job ID: `{{ $node["Generate"].json.data.job_id }}`
- Status: `{{ $node["Get Results"].json.data.summary.status }}`
- Phrases Count: `{{ $node["Get Results"].json.data.summary.total_phrases }}`

### Dashboard en n8n

Usar Airtable o Sheet como dashboard:
- Filtrar por fecha
- Ver estadísticas
- Monitorear errores

---

**Última actualización**: Abril 2024  
**Versión**: 1.0.0

Para más ayuda, revisa [README.md](README.md) y [NOTAS_TECNICAS.md](NOTAS_TECNICAS.md)
