# Community Match

## Ejecutar en el equipo

Usa Python 3.12 o posterior. En Windows puedes abrir `Inicio.cmd` para preparar el entorno e iniciar Django.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py crear_perfiles_comunas
python manage.py runserver 127.0.0.1:4173
```

Abre http://127.0.0.1:4173. El entorno local usa SQLite de forma predeterminada.

### Perfiles de comunas

`crear_perfiles_comunas` crea un perfil vacío para cada una de las 346 comunas de Chile (lista en `community_match/datos/comunas_de_chile.md`) y carga la lista de las 387 fuentes del catálogo (`community_match/ia/catalogo_chile.md`). Se puede correr varias veces: solo agrega lo que falta y nunca borra ni modifica lo existente. Los datos de cada fuente para cada comuna van en la tabla `dato_comunal`, que empieza vacía. El código CUT de cada comuna queda vacío hasta completarlo desde una fuente oficial.

Todas las comunas empiezan adheridas y aparecen en Smart Match. Para retirar una comuna o volver a adherirla:

```sh
python manage.py adhesion_comuna "Ñuñoa" --retirar
python manage.py adhesion_comuna "Ñuñoa"
```

Por ahora los perfiles de comunas solo existen en la base local (SQLite); en Vercel/Supabase la lista no está disponible todavía.

### Datos por comuna (25 fuentes oficiales)

`cargar_datos_comunales` descarga 25 fuentes del catálogo (Censo 2024, Casen 2024, pobreza comunal, IGVUST, SINIM, WorldPop, SII, salud, vivienda, clima y otras), calcula unos pocos indicadores por comuna y los guarda en `dato_comunal`: un registro por comuna y fuente, «cargado» con sus indicadores o «no_disponible» con el motivo. Las descargas quedan en `datos-locales/descargas/` (fuera de git) y se reutilizan. Cada fuente es una función en `community_match/carga/fuentes/`; si una falla, las demás siguen.

```sh
python -m pip install -r requirements-carga.txt   # librerías solo para la carga
python manage.py cargar_datos_comunales            # todas las fuentes
python manage.py cargar_datos_comunales 3 212      # solo Censo 2024 y SINIM
python manage.py cargar_datos_comunales --listar   # fuentes disponibles
python manage.py cargar_datos_comunales --resumen  # cobertura por fuente y por comuna
```

En Windows con Control de aplicaciones activo, la DLL de `pyarrow` puede quedar bloqueada; por eso los Parquet del Censo 2024 se leen con `duckdb`. MINEDUC bloquea las descargas automáticas, así que sus fuentes no están en la carga. Si conservas un archivo de una instalación previa, puedes importar una copia en una base local vacía.

```sh
python manage.py import_legacy_json datos-locales/community.json
```

## Recorrido para una presentación

1. En la portada, selecciona el perfil Empresa y entra al panel. En Smart Match escribe «Busco una comuna para una residencia de adultos mayores». Ajusta los pesos y compara las comunas elegibles con las descartadas.
2. Explora la comuna recomendada y sus indicadores. El mapa es esquemático y contiene una muestra de 14 comunas. Las 12 capas y las puntuaciones usan datos sintéticos.
3. Abre el simulador y modifica la inversión y los costos mensuales para comparar escenarios. Las cifras sociales representan hipótesis aportadas por el usuario.
4. Desde Marketplace guarda una publicación de otra organización y envíale una solicitud. En Mis colaboraciones puedes cambiar su estado, registrar la evaluación y consultar la conversación.
5. Cierra sesión y entra con el perfil Comunidad desde el mismo navegador. Abre Voz del Territorio, registra una necesidad con ubicación y adjunta una evidencia de prueba. Con Municipalidad puedes identificar oportunidades y seguir proyectos.

Las ubicaciones e indicadores del prototipo sirven para mostrar el método. La integración de estadísticas oficiales, la verificación de organizaciones y el contraste con resultados reales quedan para la etapa piloto.

## Vercel y Supabase

Vercel ejecuta el proyecto Django. Configura `DJANGO_SECRET_KEY` y `CM_DATABASE_URL` como variables privadas del servidor. Para Supabase utiliza el **Transaction pooler**, con TLS `verify-full` y el rol de la aplicación. La API usa la tabla privada `community_match.app_state` que ya contiene los datos y sesiones del proyecto. Las migraciones de Supabase están en `supabase/migrations/`. Ejecuta `python manage.py migrate` para preparar SQLite en el equipo. En Vercel, Django lee la base de Supabase existente.

El pooler usa el certificado raíz de Supabase incluido en el proyecto. La cadena de conexión puede indicar otro certificado mediante `sslrootcert`. [Certificado oficial de Supabase](https://supabase-downloads.s3-ap-southeast-1.amazonaws.com/prod/ssl/prod-ca-2021.crt)

La API acepta solicitudes JSON. Las escrituras incluyen la protección CSRF de Django y la sesión se transmite en una cookie HTTP-only. Para verificar los flujos localmente, ejecuta `python manage.py test`.

## Datos de chile-hub en Smart Match

Desde la raíz del proyecto y con el entorno Django activo, ejecuta `python manage.py sincronizar_chile_hub`. El comando descarga una versión fija de las capas públicas de chile-hub, verifica su estado y reconstruye la instantánea en `datos-locales/chile-hub`. Repítelo al instalar en otra máquina. La revisión y las equivalencias por indicador están en `community_match/ia/chile_hub.py`.

«Comparar comunas» consulta esa instantánea por código CUT. Para cada indicador sin valor comparable consulta la base comunal local. Los ceros son observaciones válidas. La tabla «Ver datos» incluye el origen, el período y el enlace cuando está disponible. El piloto de priorización V2 clasifica indicadores, sin consultar valores comunales.

Fuente: [cortega26/chile-hub](https://github.com/cortega26/chile-hub).
