# Community Match en otro PC

Guía de operación para Windows. La revisión migrada el 6 de diciembre de 2026 incluye la interfaz original de Django, Smart Match, los modelos locales y una copia de los indicadores comunales. La instalación básica se comprobó con Python 3.12 de 64 bits en Windows. El repositorio es privado y la cuenta del segundo PC necesita acceso de lectura.

## 1. Descargar y arrancar

Instala Git y Python 3.12 con el lanzador de Windows. En una terminal nueva comprueba `git --version` y `py -3.12 --version`. Desde una carpeta de tu usuario ejecuta lo siguiente. Git puede abrir el navegador para iniciar sesión.

```powershell
git clone https://github.com/blacknodo2090/communityMach.git
cd communityMach
.\Montar.cmd
```

Abre **http://127.0.0.1:18073/#match** en ese mismo PC. Conserva la terminal abierta. Para detener la web pulsa Ctrl+C. Para iniciarla otra vez ejecuta el mismo comando.

El primer arranque descarga dependencias en `.venv`, prepara una instancia temporal, crea la base mediante las migraciones de Django, importa los registros territoriales y recopila los archivos estáticos. Solo tras completar la preparación se renombra la instancia a `.instancia`. En los siguientes arranques conserva la base y la clave. Si el puerto ya está ocupado puedes elegir otro antes de iniciar.

```powershell
$env:CM_PORT = '18075'
.\Montar.cmd
```

`Montar.cmd` inicia la web Bitcommunty con el comparador de Inkling. `Inicio.cmd` sigue siendo la entrada de desarrollo con `runserver` y su propia base. Para editar y volver a probar una revisión usa una copia de desarrollo. El servidor portátil ejecuta la copia de código que quedó en `.instancia/app` al montarla.

## 2. Qué se transfiere

| Elemento | Ubicación | Uso |
| --- | --- | --- |
| Web, lógica Django y archivos estáticos | `community_match/` | Interfaz original, cuentas de la instancia, catálogo y comparador |
| Copia comunal | `portable/comunas.json.gz` | 16 regiones, 346 comunas, 387 fuentes y 8.650 registros comuna-fuente. De esos registros, 8.316 están cargados |
| Copia de chile-hub | `datos-locales/chile-hub/indicadores.json` | Primera consulta del ranking. Se usa el archivo incluido en la instalación |
| Clasificadores y evaluaciones | `datos-locales/entrenamiento/` | Modelos NPZ, conjuntos de casos y resultados previos. El montaje copia los dos modelos necesarios para servir el comparador |
| Definiciones y revisión de indicadores | `community_match/ia/` | Diccionario, clima, ranking y materiales de evaluación |
| Datos de la nueva instancia | `.instancia/datos/` | SQLite y clave de Django creadas en el nuevo PC |
| Descargas originales | `datos-locales/descargas/` | 54 archivos para repetir cargas. Se distribuyen aparte por tamaño |

La copia comunal contiene únicamente las cuatro tablas territoriales. Las cuentas, sesiones, publicaciones previas, descripciones de proyectos guardadas y credenciales del PC de origen quedaron fuera del repositorio. El entorno virtual y las cachés se regeneran en destino.

## 3. Cómo funciona Smart Match

1. La empresa describe el proyecto. Django envía a Inkling 2 Mini el catálogo completo de fuentes y, para cada indicador del diccionario, su descripción, unidad y año. Las fuentes sin indicadores disponibles se identifican por su lista vacía.
2. Inkling escoge diez fuentes distintas con un indicador cada una. Explica su relación con el proyecto y fija el sentido favorable y los diez pesos enteros que suman 100 %. El servidor valida el plan y solicita correcciones al modelo si hay errores. La relevancia es un juicio contextual del modelo.
3. Django consulta primero chile-hub y completa los datos faltantes con SQLite. Para un indicador climático estacional usa los meses de operación del plan. La casilla geográfica permite incluir la Región Metropolitana, que queda excluida por defecto.
4. El puntaje es la suma de las posiciones relativas de los indicadores (de 0 a 100), multiplicadas por sus pesos y divididas por 100. Los indicadores sin observación comparable aportan cero puntos y reducen la cobertura. El servidor conserva hasta ocho finalistas por puntaje y entrega las cinco primeras para las fichas públicas. La tabla superior presenta los diez indicadores y sus motivos.

El montaje incluye el selector entrenado con 100 proyectos y su modelo de respaldo. Si el proyecto requiere meteorología, Django consulta el histórico de Open-Meteo por comuna y temporada; el clima aporta hasta 6 puntos sobre 100. El comparador requiere una clave de Inkling en el servidor. Configura LLM_BASE_URL=https://inkling.velum.sh/v1 y LLM_API_KEY en el entorno, en el archivo que señale CM_IA_ENV o en %LOCALAPPDATA%/CommunityMatch/ia.env. Reinicia el proceso tras cambiar la configuración. Si falla la planificación remota, la web comunica el error. Los 10.000 casos permanecen disponibles para evaluaciones históricas; el flujo interactivo selecciona directamente desde el catálogo. Las cifras de las secciones 6 y 9 corresponden al selector local anterior.

El endpoint de inferencia no expuso la ruta estándar de ajuste fino al comprobarla. Para actualizar una instalación existente, prepara el código y los archivos de entrenamiento de la nueva revisión y conserva una copia privada de los datos de la instancia anterior.

## 4. Abrir en un celular mediante ngrok

Completa el primer arranque, instala el agente oficial actualizado de ngrok e inicia sesión en tu cuenta de ngrok. Desde la raíz del clon abre el iniciador.

```powershell
.\Abrir-demo-publica.ps1
```

Si hace falta, pega únicamente tu authtoken en la entrada oculta. El iniciador abre otro proceso de Django en loopback, configura el dominio HTTPS exacto para Django y CSRF y comprueba la respuesta pública. Usa el enlace mostrado y deja esa ventana abierta. Ctrl+C detiene los procesos de la sesión del túnel. Cada PC usa su propio token. Consulta la [instalación oficial de ngrok](https://ngrok.com/download/windows).

## 5. Recuperar las descargas originales

Este paso es opcional para servir el comparador. El ZIP completo ocupa **2.034.459.884 bytes**. Su SHA-256 es `0b1e4f9aa39a884674801485e23b1b998926d3f852717a86aa15a1c90a81fae3`. La copia completa del equipo de origen se llama `communityMach-fuentes-20261206-093010.zip` y está en el Escritorio. Comprueba el archivo antes de extraerlo en la raíz de un clon limpio.

```powershell
Get-FileHash -Algorithm SHA256 "$HOME\Desktop\communityMach-fuentes-20261206-093010.zip"
tar -xf "$HOME\Desktop\communityMach-fuentes-20261206-093010.zip"
```

Para la distribución en GitHub Releases el archivo se divide en 81 partes de hasta 24 MiB. Al cerrar la migración se verificaron en GitHub las 81 partes por nombre, tamaño y SHA-256 contra el original. También se probó la reconstrucción del ZIP. Se requiere el conjunto completo. Con GitHub CLI autenticado en una cuenta que tenga acceso, desde el clon puedes descargar las partes publicadas, reunirlas y verificar el hash. El script avisa si falta una parte y solo entrega el ZIP una vez comprobado.

```powershell
gh release download migracion-2026-12-06 --repo blacknodo2090/communityMach --pattern "fuentes.zip.parte-*" --dir "$env:TEMP\communityMach-fuentes"
py -3.12 portable/reunir_fuentes.py "$env:TEMP\communityMach-fuentes"
tar -xf "$env:TEMP\communityMach-fuentes\fuentes-originales.zip"
```

Reserva espacio para las partes, el ZIP y unos 4,2 GiB de datos extraídos. Para trabajar en los importadores en el entorno de desarrollo, instala `requirements-carga.txt` y revisa las fuentes habilitadas con `manage.py cargar_datos_comunales --listar`.

## 6. Comprobaciones y recuperación

| Síntoma | Comprobación o solución |
| --- | --- |
| GitHub devuelve 403 o “Repository not found” | Comprueba la cuenta activa y el acceso al repositorio privado `blacknodo2090/communityMach`. El proyecto original `bkielc-ai/hackathonudd` tenía permisos distintos |
| Windows no reconoce `py -3.12` | Instala Python 3.12 con el lanzador y abre otra terminal |
| Se interrumpe la primera instalación | Repite `.\Montar.cmd`. Si aparece una `.instancia` incompleta guardada a mano, renómbrala como respaldo y reintenta |
| `ERR_NGROK_121` | Actualiza el agente con `ngrok update` y confirma con `ngrok version`. En origen se verificó la versión 3.39.13 |
| La web abre en el PC pero el celular no responde | Usa la dirección HTTPS entregada por ngrok. `127.0.0.1` en el celular apunta al propio teléfono. Verifica que el PC siga despierto |
| Cambia el dominio del túnel o un POST recibe 403 | Reinicia el iniciador y abre el enlace nuevo para regenerar el host y el origen CSRF |
| Cambió el código después del montaje | Conserva la instancia anterior y monta el nuevo commit en otra carpeta. Comprueba el ranking antes de sustituir la instalación |

**Respaldo de uso real.** Detén las ventanas de Django y ngrok y copia `.instancia/datos` completa a una ubicación privada. Anota el commit con `git rev-parse HEAD`. Para recuperar esa instancia, monta primero la misma revisión en destino, detén los procesos, guarda una copia de sus datos recién creados y restaura la carpeta respaldada. La nueva instalación podrá leer las cuentas y publicaciones que pertenecían a esa instancia.

**Validación reproducible.** Desde el clon, después de instalar el entorno, ejecuta las pruebas en la raíz del repositorio.

```powershell
.\.venv\Scripts\python.exe manage.py collectstatic --noinput
.\.venv\Scripts\python.exe manage.py test
```

En la migración inicial pasaron 36 pruebas. Tras la limpieza se ejecutaron **37 pruebas**, incluida la regresión del viento medio cuando hay cero días observados. La base restaurada superó `integrity_check` y `foreign_key_check`. Se probó el arranque con `Montar.cmd` desde un clon descargado de GitHub, incluidos el HTML, cinco recursos estáticos y el POST real de Smart Match. Para «Quiero instalar una cancha de tenis descubierta de noviembre a febrero fuera de Santiago» se compararon 294 comunas con 15 vectores. El orden observado fue Viña del Mar, Coquimbo, Rancagua, Puerto Montt y Temuco. La muestra corresponde a los datos incluidos en esta revisión.

Django emite dos avisos de despliegue por HSTS y redirección global a HTTPS. El montaje conserva HTTP en loopback para el uso local. El acceso público de la demo depende del túnel HTTPS. La validación del segundo equipo físico y de su cuenta de ngrok corresponde al momento de instalarlo allí.

## 7. Mapa del código y actualización de datos

| Pregunta de mantenimiento | Archivo o comando |
| --- | --- |
| ¿Dónde se prepara la instancia aislada? | `preparar_demo.py` copia las piezas de ejecución, aplica las migraciones y recoge los estáticos. En un clon limpio importa la copia UTF-8 comprimida. Si hay una `db.sqlite3` de desarrollo en la raíz, copia sus cuatro tablas territoriales |
| ¿Qué proceso recibe las peticiones? | `servir_demo.py` inicia Waitress en loopback. `community_match/settings_demo.py` configura Django y limita los hosts y orígenes aceptados |
| ¿Dónde se arma el plan local? | `community_match/demo_publica.py` reúne el diccionario, el selector y el período. `community_match/ia/selector_local.py` aplica los modelos y `clima.py` interpreta las actividades y los meses |
| ¿Dónde se comparan las comunas? | `community_match/ia/comparacion.py` resuelve observaciones, puntuaciones, cobertura y desempates. `community_match/views.py` recibe la descripción y permite recalcular el análisis |
| ¿Dónde se pinta la comparación? | `community_match/templates/index.html` carga la interfaz. `community_match/static/modules.js` presenta pesos, comunas y evidencia |
| ¿Dónde están las cifras históricas de evaluación? | [Informe de precisión](INFORME_PRECISION_SMART_MATCH.md). La migración ejecutó pruebas de funcionamiento. Las métricas de entrenamiento corresponden a las evaluaciones originales |
| ¿Qué documentos explican decisiones previas? | [Traspaso del proyecto](TRASPASO.md), [catálogo de vectores](VECTORES_BASE_DE_DATOS.md) y [plan de servidor público](PLAN_SERVIDOR_PUBLICO.md). El plan conserva alternativas que no forman parte de la instalación portátil |

Para reproducir una carga en desarrollo, usa un clon independiente. El siguiente ejemplo está pensado para una base de desarrollo **nueva** y desconectada de PostgreSQL. Abre PowerShell en la raíz de ese clon después de crear el entorno con `Montar.cmd`. Usa otro nombre de archivo si ya existe una base de trabajo.

```powershell
$env:CM_SQLITE_PATH = Join-Path $PWD 'revision-comunal.sqlite3'
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py loaddata portable/comunas.json.gz
.\.venv\Scripts\python.exe -m pip install -r requirements-carga.txt
.\.venv\Scripts\python.exe manage.py cargar_datos_comunales --resumen
.\.venv\Scripts\python.exe manage.py cargar_datos_comunales --listar
```

Si tienes configurada `CM_DATABASE_URL` o `DATABASE_URL`, abre primero una terminal sin esa configuración. El cargador acepta los números de las fuentes que quieras actualizar. `manage.py sincronizar_chile_hub` reconstruye la instantánea de chile-hub y necesita conexión a sus fuentes. Para distribuir una nueva copia comunal, exporta desde la base de desarrollo seleccionada y prueba la restauración en una carpeta nueva. El parámetro `-X utf8` evita que las tildes se graben con la codificación regional de Windows.

```powershell
.\.venv\Scripts\python.exe -X utf8 manage.py dumpdata community_match.region community_match.comuna community_match.fuente community_match.datocomunal -o portable/comunas.json.gz
```

## 8. Limpieza antes de la entrega

Se retiró el formulario simplificado de la primera demo. La portada y «Comparar comunas» siguen usando la interfaz original. El montaje prepara los archivos en una carpeta temporal del mismo volumen y publica el directorio completo al terminar. Una interrupción controlada limpia los archivos parciales y un destino existente se conserva. Se probaron ambos casos y el recálculo de un ranking ya iniciado.

Los indicadores climáticos de promedio que carecen de días observados se tratan como datos faltantes, para evitar una división por cero. El iniciador de ngrok comprueba los requisitos locales, conserva el log de diagnóstico si falla el arranque y retira el log de una sesión cerrada con éxito.

## 9. Ajuste local para pistas y canchas

El selector reconoce un recinto deportivo por la descripción y combina señales de demanda, acceso y costo con las afinidades del modelo entrenado. Para otros proyectos conserva el selector general. En una cancha descubierta la lluvia y el viento conservan un peso conjunto de 6 %. La inseguridad alimentaria entra en el perfil deportivo únicamente si se identifica un objetivo alimentario explícito. La estimación es territorial y usa aproximaciones: la densidad mide concentración de población y el monto mediano de transferencias incluye distintos tipos de inmuebles.

Al repetir el caso de tenis de la sección 6 mediante el formulario Django, el orden pasó a Rancagua (85,059), Viña del Mar (84,688), La Serena (84,328), Talca (83,987) y Temuco (83,829). Las cinco tuvieron cobertura del 100 % y el universo fue de 294 comunas. La comprobación se hizo con el selector local y sin invocar Inkling. Pasaron 39 pruebas. Este caso verifica el comportamiento del ajuste; su precisión comercial requeriría validación con demanda real.
