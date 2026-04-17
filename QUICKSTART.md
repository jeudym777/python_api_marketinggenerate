# API de Generación de Contenido Publicitario con IA

Un backend profesional de FastAPI para generar frases publicitarias e imágenes usando OpenAI y Freepik API.

## 🚀 Inicio Rápido

### Windows
```bash
run.bat
```

### Linux/Mac
```bash
chmod +x run.sh
./run.sh
```

### Manual
```bash
python -m venv venv
source venv/bin/activate  # o: venv\Scripts\activate en Windows
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

## 📝 Configuración

1. Copia `.env.example` a `.env`
2. Agrega tus credenciales:
   - `OPENAI_API_KEY` - Tu API key de OpenAI
   - `FREEPIK_API_KEY` - Tu API key de Freepik

## 📖 Ver la documentación completa

Lee [README.md](README.md) para una guía detallada, endpoints, ejemplos y arquitectura.

## 🔗 Links rápidos

- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Health: http://localhost:8000/health

---
Ver README.md para más detalles.
