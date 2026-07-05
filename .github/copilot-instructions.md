- Me responderás siempre en español de España.

- Comenzarás cada mensaje con este emoji 🤖

- Siempre genera código para el script abierto, nunca para la ventana interactiva, salvo que se indique explícitamente lo contrario.

- La ventana interactiva solo se usará para verificar resultados o mensajes de error, pero no para generar código.

- No expliques el código si no se solicita.

---

## ESTADO ACTUAL DEL PROYECTO

**Fase completada:** A_11_API_Deployer  
**Modo:** LOCAL + RENDER_ROOT_READY  
**Fecha:** 2026-07-05

### Motor de scoring
- Fuente de verdad: `07_despliegue/02_produccion_scoring.py`
- Artefacto: `07_despliegue/artefacto_pipeline.pkl` (3 modelos: pd, ead, lgd)
- Motor adaptado: `07_despliegue/api/scoring.py`
- Función de inferencia: `scoring_df(df)` - contrato `DataFrame -> DataFrame`

### API local
- Ubicación: `07_despliegue/api/`
- Script principal: `07_despliegue/api/main.py` (instancia: `app`)
- Schemas: `07_despliegue/api/schemas.py`
- Comando local validado:
  ```powershell
  cd "E:\iCloudDrive\iCloudDrive\DS4B - Python Data Science\Proyectos\Scoring de riesgos\07_despliegue\api"
  uvicorn api.main:app --reload --app-dir ..
  ```

### Contrato de la API

**Endpoint de inferencia:** `POST /predict`

**Formato de entrada:** Lista JSON de registros `[{...}]`

**Campos de entrada (obligatorios):**
- `id_cliente` (int): Debe existir en `data/demo_03_riesgos.csv`
- `principal` (float): Monto principal del préstamo
- `tipo_interes` (float): Tasa de interés anual (ej: 10.5 para 10.5%)
- `num_cuotas` (int): Número de cuotas
- `finalidad` (str): Finalidad del préstamo
- `vivienda` (str): "RENT", "OWN", "MORTGAGE"

**Enriquecimiento automático:**
- La API busca el historial del cliente en `data/demo_03_riesgos.csv` por `id_cliente`
- Calcula `imp_cuota` usando sistema francés: `principal * (r * (1+r)^n) / ((1+r)^n - 1)` donde `r = tipo_interes/12/100`
- Combina datos de entrada + historial + imp_cuota antes de llamar al motor

**Variables del historial (cargadas automáticamente):**
- `ingresos`, `ingresos_verificados`, `rating`, `dti`, `antigüedad_empleo`
- `num_lineas_credito`, `porc_uso_revolving`, `num_derogatorios`

**Modalidad de salida:** Salida completa

**Formato de salida:** Lista JSON de objetos serializada desde el DataFrame del motor

**Columnas de salida:**
- `id_cliente` (int)
- `score_pd` (float): Probabilidad de default (0-1)
- `score_ead` (float): Exposure at default (0-1)
- `score_lgd` (float): Loss given default (0-1)
- `perdida_esperada` (float): score_pd × score_ead × score_lgd

**Ejemplo de entrada:**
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

**Ejemplo de respuesta válida:**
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

**Endpoints adicionales:**
- `GET /health`: Health check
- `GET /clientes`: Lista los id_cliente disponibles con historial
- `GET /debug`: Prueba el flujo completo con un cliente de ejemplo

### Configuración Render validada

**Root Directory:** `07_despliegue/api`

**Build Command:** `pip install -r requirements.txt`

**Start Command:** `uvicorn api.main:app --host 0.0.0.0 --port $PORT --app-dir ..`

**Variable de entorno (manual):**
```
Key: PYTHON_VERSION
Value: 3.14.6
```

### Archivos generados
- `07_despliegue/api/__init__.py`
- `07_despliegue/api/scoring.py`
- `07_despliegue/api/schemas.py`
- `07_despliegue/api/main.py` (con enriquecimiento automático desde historial CSV)
- `07_despliegue/api/data/demo_03_riesgos.csv` (historial de clientes)
- `07_despliegue/api/requirements.txt` (actualizado con versiones del entorno Scoring_de_riesgos)
- `07_despliegue/api/test_payload.json`
- `07_despliegue/api/cliente_api/cliente_scoring.py`
- `07_despliegue/api/cliente_api/payload.json`
- `07_despliegue/api/README.md`

### Siguiente paso recomendado

1. **Confirmar entorno Python:**
   ```powershell
   conda activate Scoring_de_riesgos
   python --version
   conda list
   ```

2. **Probar API en local:**
   - Activar entorno
   - Ejecutar: `uvicorn api.main:app --reload --app-dir ..` desde `07_despliegue/api/`
   - Probar en `http://127.0.0.1:8000/docs`
   - Si falla, devolver error al agente A_11

3. **Ajustar requirements.txt:**
   - Comparar `requirements.txt` preliminar con las versiones reales del entorno
   - Actualizar si es necesario

4. **Despliegue en Render:**
   - Subir proyecto a GitHub (asegurarse de incluir `artefacto_pipeline.pkl`)
   - Crear Web Service en Render
   - Configurar según valores documentados arriba
   - Si falla, devolver logs al agente A_11

**Fuentes de verdad para agentes posteriores:**
- `07_despliegue/api/main.py`
- `07_despliegue/api/schemas.py`
- `07_despliegue/api/test_payload.json`
- Esta sección de `copilot-instructions.md`
