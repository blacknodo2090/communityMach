# Ejecución del plan de Inkling y LangSmith

## Datos y trazabilidad

Se validaron los esquemas, IDs, pesos y particiones de ambos archivos locales. Los hashes, conteos y métricas reproducibles están en [auditoria.json](auditoria.json). LangSmith confirmó 5.000 ejemplos en cada conjunto. La integridad de los archivos y la separación por familia se verificaron en todas las particiones. La selección de modelos utilizó únicamente validación. Los ejemplos de contexto proceden de entrenamiento.

| Conjunto sintético | Entrenamiento | Validación | Prueba reservada | Familias | Familias compartidas entre particiones |
|---|---:|---:|---:|---:|---:|
| Priorización V2 | 4.000 | 500 | 500 | 450 | 0 |
| Planes de 15 fuentes | 3.953 | 524 | 523 | 256 | 0 |

La familia V2 se define por tipo de proyecto y objetivo. En los planes se usa la familia del generador. Las descripciones son únicas dentro de cada archivo. Estas comprobaciones no excluyen toda similitud semántica entre familias.

## Resultados sintéticos

La referencia local TF-IDF de un vecino alcanzó Recall@10 de 0,513 y nDCG@10 de 0,534 en las 500 validaciones V2. No se reprodujeron las cifras históricas de 0,6765 y 0,6957. El código original de ese baseline no estaba en el paquete. En las 524 validaciones de planes, la misma estrategia alcanzó precisión@15 de 0,899 y nDCG@15 ponderado de 0,826. Se validó explícitamente la compatibilidad de las 75.000 selecciones con el diccionario cargado.

| Variante de Inkling | Casos de validación | Salida válida | Recall@10 | nDCG@10 | Error medio de peso (pp) |
|---|---:|---:|---:|---:|---:|
| Base | 5 | 4/5 | 0,500 | 0,519 | 23,43 |
| Dos ejemplos | 5 | 4/5 | 0,540 | 0,560 | 22,81 |
| Dos ejemplos y esquema con una propiedad obligatoria por ID | 5 | 5/5 | 0,660 | 0,685 | 3,91 |

El evaluador asigna 100 puntos porcentuales de error a una respuesta inválida. Los errores de las dos primeras variantes fueron salidas con IDs incompletos o duplicados. Los cinco casos del piloto son los mismos en las tres variantes.

| Selección de 15 fuentes | Casos | Precisión@15 | nDCG@15 ponderado | Aciertos en fuente, indicador y dirección |
|---|---:|---:|---:|---:|
| Flujo habitual | 3 | 0,756 | 0,704 | 0,244 |
| Candidato con dos planes de entrenamiento adicionales | 3 | 0,756 | 0,767 | 0,289 |

El flujo habitual de planes ya utiliza ejemplos V2. Los ejemplos adicionales del candidato proceden del segundo dataset. La muestra mide acuerdos con reglas sintéticas. La precisión por sí sola no prueba que los motivos o las ponderaciones sirvan a una empresa.

## Revisión y uso

La [tabla de equivalencias](equivalencias.csv) cubre los 146 indicadores originales. Hay 10 correspondencias directas para el período local, 3 parciales y 133 pendientes. Las correspondencias parciales sirven para orientar la revisión. El ranking sigue validando las claves de fuentes locales. La [hoja de 100 pares](revision_100_pares.csv) incluye 25 ejemplos de entrenamiento por grado sintético. La [hoja de planes](revision_planes.csv) permite corregir fuente, indicador, dirección y peso de dos proyectos de validación por sector. Se preservan las anotaciones al repetir la auditoría.

En la web local, el candidato se activa mediante la casilla experimental. El recálculo por región o prioridad usa las observaciones conservadas durante una hora por Django. Si la sesión vence o se reinicia el servidor, se solicita una comparación nueva. Se verificó en el navegador la aclaración de las dos regiones, la selección de Maule y Ñuble y el aumento del peso de dependencia funcional de 20 a 34 %. En Maule, el recálculo devolvió Talca, Curicó, Linares, San Javier y Molina.

## Consumo y decisión

- Inkling-V2-base-e3596357, extrapolación a 500 casos con 4 mediciones disponibles: 1,302,625 tokens de entrada y 2,691,875 de salida. Latencia media medida por caso: 12.5 segundos.
- Inkling-V2-2-ejemplos-por-id-f508d4db, extrapolación a 500 casos con 5 mediciones disponibles: 4,676,200 tokens de entrada y 2,834,100 de salida. Latencia media medida por caso: 14.5 segundos.

El importe en USD depende de las tarifas de entrada y salida de la cuenta Velum. La proyección excluye reintentos futuros. La ampliación del experimento remoto queda pendiente de confirmar el coste. La validación independiente por personas y la evaluación humana son requisitos del plan para promover el candidato y abrir la prueba final. El ajuste de parámetros del modelo es una etapa condicional posterior. No se ha generado un checkpoint ni desplegado una versión en producción.
