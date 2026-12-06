# Community Match

## Una base de datos unificada para las comunidades de Chile

Community Match reúne en una sola base datos sobre las comunas de Chile que hoy están dispersos entre distintas fuentes. La plataforma contempla **256 vectores de información** en áreas como población, salud, educación, deporte y actividad económica. Cada vector describe un aspecto concreto de una comuna, como la cantidad de personas mayores que viven en ella o la cantidad de deportistas inscritos en sus clubes.

**Cada comuna puede subir la información que considera importante para su territorio.** El municipio y las organizaciones locales pueden aportar datos sobre las necesidades que observan y actualizar las cifras cuando tengan un registro más reciente. Al compartir datos locales con su fuente y fecha, ayudas a que las empresas encuentren tu comuna y conozcan sus necesidades. El chat de la plataforma busca facilitar el contacto directo. Una empresa interesada puede conversar con el municipio o con la organización que aportó los datos, escuchar sus prioridades y acordar una solución con la comunidad.

## Qué busca COMMUNITY-IA

COMMUNITY-IA es la herramienta que consulta esa base por ti. Una empresa o un equipo de investigación describe su proyecto y puede ver en qué comunas respondería mejor a una necesidad local, junto con los indicadores que explican la recomendación. Así, una oportunidad fuera de Santiago puede hacerse visible para quienes tienen los recursos o el conocimiento para abordarla.

**Ejemplo desde el municipio (caso ilustrativo).** Somos un municipio y los clubes nos cuentan que faltan espacios para entrenar. En nuestro registro anual contamos 420 deportistas inscritos y 90 personas en lista de espera para usar la única cancha techada. Subimos ambas cifras e indicamos que provienen del registro municipal de deportes de ese año. Si una empresa busca dónde abrir un centro deportivo, podría ver tanto la participación como la demanda pendiente en nuestra comuna y contrastarlas con las de otras localidades. Si un equipo de investigación estudia el acceso al deporte, esos mismos datos le darían un punto de partida para conversar con los clubes.

[Guía completa de instalación, respaldo, recuperación y pruebas](MIGRACION.md)

## Montar la versión con datos en otro PC Windows

Instala Git y Python 3.12 de 64 bits con el lanzador `py`. Desde una terminal con acceso al repositorio privado, ejecuta

```bat
git clone https://github.com/blacknodo2090/communityMach.git
cd communityMach
Montar.cmd
```

Abre http://127.0.0.1:18073/#match y deja la terminal abierta. El primer arranque instala dependencias, crea una clave propia y restaura los datos comunales en `.instancia`. Los siguientes conservan esa base. La copia desplegada corresponde a la revisión con la que se creó. Para probar otra revisión sin perder tus datos, clónala en otra carpeta.

El comparador usa Inkling 2 Mini por defecto. Antes de arrancar, configura las variables LLM_BASE_URL y LLM_API_KEY en el servidor, o en %LOCALAPPDATA%/CommunityMatch/ia.env. La URL del servicio es https://inkling.velum.sh/v1. Inkling revisa las 387 fuentes y las descripciones de sus indicadores, selecciona diez vectores medibles y explica cada peso. Django puntúa las comunas, retiene las ocho mejores y presenta las primeras cinco. La cuenta de ngrok se configura por separado. Para compartir por HTTPS, instala ngrok actualizado y ejecuta `.\Abrir-demo-publica.ps1` desde PowerShell después del primer arranque. Para repetir las cargas originales, puedes restaurar el ZIP de las fuentes de la [versión de migración](https://github.com/blacknodo2090/communityMach/releases/tag/migracion-2026-12-06) en la raíz del clon o usar los comandos de carga del proyecto.



## Cómo elige los vectores Smart Match

Un vector es un indicador medible que permite comparar comunas. Por ejemplo, para una residencia de adultos mayores, la población del tramo de edad atendido ayuda a estimar el público potencial. La población total también incluye a personas que difícilmente usarían el servicio. El modelo debe explicar qué aporta cada indicador al proyecto y qué limitaciones tiene esa aproximación.

Al recibir la descripción, Inkling 2 Mini revisa un inventario de **387 fuentes** y la fuente meteorológica adicional Open-Meteo. Una fuente puede contener varios indicadores o estar inventariada sin datos cargados. El [diccionario versionado](community_match/ia/diccionario_indicadores.json) contiene **189 fichas**, de las cuales **184** cumplen el filtro local de unidad y cobertura. El catálogo de una consulta también puede incluir nacimientos de chile-hub y las variables web de Open-Meteo.

Inkling entrega **10 vectores de fuentes distintas**. Para cada uno indica la clave exacta, un peso entero, si conviene favorecer un valor mayor o menor y el motivo. Los diez pesos suman **100**. Django valida el plan y calcula el ranking con los datos comunales disponibles. El comparador retiene las ocho primeras comunas y muestra cinco. El clima interviene cuando afecta la actividad y se consideran los meses de operación. [Código de selección y validación](community_match/ia/indicadores_v2.py)

## Cómo se preparó la IA

El componente que se entrenó en este proyecto es un **selector local que orienta a Inkling**. Inkling 2 Mini se consulta por API y decide los diez vectores finales. El entrenamiento local actualiza los coeficientes del selector. Los experimentos con Inkling ajustan las instrucciones y los ejemplos que recibe en cada consulta. Los pesos internos del modelo remoto permanecen bajo control del proveedor.

1. **Referencias de entrenamiento.** Se trabajó con dos conjuntos sintéticos de 5.000 proyectos. Uno contiene candidatos con prioridades y pesos de referencia. El otro contiene planes de 15 vectores con fuente, indicador, sentido y peso. Los 15 corresponden al formato histórico de esos planes. El comparador actual devuelve diez. [Conjunto de prioridades](datos-locales/entrenamiento/community_match_5000_completo.jsonl) · [Conjunto de planes](datos-locales/entrenamiento/pruebas_15_vectores.jsonl)
2. **Selector que usa la web.** La versión preferida se ajustó con **100 proyectos etiquetados individualmente**, repartidos en **37 familias**. Convierte las palabras y pares de palabras del proyecto en valores numéricos y aprende a estimar el peso de cada indicador mediante una regresión regularizada. Al llegar un proyecto nuevo, envía a Inkling prioridades sugeridas y, si encuentra un proyecto suficientemente parecido, un ejemplo resuelto. Inkling puede cambiar la selección y los pesos después de revisar el catálogo completo. [Código del selector](community_match/ia/priorizador_proyectos.py)
3. **Experimento con DSPy y MIPROv2.** En el conjunto de prioridades se reservaron 4.000 casos para entrenamiento, 500 para validación y 500 para prueba. El piloto usó 80 de los primeros y 30 de validación para explorar instrucciones y ejemplos. La instrucción base ganó en validación. Después se comparó con la alternativa de cinco ejemplos en los mismos 500 proyectos de prueba. [Script del experimento](evaluar_mipro_v2.py)

## Ingeniería de contexto con Markdown y RAG

**Ingeniería de README y contexto.** Este README explica el método para quien instala o revisa el proyecto. El documento Markdown que Django lee durante una consulta es el catálogo de fuentes. El comparador interpreta sus tablas y cruza cada fuente con el diccionario de indicadores. Así Inkling recibe los nombres, las claves, las unidades, los años y una marca que indica qué datos puede usar para puntuar. [Catálogo en Markdown](community_match/ia/catalogo_chile.md) · [Construcción del contexto](community_match/ia/indicadores_v2.py)

**Inyección de contexto mediante RAG** (generación aumentada por recuperación). Si alguien escribe «quiero abrir una residencia para adultos mayores», el selector compara las palabras y pares de palabras de esa descripción con los proyectos etiquetados. Recupera **un solo caso**, el más parecido, si su puntuación de similitud alcanza **0,35**. Django incorpora ese caso y sus justificaciones a la consulta que envía a Inkling. Por debajo del umbral, Inkling recibe el catálogo y las sugerencias disponibles sin ese ejemplo. El modelo decide qué razones se aplican al proyecto actual y asigna sus propios pesos. [Recuperación del ejemplo](community_match/ia/priorizador_proyectos.py) · [Incorporación a la consulta](community_match/ia/indicadores_v2.py)

## Qué tan bien coincidieron las selecciones

| Evaluación | Qué se comparó | Resultado |
| --- | --- | --- |
| Selector local, 100 proyectos | Cinco particiones por familia. Se contaron coincidencias con los diez indicadores de referencia de cada proyecto. | **5,80 de 10** en promedio. Usar siempre las prioridades medias dio **2,79 de 10**. [Métricas por familia](community_match/ia/evaluacion/prioridades_codex_individuales.metricas.json) |
| Inkling, 500 proyectos reservados | Cada proyecto ofrecía entre 23 y 25 candidatos. Se contó cuántos de los diez prioritarios recuperó cada variante, en cualquier orden. | **59,42 %** con la instrucción base y **60,14 %** con cinco ejemplos. La diferencia fue de **36 aciertos** sobre 5.000 selecciones. [Resultados por proyecto](community_match/ia/evaluacion/mipro_v2_prueba_500.csv) |

Estos porcentajes miden acuerdo con referencias sintéticas. La segunda prueba acota los candidatos por proyecto, mientras que la web presenta el catálogo completo. Para medir la calidad del ranking territorial harían falta resultados observados de proyectos en las comunas recomendadas.
