# Frontend - Generador de Contenido Publicitario

Interfaz React moderna para generar, evaluar y gestionar contenido publicitario con IA.

## Características

- ✓ Generación de frases publicitarias con OpenAI
- ✓ Generación de imágenes con Freepik
- ✓ Evaluación de imágenes con IA
- ✓ Aprobación manual o automática
- ✓ Regeneración de imágenes rechazadas
- ✓ Interfaz moderna y responsiva
- ✓ Manejo de estados granular por card
- ✓ TypeScript para type safety

## Setup

### Requisitos

- Node.js 16+
- npm o yarn
- Backend FastAPI corriendo en `http://localhost:8000`

### Instalación

```bash
cd frontend
npm install
```

### Desarrollo

```bash
npm run dev
```

Abre `http://localhost:5173` en tu navegador.

### Build para producción

```bash
npm run build
```

### Type Checking

```bash
npm run type-check
```

## Estructura

```
src/
├── components/          # Componentes reutilizables
│   ├── GenerationForm.tsx      # Formulario inicial
│   ├── ResultsGrid.tsx         # Grid de resultados
│   ├── PhraseImageCard.tsx     # Card principal
│   ├── StatusBadge.tsx         # Badge de estado
│   └── ApprovalModal.tsx       # Modal de evaluación
├── pages/              # Páginas
│   └── GeneratorPage.tsx       # Página principal
├── services/           # Servicios API
│   └── api.ts          # Cliente HTTP
├── types/              # Tipos TypeScript
│   └── index.ts        # Interfaces
├── styles/             # Estilos globales
│   └── globals.css     # CSS global
├── App.tsx             # Componente raíz
└── main.tsx            # Entry point
```

## Flujo de la Aplicación

### 1. Generación
- Usuario completa formulario con datos de empresa
- Se envía a `POST /api/v1/batch/generate`
- Recibe frases e imágenes generadas

### 2. Visualización
- Se muestran cards con frase + imagen
- Cada card tiene 3 botones de acción

### 3. Aprobación

#### Manual: 
- `POST /api/v1/approve/manual`
- Marca como aprobado instantáneamente

#### Con IA:
- `POST /api/v1/approve/ai`
- OpenAI evalúa si imagen es congruente
- Muestra razones en modal
- Si no aprueba, opción de regenerar

### 4. Regeneración
- `POST /api/v1/images/regenerate`
- Genera nueva imagen para misma frase
- Usa razones de rechazo para mejorar prompt
- Reemplaza imagen actual

## Estados de Imagen

```
generated              → Recién generada
approved_manual        → Aprobada por usuario
approved_ai            → Aprobada por IA
rejected_manual        → Rechazada por usuario
rejected_ai            → No aprobada por IA
regenerated            → Generada nuevamente
loading_approval       → Evaluando...
loading_regeneration   → Regenerando...
error                  → Error en proceso
```

## Componentes

### GenerationForm
- Formulario con inputs para batch generation
- Validación de datos
- Estados de carga

### ResultsGrid
- Grid responsivo de cards
- Summary de aprobaciones
- Enlace a job_id

### PhraseImageCard
- Muestra frase + imagen
- Botones de acción
- Manejo de estado individual
- Manejo de errores

### StatusBadge
- Badge visual según estado
- Icono + label
- Muestra score si aplica

### ApprovalModal
- Modal con resultado de evaluación IA
- Muestra score, resumen, razones
- Botón para regenerar si rechaza

## API Endpoints Esperados

```
POST   /api/v1/batch/generate       → GenerationResponse
POST   /api/v1/approve/manual        → { success: bool }
POST   /api/v1/approve/ai            → ApprovalAIResponse
POST   /api/v1/images/regenerate     → RegenerationResponse
GET    /api/v1/jobs/{job_id}         → GenerationResponse
GET    /health                        → { status: string }
```

## Tipado TypeScript

Todos los tipos están en `src/types/index.ts`:
- `Phrase` - Estructura de frase
- `Image` - Estructura de imagen  
- `GenerationData` - Datos completos
- `ImageStatus` - Estados posibles
- `ApprovalAIResponse` - Respuesta de evaluación

## Estilos

Usa **Tailwind CSS v3** con configuración personalizada.

## Próximas Mejoras

- [ ] Exportar a PDF/DOCX
- [ ] Historial de generaciones
- [ ] Presets de brand axes
- [ ] Edición inline de frases
- [ ] Descarga de imágenes individuales
- [ ] Dark mode
- [ ] Soporte multiidioma
