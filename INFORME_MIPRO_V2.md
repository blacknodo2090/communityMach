# Inkling 2 Mini en las 500 pruebas de prioridades de chile-hub

El 6 de diciembre de 2026 se evaluó el archivo entregado en Descargas. Su SHA-256 coincide con el del repositorio: `5b95e62b9557e956be23107e87f8863fb570a0043b44f726c815ac6a9cb98fd8`. Se verificaron los IDs de caso y que cada familia (tipo de proyecto y objetivo) apareciera en una sola partición.

## Resultados

| Configuración | Validación, 30 proyectos | Prueba, 500 proyectos | Salidas válidas en prueba |
| --- | ---: | ---: | ---: |
| Inkling, instrucción base | **64,67 %** | 2.971/5.000 · **59,42 %** | 500/500 |
| Mejor configuración distinta, con demostraciones | 64,00 % | 3.007/5.000 · **60,14 %** | 500/500 |

Se contó una coincidencia por indicador presente en ambos grupos de diez, independientemente de su posición dentro del grupo. La alternativa ganó en 166 proyectos, empató en 195 y perdió en 139. Su ventaja en prueba fue de 36 indicadores, **0,72 puntos porcentuales**. El intervalo exploratorio al 95 % fue de +0,04 a +1,41 puntos mediante remuestreo emparejado por 45 familias, 10.000 repeticiones con semilla 20261206. El intervalo refleja variabilidad entre familias de esta muestra y no contempla la variación entre ejecuciones del modelo remoto.

MIPROv2 seleccionó la configuración base usando exclusivamente validación. El contraste adicional usa la alternativa distinta con mejor validación, definida antes de obtener sus respuestas de prueba. Se mantuvo la configuración de producción. [Resultados por proyecto](community_match/ia/evaluacion/mipro_v2_prueba_500.csv)

## Protocolo

- El archivo tiene 4.000 proyectos de entrenamiento, 500 de validación y 500 de prueba. Para este piloto de optimización se tomaron 80 de entrenamiento y 30 de validación con semilla fija. Se evaluaron todos los proyectos de prueba.
- Cada caso de prueba proporciona 23 a 25 candidatos. Se extrajeron las diez prioridades de referencia por peso descendente, luego relevancia descendente y finalmente ID. Inkling recibió únicamente las descripciones de los proyectos y los candidatos ordenados por ID con índices explícitos. En la variante con demostraciones también recibió un lote etiquetado de cinco proyectos del entrenamiento. Los lotes de prueba fueron idénticos en ambos brazos, de cinco proyectos cada uno. No se enviaron sus referencias.
- Se ejecutaron DSPy 3.5.0 y MIPROv2 localmente con Optuna 5.1.0. Inkling fue tanto proponente de instrucciones como modelo de inferencia de ambos brazos. Se probaron tres candidatos y cinco ensayos configurados. Se reintentaron respuestas incompletas antes de calcular la validez. Una prueba técnica inicial con salida truncada quedó excluida antes de medir ambos brazos con la misma configuración final.
- El porcentaje informa acuerdo con prioridades sintéticas. No evalúa magnitud de los pesos generados, sentido mayor/menor, calidad de una ubicación comercial ni selección libre sobre todo el catálogo de producción. El experimento anterior utilizaba otro conjunto y otra definición de acierto.

## Reproducir

Desde el repositorio, con las credenciales de Inkling configuradas y un entorno de evaluación:

```powershell
python -m pip install -r requirements-evaluacion.txt
$archivo = "$HOME/Downloads/community_match_5000_completo.jsonl"
python evaluar_mipro_v2.py base $archivo
python evaluar_mipro_v2.py optimizar $archivo
python evaluar_mipro_v2.py prueba $archivo
python evaluar_mipro_v2.py contraste $archivo
```

La caché, las configuraciones y las respuestas se escriben en `datos-locales/experimento-mipro-v2-numerado/`. Las credenciales permanecen fuera del repositorio.
