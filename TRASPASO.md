# Traspaso: estado del trabajo (6 dic 2026)

Notas para quien continúe (persona, Codex u otro agente). Proyecto Django en esta carpeta (compartida como `\\NODO-WIN\communityMach`).

## Cómo correr
- Entorno local: `%LOCALAPPDATA%\CommunityMatch\venv` (Python 3.12). El `.venv` del proyecto es de otro equipo y no sirve aquí.
- Servidor con IA: `pwsh -NoProfile -ExecutionPolicy Bypass -File "$env:LOCALAPPDATA\CommunityMatch\iniciar.ps1"` (carga `ia.env` con `MODELO`, `LLM_BASE_URL`, `LLM_API_KEY`; la clave NO está en el proyecto).
- Pruebas: `manage.py test` (la prueba `test_browser_csrf_and_invalid_payload` falla desde antes: requiere `collectstatic`).
- Git: el `.git` es de otro usuario; ya se agregó `safe.directory`. Nada de esta sesión tiene commit. Hay cambios ajenos sin commit en `static/app.js`, `market.css`, `market.js`, `style.css` (no son de esta sesión).

## Lo hecho
1. **Smart Match con IA** (`community_match/ia/`, `views.ia_fuentes`, `static/modules.js`): la empresa describe su negocio y recibe 15 fuentes del catálogo; cada lista se guarda en `datos-locales/vectores/*.txt`.
2. **Perfiles de 346 comunas** (`models.py`: Region, Comuna, Fuente, DatoComunal; `comunas.py`; comandos `crear_perfiles_comunas`, `adhesion_comuna`; `GET /api/comunas`; lista bajo Smart Match). Solo SQLite.
3. **Carga de 25 fuentes por comuna** (`community_match/carga/`, comando `cargar_datos_comunales`, `requirements-carga.txt`). Ver cobertura: `manage.py cargar_datos_comunales --resumen`.
   - 15 pedidas: 3 Censo 2024, 10 Casen 2024, 19 Pobreza comunal, 212 SINIM, 218 MBHT, 6 Proyecciones INE, 5 Censo 2017, 40 y 261 Establecimientos de salud, 21 IGVUST, 86 F2890, 358 WorldPop, 364 Dependencia, 369 Centros Diurnos, 11 Panel Casen.
   - 10 extra: 361 Población 1952–2024, 107 ARClim, 350 ISAPRE, 363 Previsión RSH, 75 Permisos de edificación, 78 Déficit habitacional, 20 Inseguridad alimentaria, 198 Empresas SII, 365 Discapacidad RSH, 347 Afiliados AFP.
   - Verificado: Censo 2024 suma 18.480.432 y Censo 2017 17.574.003 (cifras oficiales exactas).

## Pendiente / conocido
- **WorldPop (N°358)**: geoBoundaries trae «Tocopilla» dos veces y no trae Pozo Almonte ni Antártica; esas comunas quedan `no_disponible`. Arreglo: identificar el polígono duplicado por su ubicación (el de Pozo Almonte está en Tarapacá, latitud ~-20,3) o usar límites del INE.
- **N°5**: solo Censo 2017 (no se encontraron tablas comunales descargables de 1992 y 2002).
- **MINEDUC** bloquea descargas automáticas (página antibots, HTTP 429): sus fuentes no se cargaron.
- **Farmacias (N°41)**: la API pública entrega solo 652 locales; se descartó.
- **Windows Control de aplicaciones** bloquea la DLL de `pyarrow`; los Parquet se leen con `duckdb`.
- Supabase/Vercel: nada de comunas ni de carga existe allá todavía.
- Siguiente paso natural: calcular el ranking de comunas para una empresa usando `dato_comunal` y mostrarlo en Smart Match.
