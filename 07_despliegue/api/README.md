# API de Scoring de Riesgos

API FastAPI para scoring de riesgo crediticio (PD, EAD, LGD).

## Estructura

```
07_despliegue/api/
├── __init__.py
├── main.py              # Aplicación FastAPI
├── scoring.py           # Motor de scoring (adaptado de 02_produccion_scoring.py)
├── schemas.py           # Contratos de entrada/salida
├── requirements.txt     # Dependencias
├── test_payload.json    # Payload de prueba
└── cliente_api/         # Cliente de prueba
    ├── cliente_scoring.py
    └── payload.json
```

## Ejecución Local

### 1. Activar entorno

```powershell
# Si usas Miniconda:
conda activate Scoring_de_riesgos

# Si usas otro entorno:
# (usa tu comando habitual de activación)
```

### 2. Instalar dependencias (solo la primera vez)

```powershell
cd "E:\iCloudDrive\iCloudDrive\DS4B - Python Data Science\Proyectos\Scoring de riesgos\07_despliegue\api"
pip install -r requirements.txt
```

### 3. Arrancar la API

```powershell
cd "E:\iCloudDrive\iCloudDrive\DS4B - Python Data Science\Proyectos\Scoring de riesgos\07_despliegue\api"
uvicorn api.main:app --reload --app-dir ..
```

La API estará disponible en: `http://127.0.0.1:8000`

### 4. Probar la API

#### Opción A: Documentación interactiva

Abre en tu navegador: `http://127.0.0.1:8000/docs`

#### Opción B: Listar clientes disponibles

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/clientes"
```

Devuelve la Dista de `id_cliente` que tienen historial disponible.

#### Opción C: Endpoint de debug

```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/debug"
```

#### Opción C: Cliente Python

En otra terminal (con el entorno activado):

```powershell
cd "E:\iCloudDrive\iCloudDrive\DS4B - Python Data Science\Proyectos\Scoring de riesgos\07_despliegue\api\cliente_api"
python cliente_scoring.py
```

#### Opción E: PowerShell directo

```powershell
$body = Get-Content "E:\iCloudDrive\iCloudDrive\DS4B - Python Data Science\Proyectos\Scoring de riesgos\07_despliegue\api\test_payload.json" -Raw
Invoke-RestMethod -Uri "http://127.0.0.1:8000/predict" -Method POST -ContentType "application/json" -Body $body
```

## Arquitectura del Sistema

### Flujo de datos

```
API recibe:                 Historial CSV:                  Motor recibe:
┌──────────────────┐        ┌─────────────────────┐        ┌──────────────────────┐
│ id_cliente       │   ┌───→│ id_cliente          │   ┌───→│ id_cliente           │
│ principal        │   │    │ ingresos            │   │    │ principal            │
│ tipo_interes     │───┘    │ ingresos_verificados│───┘    │ tipo_interes         │
│ num_cuotas       │        │ rating              │        │ num_cuotas           │
│ finalidad        │        │ dti                 │        │ imp_cuota (calculada)│
│ vivienda         │        │ antigüedad_empleo   │        │ finalidad            │
└──────────────────┘        │ num_lineas_credito  │        │ vivienda             │
                            │ porc_uso_revolving  │        │ ingresos             │
                            │ num_derogatorios    │        │ ingresos_verificados │
                            └─────────────────────┘        │ rating               │
                                                           │ dti                  │
                                                           │ antigüedad_empleo    │
                                                           │ num_lineas_credito   │
                                                           │ porc_uso_revolving   │
                                                           │ num_derogatorios     │
                                                           └──────────────────────┘
```

**Proceso:**
1. La API recibe 6 campos de la solicitud de préstamo
2. Busca el historial del cliente en `data/demo_03_riesgos.csv` por `id_cliente`
3. Calcula `imp_cuota` usando sistema francés: `principal * (r * (1+r)^n) / ((1+r)^n - 1)` donde `r = tipo_interes/12/100`
4. Combina todo y envía al motor de scoring
5. Devuelve: `score_pd`, `score_ead`, `score_lgd`, `perdida_esperada`

## Contrato de la API

### Entrada (POST /predict)

**Importante:** El `id_cliente` debe existir en el archivo [data/demo_03_riesgos.csv](data/demo_03_riesgos.csv).

```json
[
  {
    "id_cliente": 677882,
    "principal": 15000.0,
    "tipo_interes": 10.5,
    "num_cuotas": 36,
    "finalidad": "debt_consolidation",
    "vivienda": "MORTGAGE"
  }
]
```

**Campos obligatorios:**
- `id_cliente`: Identificador del cliente (debe existir en el historial) (int)
- `principal`: Monto principal del préstamo (float)
- `tipo_interes`: Tasa de interés anual, ej: 10.5 para 10.5% (float)
- `num_cuotas`: Número de cuotas del préstamo (int)
- `finalidad`: Finalidad del préstamo (str)
- `vivienda`: Tipo de vivienda - "RENT", "OWN", "MORTGAGE" (str)

**Variable calculada automáticamente:**
- `imp_cuota`: Importe de la cuota mensual (sistema francés)

### Salida

```json
[
  {
    "id_cliente": 677882,
    "score_pd": 0.123,
    "score_ead": 0.456,
    "score_lgd": 0.789,
    "perdida_esperada": 0.070
  }
]
```

**Campos de salida:**
- `id_cliente`: Identificador del cliente
- `score_pd`: Probabilidad de default (0-1)
- `score_ead`: Exposure at default (0-1)
- `score_lgd`: Loss given default (0-1)
- `perdida_esperada`: Pérdida esperada normalizada

## Despliegue en Render

### Configuración del Web Service

**Repositorio GitHub:**
- Sube el proyecto a GitHub
- Asegúrate de que `07_despliegue/artefacto_pipeline.pkl` está incluido

**Configuración en Render:**

```
Root Directory: 07_despliegue/api
Build Command: pip install -r requirements.txt
Start Command: uvicorn api.main:app --host 0.0.0.0 --port $PORT --app-dir ..
```

**Variable de entorno (Environment):**

```
Key: PYTHON_VERSION
Value: 3.14.6
```

### Versión de Python confirmada

```
Python: 3.14.6
Entorno: Scoring_de_riesgos (Miniconda)
```

## Troubleshooting

### Error: ModuleNotFoundError

Si ves `ModuleNotFoundError: No module named 'api'`:

✓ Verifica que ejecutas desde `07_despliegue/api/`
✓ Verifica que usas `--app-dir ..`
✓ Verifica que existe `07_despliegue/api/__init__.py`

### Error 422: Unprocessable Entity

El payload no cumple el schema:

✓ Verifica que el JSON es una lista: `[{...}]`
✓ Verifica que todos los campos obligatorios están presentes
✓ Verifica los tipos de datos

### Error 404: Not Found

El `id_cliente` no existe en el historial:

✓ Usa `GET /clientes` para ver los clientes disponibles
✓ Verifica que el CSV `data/demo_03_riesgos.csv` existe y contiene el cliente
✓ Asegúrate de que el `id_cliente` es correcto

### Error 500: Internal Server Error

Error en el motor de scoring:

✓ Revisa `/debug` para ver el error detallado
✓ Verifica que `artefacto_pipeline.pkl` existe y es accesible
✓ Verifica las versiones de las dependencias

### API no responde en Render

✓ Verifica que `PYTHON_VERSION` está configurada
✓ Verifica que el `Start Command` incluye `--host 0.0.0.0 --port $PORT`
✓ Revisa los logs de Render para errores de build o runtime

## Soporte

Si encuentras errores:

1. Copia el error completo
2. Devuélvelo al agente A_11_API_Deployer
3. El agente corregirá la configuración
