# Community Match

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


