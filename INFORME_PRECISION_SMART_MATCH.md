# Precisión de Smart Match en los dos conjuntos de 5.000 proyectos

**Resultado principal.** El selector local recupera el 63,26 % de los indicadores prioritarios del primer conjunto. En el segundo identifica el 84,94 % de las fuentes; el acierto baja al 42,05 % al exigir también el indicador exacto y su dirección favorable.

Se usan los nombres solicitados como convención: «Claude» para `community_match_5000_completo.jsonl` (indicadores) y «Codex» para `pruebas_15_vectores.jsonl` (planes). La autoría de ambos archivos no está acreditada por sus metadatos. Las etiquetas de referencia son sintéticas.

## Resultados de validación

Se recalcularon las predicciones de los selectores locales guardados sobre 500 proyectos del primer conjunto y 524 del segundo. Los demás proyectos pertenecen a entrenamiento o a la prueba final reservada. Cada acierto cuenta una coincidencia dentro de la selección, independientemente del puesto exacto.

| Criterio | Coincidencias | Precisión |
|---|---:|---:|
| Claude · indicador entre los 10 prioritarios de los candidatos del proyecto | 3.163 de 5.000 | 63,26 % |
| Codex · fuente entre las 15 de referencia | 6.676 de 7.860 | 84,94 % |
| Codex · fuente e indicador exactos | 3.310 de 7.860 | 42,11 % |
| Codex · fuente, indicador y dirección exactos | 3.305 de 7.860 | 42,05 % |

Entre las 6.676 fuentes bien elegidas, 3.310 coincidieron en el indicador y 3.305 coincidieron además en si convenía favorecer valores mayores o menores. Los pesos y el orden exacto quedan fuera de este criterio.

## Qué se midió directamente en Inkling

En los pilotos previos de la API, la variante V2 con dos ejemplos y esquema por ID acertó 33 de 50 indicadores (66,00 %, cinco proyectos). La variante de planes con ejemplos adicionales acertó 34 de 45 fuentes (75,56 %) y 13 de 45 selecciones completas (28,89 %, tres proyectos). El tamaño de esos pilotos limita cualquier extrapolación al modelo remoto.

Los porcentajes miden coincidencia con las referencias de cada tarea. No hay etiquetas de éxito empresarial que permitan deducir la probabilidad de que una comuna recomendada sea la mejor ubicación real. No se hicieron llamadas de pago ni se volvió a entrenar el modelo para este informe.

## Segunda medición del selector de planes

En los mismos 524 proyectos, con 15 decisiones por proyecto, el ajuste local conservó las fuentes y los pesos. La coincidencia en fuente e indicador pasó de 3.310 a 3.316. La coincidencia completa en fuente, indicador y dirección pasó de 3.305 a 3.310 sobre 7.860 (42,05 % a 42,11 %).

El ajuste se aplicó a siete fuentes tras comparar cuatro particiones internas por familia de proyectos en los 3.953 ejemplos de entrenamiento. En validación corrigió 116 decisiones y perdió 111 aciertos anteriores. La mejora neta fue de cinco decisiones. Se probaron varias variantes sobre esta misma validación; la diferencia es pequeña y no constituye una confirmación independiente. La partición final de 523 casos sigue reservada. Gasto de API de esta medición: USD 0.

[Conteos, configuración y huella de los casos](datos-locales/entrenamiento/selector_local/validacion_por_fuente.json)
