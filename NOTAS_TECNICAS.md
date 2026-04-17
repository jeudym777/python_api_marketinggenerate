"""
Notas Importantes sobre Integración con APIs Externas

Este archivo documenta consideraciones importantes y limitaciones
para la integración con OpenAI y Freepik API.
"""

# ============================================================================
# FREEPIK API - CONSIDERACIONES IMPORTANTES
# ============================================================================

"""
ESTRUCTURA DEL PAYLOAD:

Según la documentación oficial de Freepik API, el payload puede variar.
Actualmente, el código en freepik_service.py asume esta estructura:

POST /images
{
    "prompt": "descripción de la imagen",
    "size": "1024x1024",
    "num_images": 1
}

RESPONSE ESPERADO:
{
    "id": "image-id-del-servidor",
    "image_url": "https://cdn.freepik.com/...",
    ...
}

POSIBLES AJUSTES NECESARIOS:
1. Los endpoints pueden cambiar en versiones futuras
2. El header "X-Freepik-API-Key" podría cambiar
3. La estructura de respuesta podría variar

SI FREEPIK CAMBIA:
- Actualiza el endpoint URL en config.py: FREEPIK_API_URL
- Actualiza el nombre del header en freepik_service.py
- Verifica la estructura de respuesta e imagen_url
- Agrega logs para debuggear la respuesta raw
"""

# ============================================================================
# OPENAI API - CONFIGURACIÓN
# ============================================================================

"""
CONSIDERACIONES:

1. El modelo gpt-4 es más costoso que gpt-3.5-turbo
   Para desarrollo, considera cambiar a gpt-3.5-turbo en .env

2. Temperature = 0.7 (por defecto) genera respuestas creativas
   Rango: 0 (determinístico) a 1 (muy aleatorio)

3. Max tokens:
   - Generación de frases: 2000 tokens
   - Generación de prompts visuales: 500 tokens
   
4. Rate limits:
   - OpenAI tiene rate limits según tu plan
   - Para desarrollo usa límites bajos
   - Para producción, implementa retry logic

5. Costos aproximados (variables según plan):
   - gpt-4: ~$0.03 / 1K tokens
   - gpt-3.5-turbo: ~$0.0005 / 1K tokens
"""

# ============================================================================
# STORAGE - ESTRUCTURA DE CARPETAS
# ============================================================================

"""
El almacenamiento se organiza así:

storage/
└── jobs/
    └── {job_id}/
        ├── metadata/
        │   ├── job_metadata.json      # Metadata del job completo
        │   ├── phrases.json           # Lista de frases generadas
        │   └── images.json            # Metadata de imágenes
        └── images/
            ├── {image_id}.json        # Metadata de cada imagen
            └── (en futuro: imágenes descargadas)

IMPORTANTE:
- Los archivos JSON no incluyen las imágenes binarias
- Las imágenes se quedan on Freepik CDN (URLs remotas)
- Para descargar imágenes localmente, implementar futuro

LIMPIAR STORAGE:
shutil.rmtree(f"storage/jobs/{old_job_id}")
"""

# ============================================================================
# LOGING - DEBUG Y TROUBLESHOOTING
# ============================================================================

"""
NIVELES DE LOG (de menor a mayor información):

1. ERROR: Solo errores críticos
2. WARNING: Errores y advertencias
3. INFO: Errores, warnings e información general (RECOMENDADO)
4. DEBUG: Todo lo anterior + detalles técnicos

CAMBIAR EN .env:
LOG_LEVEL=DEBUG

BUSCAR LOGS EN EL CÓDIGO:
- logger.error() - Errores
- logger.warning() - Advertencias
- logger.info() - Información general
- logger.debug() - Debug detallado

ARCHIVOS SIN LOGS PERSISTENTES:
Por ahora, logs solo van a STDOUT/STDERR
Para guardar en archivo, agregar:
    logging.FileHandler("app.log")
"""

# ============================================================================
# ASYNC/AWAIT - CONSIDERACIONES
# ============================================================================

"""
FreepikService usa httpx.AsyncClient (async/await)
GenerationService es async pero se ejecuta en sync context

POSIBLES MEJORAS FUTURAS:
1. Hacer laGenerationService completamente async
2. Agregar job queue (Celery + Redis)
3. Implementar WebSockets para actualizaciones en tiempo real

LIMITACIONES ACTUALES:
- No hay soporte para cancelar operaciones en progreso
- No hay timeouts configurables por request
- El client httpx se cierra de forma incompleta en __del__
"""

# ============================================================================
# VALIDACIÓN CON PYDANTIC
# ============================================================================

"""
Todos los datos se validan usando Pydantic schemas.

BENEFICIOS:
- Type safety automática
- Validación de datos de entrada
- Documentación automática en /docs
- Serialización a JSON automática

AGREGAR VALIDACIÓN PERSONALIZADA:
en schemas/generation.py:

    from pydantic import field_validator
    
    @field_validator('num_phrases')
    @classmethod
    def validate_num_phrases(cls, v):
        if v > 20:
            raise ValueError('Máximo 20 frases')
        return v
"""

# ============================================================================
# INTEGRACIÓN CON n8n
# ============================================================================

"""
PREPARACIÓN ACTUAL:
✅ API REST sin autenticación (cambiar para producción)
✅ JSON responses consistentes
✅ Job IDs para tracking
✅ Almacenamiento local
✅ Endpoints de consulta

PARA USAR EN n8n:
1. Crear HTTP Request node
2. URL: POST http://tu-servidor:8000/api/v1/batch/generate
3. Body: JSON con company_label, num_phrases, brand_axes
4. Extraer job_id de respuesta
5. Usar GET /api/v1/jobs/{job_id} para obtener resultados

SEGURIDAD PARA PRODUCCIÓN:
- Agregar API key authentication
- Implementar CORS más restrictivo
- Rate limiting
- HTTPS
- Validar tamaños de request
"""

# ============================================================================
# PERFORMANCE & ESCALABILIDAD
# ============================================================================

"""
CUELLO DE BOTELLA ACTUAL:
1. OpenAI API - Llamadas secuenciales a OpenAI
2. Freepik API - Una imagen por frase secuencialmente

MEJORAS FUTURAS:
1. Batch processing de frases
2. Parallel image generation (asyncio.gather)
3. Caching de resultados similares
4. Job queue para operaciones largas
5. Database persistence (PostgreSQL)
6. Webhook notifications

LÍMITES ACTUALES:
- max 20 frases por request (configurable)
- Timeout de 60 segundos para Freepik
- Sin límite de requests (AGREGAR PARA PRODUCCIÓN)
"""

# ============================================================================
# ERRORES COMUNES
# ============================================================================

"""
1. "ModuleNotFoundError: No module named 'openai'"
   → pip install -r requirements.txt

2. "OPENAI_API_KEY not found"
   → Verificar .env existe y tiene OPENAI_API_KEY=sk-...

3. "asyncio.CancelledError" en Freepik
   → Aumentar timeout o revisar conectividad

4. "JSON parsing error"
   → OpenAI retornó respuesta en formato inesperado
   → Ver logs en DEBUG mode

5. Puerto 8000 en uso
   → Cambiar APP_PORT en .env o: 
      lsof -i :8000  # ver qué usa el puerto
      kill -9 <PID>  # matar proceso
"""

# ============================================================================
# TESTING MANUAL
# ============================================================================

"""
REQUESTS BASICOS PARA PROBAR:

1. Health Check:
   curl http://localhost:8000/health

2. Generar batch mínimo:
   curl -X POST http://localhost:8000/api/v1/batch/generate \
     -H "Content-Type: application/json" \
     -d '{"company_label":"Test","num_phrases":1}'

3. Listar jobs:
   curl http://localhost:8000/api/v1/jobs

4. Obtener job específico (reemplazar {job_id}):
   curl http://localhost:8000/api/v1/jobs/{job_id}

VER LOGS COMPLETOS:
- Cambiar LOG_LEVEL=DEBUG en .env
- Ver output en stderr/stdout
"""

# ============================================================================
# PRÓXIMOS PASOS RECOMENDADOS
# ============================================================================

"""
FASE 1 - Desarrollo (ACTUAL):
✅ Backend funcional sin autenticación
✅ Almacenamiento local
✅ Logging básico
✅ Endpoints REST funcionales

FASE 2 - Producción Ready:
□ Agregar autenticación API key
□ HTTPS/SSL
□ Rate limiting
□ Database persistente
□ Error recovery
□ Monitoring

FASE 3 - Escalabilidad:
□ Job queue (Celery + Redis)
□ Parallel processing
□ Webhooks para n8n
□ Caching
□ Descarga local de imágenes

FASE 4 - Optimización:
□ CDN para imágenes
□ Analytics
□ A/B testing de prompts
□ Machine learning para mejoras
"""

# ============================================================================
# REFERENCIAS IMPORTANTES
# ============================================================================

"""
- OpenAI API: https://platform.openai.com/docs/api-reference/chat/create
- Freepik API: https://api.freepik.com/docs
- FastAPI: https://fastapi.tiangolo.com/
- Pydantic: https://docs.pydantic.dev/latest/
- httpx: https://www.python-httpx.org/
- n8n: https://n8n.io/
- Python async: https://docs.python.org/3/library/asyncio.html
"""
