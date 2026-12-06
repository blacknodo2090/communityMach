# Plan para Codex: IA que recomienda 15 vectores y qué dato buscar en cada uno

Fecha: 6 dic 2026. Leer primero `TRASPASO.md` (cómo correr el proyecto y estado actual).

## 1. Objetivo

Hoy la IA de Smart Match devuelve solo los nombres de 15 fuentes ("vectores"). Debe pasar a devolver, para una
empresa que quiere elegir comuna:

1. Las **15 fuentes del catálogo** que más le sirven, ordenadas.
2. Para cada fuente, **qué datos concretos tiene que mirar**:
   - Si la fuente ya está cargada en la base (25 fuentes, tabla `dato_comunal`): la lista de **claves de indicadores
     reales** (vocabulario cerrado, por ejemplo `edad_0_4`, `pct_hogares_internet_fija`), con el porqué de cada una.
   - Si la fuente no está cargada (362 de 387): una descripción en texto de qué variable buscar en esa base
     (por ejemplo "matrícula parvularia por establecimiento y comuna"), marcada como `pendiente_de_carga`.
3. Una explicación corta de cómo usar esos datos para comparar comunas.

"Entrenar" aquí significa: construir un conjunto de ejemplos evaluados por personas, usarlo para mejorar el prompt,
los ejemplos de referencia (few-shot) y el orden de las recomendaciones, y medir el resultado con métricas. El
fine-tuning de un modelo es opcional y solo se hace al final si las métricas no alcanzan (ver fase 6).

## 2. Punto de partida (archivos que ya existen)

| Archivo | Qué hace |
|---|---|
| `community_match/ia/harness.py` | Pipeline LangChain: perfil de la empresa → variables comunales → puntaje 0–100 de cada fuente del catálogo. Funciona con cualquier modelo (`MODELO`, `LLM_BASE_URL`, `LLM_API_KEY`). |
| `community_match/ia/recomendador.py` | `recomendar_fuentes()` devuelve 15 nombres; `guardar_lista()` escribe `datos-locales/vectores/*.txt`. |
| `community_match/ia/catalogo_chile.md` | Las 387 fuentes (N°, área, nombre, organismo, acceso, enlace). |
| `community_match/ia/indicadores_cargados.json` | **Nuevo:** las 25 fuentes cargadas con sus 184 claves de indicadores reales, nota y origen. Base del vocabulario cerrado. |
| `community_match/models.py` | `Fuente`, `Comuna`, `DatoComunal` (JSON `datos` por comuna y fuente). |
| `community_match/carga/` | Cargadores de las 25 fuentes (`manage.py cargar_datos_comunales`). |
| `community_match/views.py` → `ia_fuentes` | `POST /api/ia/fuentes` (Smart Match). |
| `community_match/static/modules.js` → `match()` | Pantalla de Smart Match. |

Modelo actual: `openai:inkling-2-mini` por endpoint compatible (clave en `%LOCALAPPDATA%\CommunityMatch\ia.env`, nunca en el repo).

## 3. Diseño

### 3.1 Diccionario de indicadores (vocabulario cerrado)
- Crear el comando `manage.py generar_diccionario_indicadores` que lea la base y escriba
  `community_match/ia/diccionario_indicadores.json` con, por indicador: `fuente`, `clave`, `descripcion` (en español
  simple), `unidad` (personas, %, CLP, UF, km², °C, índice 0–1…), `anio`, `nivel` (comuna, muestra…), `mejor_si`
  (más alto / más bajo / depende) y `cobertura` (comunas con dato).
- Las descripciones se generan una vez con el modelo más capaz disponible y **una persona las revisa** (archivo
  versionado). Las claves salen de la base, nunca del modelo.

### 3.2 Nuevo esquema de salida (Pydantic, salida estructurada)
```python
class IndicadorElegido(BaseModel):
    clave: str            # debe existir en el diccionario de esa fuente
    por_que: str          # una frase

class FuenteRecomendada(BaseModel):
    numero: int           # N° del catálogo
    puesto: int           # 1..15
    por_que: str
    estado: Literal["cargada", "pendiente_de_carga"]
    indicadores: list[IndicadorElegido]   # solo si está cargada (2 a 6)
    datos_a_buscar: list[str]             # solo si está pendiente: variables a extraer de esa base

class RecomendacionVectores(BaseModel):
    perfil_resumen: str
    fuentes: list[FuenteRecomendada]      # exactamente 15
    como_comparar: str
```

### 3.3 Pipeline (`community_match/ia/vectores.py`, nuevo)
1. **Perfil** (reusar `harness.paso_perfil`).
2. **Preselección**: puntaje de las 387 fuentes (reusar `harness.paso_catalogo`) → top 30. Bonificar las 25 cargadas
   (tienen datos reales por comuna) con un factor configurable.
3. **Reordenamiento y elección de datos**: una llamada que recibe el perfil, las 30 candidatas y, para las cargadas,
   su bloque del diccionario; devuelve `RecomendacionVectores`.
4. **Validación en código** (no confiar en el modelo):
   - 15 fuentes distintas y existentes en el catálogo.
   - `estado` coherente con la base; cada `clave` existe en el diccionario de su fuente.
   - Si algo falla: un reintento con la lista de errores; si persiste, se descartan los elementos inválidos y se
     completa con las siguientes del top 30.
5. **Ejemplos de referencia (few-shot)**: buscar los 3 ejemplos aprobados más parecidos (por sector y tipo de público,
   con embeddings o palabras clave) e incluirlos en el prompt del paso 3.

### 3.4 API, archivo y pantalla
- `POST /api/ia/fuentes` devuelve `RecomendacionVectores` (mantener `fuentes` con los nombres para compatibilidad).
- `guardar_lista()` escribe el `.txt` con: puesto, N°, nombre y debajo los indicadores (o datos a buscar).
- `match()` en `modules.js`: cada fuente como tarjeta con chips de indicadores; etiqueta "pendiente de carga" cuando corresponda.

## 4. Datos de entrenamiento y evaluación

- **Conjunto de ejemplos** en `community_match/ia/evaluacion/casos.jsonl`: 60 descripciones de empresas que quieren
  entrar a una comuna, variadas por sector (retail, salud, educación, cuidados, inmobiliario, gastronomía, logística,
  servicios digitales, agro, turismo…) y por público (familias, adultos mayores, jóvenes, empresas, turistas).
- **Etiquetas de referencia (gold)** por caso: 15 N° de fuentes ordenadas y, para las cargadas, 2–6 claves de indicadores.
  - Paso A: generar un borrador con el modelo más capaz disponible.
  - Paso B: el equipo revisa y corrige en una hoja (`casos_revision.csv`). Solo cuentan casos aprobados.
- División fija: 30 entrenamiento (fuente de few-shot), 10 desarrollo (ajustar prompts), 20 prueba (solo medir; no mirar
  para ajustar).

### Métricas (`manage.py evaluar_vectores --conjunto prueba`)
| Métrica | Meta inicial |
|---|---|
| Validez: respuestas que pasan la validación sin reintento | ≥ 95 % |
| Claves de indicadores inexistentes | 0 (bloqueante) |
| Precisión@15 de fuentes vs gold | ≥ 0,60 |
| nDCG@15 | ≥ 0,70 |
| Precisión de indicadores (en fuentes acertadas) | ≥ 0,70 |
| Tiempo por consulta / costo | ≤ 90 s, registrar tokens |

Guardar cada corrida en `community_match/ia/evaluacion/resultados/<fecha>_<modelo>.json` para comparar versiones.

### Ejecutar la evaluación

Desde la raíz del proyecto, con el entorno de Community Match activo:

```powershell
python manage.py evaluar_vectores --conjunto prueba
```

La partición y la descripción proceden de `casos.jsonl`. En la hoja CSV, marca las 15 filas de un caso como `aprobada` en `estado_revision_fila` cuando el equipo termine la revisión. El comando acepta también `aprobado`. Usa los puestos, números y claves de las columnas revisadas. Separa las claves con `|` y deja la celda vacía en fuentes pendientes de carga. Antes de consultar al modelo se comprueban las referencias aprobadas contra el catálogo y el diccionario. Un caso parcialmente revisado se omite.

El JSON registra tamaño de la partición, aprobados, omitidos, errores, predicciones y referencia por caso. Sin aprobados guarda un informe de estado con métricas nulas. Para comparar versiones usa los mismos casos y referencias. Reserva prueba para medición.

- La validez exige que la selección final pase en su primera llamada. El contador de claves inexistentes incluye las propuestas de selección que pudieron leerse, incluso si luego se corrigieron.
- Precisión@15 divide los aciertos por 15. nDCG@15 usa ganancia lineal de 15 a 1 según el puesto aprobado y descuento logarítmico. Ambas métricas se promedian por caso. Una consulta fallida cuenta con cero aciertos y el comando termina con error después de guardar el informe.
- La precisión de indicadores divide el total de claves acertadas por las propuestas en fuentes acertadas. Queda nula si el denominador es cero.
- Se mide tiempo de extremo a extremo y se suman los tokens que el proveedor comunica en todas las etapas. Para estimar costo, pasa ambas tarifas por millón con `--usd-entrada-millon` y `--usd-salida-millon`. El costo queda nulo si falta alguna tarifa o hay llamadas sin datos de uso.

## 5. Fases y tareas (en orden)

| Fase | Tarea | Listo cuando |
|---|---|---|
| 1 | `generar_diccionario_indicadores` + revisión humana de descripciones | JSON con 184 indicadores descritos; prueba que todas las claves existen en `dato_comunal` |
| 2 | Esquema Pydantic + `vectores.py` (pipeline 3.3 sin few-shot) + validación | Pruebas sin red (modelo falso) cubren: claves inválidas, duplicados, menos de 15, reintento |
| 3 | `casos.jsonl` (60 casos) + borrador gold + hoja de revisión | ≥ 60 casos aprobados por el equipo |
| 4 | `evaluar_vectores` + métricas + línea base | Resultado de línea base guardado |
| 5 | Few-shot por similitud + ajuste de prompts y del factor de bonificación usando solo `desarrollo` | Mejora medida en `prueba` frente a la línea base |
| 6 (opcional) | Fine-tuning solo si no se alcanzan las metas: entrenar con los 30+10 casos aprobados en un modelo que lo permita | Mejora en `prueba` que justifique el costo |
| 7 | API, `.txt` y pantalla (3.4) | Prueba de endpoint con modelo falso; revisión manual en http://127.0.0.1:4173/#match |

## 6. Reglas y restricciones

- **Base:** no tocar `app_state` ni los datos de la app. Todo lo nuevo es local (SQLite); Supabase/Vercel no tienen estas tablas.
- **Claves:** no escribir claves en archivos del repo. `ia.env` vive fuera del proyecto.
- **Windows:** Control de aplicaciones bloquea la DLL de `pyarrow`; usar `duckdb` o `pandas` sin pyarrow.
- **Pruebas:** mantener verdes las pruebas existentes (la de `collectstatic` falla desde antes). Las nuevas pruebas no
  deben llamar a la red: usar un modelo falso (`langchain_core` `FakeListChatModel` o un servidor local como
  `prueba_sin_api.py` del harness original).
- **Gold:** nunca etiquetar automáticamente sin revisión humana; nunca ajustar con el conjunto de prueba.
- **Git:** hay cambios ajenos en `static/app.js`, `market.css`, `market.js` y `style.css`; no incluirlos en commits de esta tarea.

## 7. Comandos útiles

```powershell
$py = "$env:LOCALAPPDATA\CommunityMatch\venv\Scripts\python.exe"
& $py manage.py cargar_datos_comunales --resumen          # qué fuentes y comunas tienen datos
& $py manage.py test                                      # pruebas
pwsh -NoProfile -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\CommunityMatch\iniciar.ps1"   # servidor con IA
```
