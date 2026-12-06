# Inkling 2 Mini con DSPy/MIPROv2

Piloto del 6 de diciembre de 2026. Se ejecutó DSPy 3.5.0 con Optuna 5.1.0 en Windows. La planificación llamó al endpoint de Inkling con el catálogo completo y el validador real de Django. El sitio siguió con su configuración anterior.

## Resultados de prueba

| Indicador | Configuración actual | Mejor alternativa distinta en validación |
| --- | ---: | ---: |
| Fuente, clave y sentido correctos | 44/270 (16,30 %) | 49/270 (18,15 %) |
| Fuente y clave correctas | 47/270 (17,41 %) | 49/270 (18,15 %) |
| Fuente correcta | 145/270 (53,70 %) | 169/270 (62,59 %) |
| Proyectos con un plan válido | 22/27 | 26/27 |
| Acierto exacto entre las selecciones de planes válidos | 44/220 (20,00 %) | 49/260 (18,85 %) |

La alternativa ganó en 12 proyectos, empató en 7 y perdió en 8. La diferencia de **+1,85 puntos porcentuales** tiene un intervalo exploratorio del 95 % de **−3,33 a +7,04 puntos**, remuestreando 27 diferencias emparejadas con reemplazo 10.000 veces (semilla 20261206). Hubo más planes utilizables. La muestra admite tanto una pérdida como una mejora. [Resultados por proyecto](community_match/ia/evaluacion/piloto_mipro_27.csv)

## Protocolo

- Se usó el corpus de 5.000 planes que contiene las etiquetas comparables de fuente, clave, sentido y peso. La referencia de diez se obtiene de los diez indicadores puntuables con mayor peso en cada plan de quince. Los empates se resuelven en el orden del archivo. Las etiquetas son sintéticas y no están validadas por especialistas.
- Separación por familia. Con semilla 20261206 se tomó un caso por familia y se escogieron 32 casos de entrenamiento, 8 de validación y 27 de prueba (una observación por cada familia del conjunto de 523). El resultado es una media equilibrada por familia. No se infiere una tasa sobre los 523 proyectos.
- MIPROv2 probó combinaciones de instrucciones y demostraciones etiquetadas. Se configuraron 3 candidatos, 5 ensayos, hasta 2 demostraciones y validación completa de 8 proyectos por configuración. En validación, el programa original obtuvo 22,50 %. Las configuraciones distintas obtuvieron 5,00 %, 15,00 % y 11,25 %. MIPROv2 devolvió el programa original.
- Además se midió en prueba el mejor candidato distinto, elegido únicamente por su resultado de validación (15,00 %). Conservaba las instrucciones originales y añadía dos ejemplos etiquetados de entrenamiento, PV-03177 y PV-01439. Como el programa ganador era idéntico al original, su resultado se reutilizó sin generar nuevas llamadas aleatorias.
- Un proyecto fallido recibe cero aciertos y diez posiciones en el denominador principal. La validez requiere un plan aceptado por el validador del comparador. Se midió selección de vectores; los pesos de referencia solo se emplean para escoger los diez prioritarios. El piloto no evalúa exactitud de los pesos generados ni la ubicación real de un negocio.

## Reproducción

Desde la raíz del repositorio, en un entorno dedicado con acceso al endpoint de Inkling:

```powershell
python -m pip install -r requirements-evaluacion.txt
python evaluar_mipro.py base
python evaluar_mipro.py optimizar
python evaluar_mipro.py prueba
python evaluar_mipro.py contraste
```

Las respuestas y configuraciones del experimento se guardan en `datos-locales/experimento-dspy`. La caché permite reanudar las llamadas completadas. Para un experimento independiente o tras cambiar catálogo, modelo o código, usa un directorio de trabajo limpio. Las respuestas del modelo remoto pueden variar entre ejecuciones.
