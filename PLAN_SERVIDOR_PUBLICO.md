# Plan: servidor Django público con túnel (Community Match)

Fecha: 6 dic 2026. Solo plan: nada de esto está ejecutado todavía.

## 1. Objetivo

Que cualquier persona abra Community Match desde internet (celular o computador) con HTTPS, sin abrir puertos
del router, sirviendo la app desde el PC `NODO-WIN`, con la IA de Smart Match (Inkling vía Velum) protegida
contra abuso y gasto descontrolado.

## 2. Arquitectura

```
Usuario (navegador)
   │ HTTPS
   ▼
Cloudflare  ── certificado, protección DDoS, límite de solicitudes, (opcional) captcha
   │ túnel saliente cifrado (cloudflared; no se abre ningún puerto del router)
   ▼
NODO-WIN: cloudflared (servicio de Windows)
   │ http://127.0.0.1:8000 (solo local)
   ▼
waitress (servidor WSGI para Windows, servicio)  →  Django (DEBUG apagado)
   ├─ SQLite: C:\CommunityMatch\datos\db.sqlite3
   ├─ archivos estáticos: WhiteNoise (collectstatic)
   └─ IA: Inkling 2 Mini en Velum (clave en ia.env, fuera del proyecto)
```

**Por qué así:**
- **Servidor:** `runserver` es solo para desarrollo, y `gunicorn` no funciona en Windows. `waitress` está escrito en Python puro y funciona bien en Windows.
- **Túnel:** **Cloudflare Tunnel** es gratis, entrega HTTPS automático, no expone la IP ni abre puertos, se instala como servicio y permite limitar solicitudes. Alternativa: ngrok, que ofrece un dominio fijo gratis pero muestra una página de aviso al visitante.

## 3. Decisiones que necesitamos antes de ejecutar

| Decisión | Opciones | Recomendación |
|---|---|---|
| Dirección pública | A) URL temporal `*.trycloudflare.com` (sin cuenta, cambia cada vez que se reinicia) · B) dominio propio en Cloudflare, por ejemplo `app.communitymatch.cl` | A para la primera demo; B para uso real |
| Acceso a la IA | Abierto a cualquiera · solo con cuenta registrada | Solo con cuenta (la IA cuesta dinero) |
| Límite de uso de la IA | Por persona y total diario | 5 análisis/hora por cuenta y 200/día en total |
| Datos de la app | Base nueva limpia · copiar la actual (con cuentas y publicaciones de prueba) | Base nueva para producción |

## 4. Fases

### Fase 0. Copia de despliegue separada
- No servir la carpeta compartida `\\NODO-WIN\communityMach`: otras personas la editan en vivo y hay cambios sin commit.
- Crear `C:\CommunityMatch\app` (código desde git, en un commit o etiqueta conocida), `C:\CommunityMatch\venv`
  (entorno propio) y `C:\CommunityMatch\datos` (base, descargas y listas, fuera del código).
- Instalar `requirements.txt` y además `waitress`. `requirements-carga.txt` solo hace falta si este PC también carga datos.
- **Listo cuando:** `manage.py check --deploy` corre en la copia sin errores bloqueantes.

### Fase 1. Ajustes de Django para producción (cambio de código)
Agregar un modo público activado por variable de entorno (`CM_PUBLICO=1`), sin tocar el modo local ni Vercel:
- `DEBUG = False`, y `DJANGO_SECRET_KEY` obligatoria: si falta, la app no arranca.
- `ALLOWED_HOSTS` con el dominio del túnel (`DJANGO_ALLOWED_HOSTS`).
- **Nuevo** `CSRF_TRUSTED_ORIGINS` desde una variable (por ejemplo `https://app.communitymatch.cl`). Sin esto, los POST
  (inicio de sesión, IA) fallan detrás del túnel.
- `SECURE_PROXY_SSL_HEADER`, `CSRF_COOKIE_SECURE` y `SESSION_COOKIE_SECURE` activos también en modo público, no solo en Vercel.
- `CM_SQLITE_PATH=C:\CommunityMatch\datos\db.sqlite3` y `CM_IA_LISTAS_DIR` dentro de `datos`.
- Registro (`LOGGING`) a archivo rotativo: errores de Django y de la IA, sin claves ni cabeceras.
- `manage.py collectstatic`. Esto además arregla la prueba `test_browser_csrf_and_invalid_payload`.
- Pruebas nuevas: con `CM_PUBLICO=1`, la configuración falla sin clave secreta y acepta el origen configurado.
- **Listo cuando:** las pruebas pasan y `check --deploy` solo deja avisos asumidos y documentados.

### Fase 2. Servidor WSGI
- Script `C:\CommunityMatch\iniciar_publico.ps1`: carga `ia.env` y `publico.env` (clave secreta, hosts, orígenes)
  y ejecuta:
  `waitress-serve --listen=127.0.0.1:8000 --threads=8 --channel-timeout=150 community_match.wsgi:application`
- Escucha solo en `127.0.0.1`: desde fuera se entra únicamente por el túnel.
- **Listo cuando:** http://127.0.0.1:8000 funciona con `DEBUG=False` y carga estilos e imágenes.

### Fase 3. Proteger la IA (bloqueante antes de abrirla al público)
- **Tiempo límite:** Cloudflare corta en 100 segundos las respuestas que no terminan (error 524), y un análisis de
  Inkling tarda entre 50 y 90 s. Hay que pasar `POST /api/ia/fuentes` y `POST /api/ia/ajustar` a **trabajos**:
  el POST crea el trabajo y responde al instante con un id; la página consulta `GET /api/ia/estado/<id>` cada
  pocos segundos.
- **Concurrencia:** como máximo 2 análisis a la vez (cola en el servidor); el resto espera en la cola.
- **Límites:** exigir sesión iniciada; 5 análisis por hora por cuenta, tope diario global y descripción de 30 a
  4.000 caracteres (ya existe). Si se supera, se responde 429 con un mensaje claro.
- **Cloudflare:** regla de límite de solicitudes sobre `/api/ia/*` (el plan gratuito incluye una) y, opcionalmente,
  Turnstile (captcha) en el registro de cuentas.
- **Clave de Inkling:** generar una clave nueva en Velum antes de publicar (la anterior se envió por error a LangSmith).
- **Listo cuando:** un análisis completo funciona a través del túnel, la sexta solicitud en una hora recibe 429 y
  tres análisis simultáneos se ponen en cola sin errores.

### Fase 4. Túnel Cloudflare
- Instalar `cloudflared` (ejecutable firmado por Cloudflare; Control de aplicaciones de Windows no debería bloquearlo).
- **Demo rápida (opción A):** `cloudflared tunnel --url http://127.0.0.1:8000`. Entrega una URL `trycloudflare.com`
  que se agrega a `DJANGO_ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS`. La URL cambia en cada reinicio.
- **Estable (opción B):** cuenta de Cloudflare y dominio con DNS en Cloudflare →
  `cloudflared tunnel login` → `cloudflared tunnel create community-match` →
  `cloudflared tunnel route dns community-match app.<dominio>` → `config.yml` con `ingress` hacia
  `http://127.0.0.1:8000` → `cloudflared service install`.
- **Listo cuando:** la app abre por HTTPS desde un celular con datos móviles (fuera de la red local).

### Fase 5. Servicios y continuidad
- waitress como servicio de Windows (con NSSM o una tarea programada «al iniciar» que se reinicie si falla).
- cloudflared como servicio (`cloudflared service install`).
- Energía: el PC no se suspende ni hiberna; Windows Update con horario de reinicio controlado.
- **Listo cuando:** tras reiniciar el PC, la app vuelve sola en menos de 2 minutos.

### Fase 6. Respaldos y monitoreo
- Respaldo diario de `db.sqlite3` con la API de backup de SQLite (no copiar el archivo en caliente) a
  `C:\CommunityMatch\respaldos`, conservando 14 días, más una copia fuera del PC.
- Ruta `/salud` (responde 200 si Django y la base están bien) y un monitor externo (Cloudflare Health Checks
  o UptimeRobot) que avise si la app cae.
- Revisar semanalmente los registros de errores y el gasto de Inkling.

### Fase 7. Publicar cambios
1. En la copia de desarrollo: pruebas en verde y commit.
2. En `C:\CommunityMatch\app`: `git pull` a la versión etiquetada.
3. `migrate`, `collectstatic` y reiniciar el servicio de waitress.
4. Prueba rápida por el túnel. Si falla, volver a la etiqueta anterior.

## 5. Riesgos

| Riesgo | Mitigación |
|---|---|
| Gasto descontrolado de la IA | Fase 3: sesión, límites, cola y tope diario; alerta de gasto en Velum |
| Spam de cuentas | Turnstile en el registro; límite de Cloudflare |
| SQLite con mucha concurrencia | Suficiente para una demo y decenas de usuarios; si crece, pasar a PostgreSQL (la app ya soporta `CM_DATABASE_URL`) |
| PC apagado o sin internet | Servicios automáticos, monitor externo; para disponibilidad real, un VPS o Vercel con Supabase |
| Datos personales de cuentas | Aviso de privacidad, base de producción separada de la de pruebas, respaldos cifrados |
| Exponer errores internos | `DEBUG=False`, páginas de error genéricas, registro a archivo |
| Carpeta compartida editada por otros | Servir solo desde la copia de despliegue en una versión fija |

## 6. Fuera de este plan
- Comprar o configurar un dominio (decisión de la opción B).
- Migrar las tablas de comunas y datos comunales a Supabase o Vercel.
- Cambios de producto en Smart Match aparte de los necesarios para la Fase 3.
