# Vectores de Community Match

Inventario verificado el 6 de diciembre de 2026 en la base de datos del proyecto y la copia sincronizada de chile-hub.

El catálogo registra **387 fuentes o vectores**. De ellas, **26** tienen indicadores en el diccionario de Smart Match, con **190 indicadores** en total. Para cada proyecto Inkling 2 Mini selecciona 10 fuentes distintas, elige un indicador por fuente y asigna pesos específicos al proyecto.

[Indicadores disponibles](#indicadores-disponibles) · [Catálogo completo de vectores](#catálogo-completo-de-vectores)

## Indicadores disponibles

Las columnas **Local** y **Hub** cuentan comunas con un dato cargado en cada origen y pueden solaparse. **Comparables** cuenta las comunas fuera de la Región Metropolitana con valor numérico finito a nivel comunal, sobre 294 elegibles. Cuando ambos orígenes tienen el indicador del mismo período, el cálculo prioriza chile-hub. Un indicador necesita al menos dos valores distintos para influir en el puntaje.

<a id="vector-3"></a>

### 3. Censo 2024: microdatos de personas, hogares y viviendas

Población · INE

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `comuna_bajo_umbral` | Indica si el censo aplica protección estadística por bajo umbral. | sí/no | 2024 | comuna | 346 | 0 | 0 | No |
| `edad_0_14` | Cantidad de personas de 0 a 14 años. | personas | 2024 | comuna | 346 | 346 | 294 | Sí |
| `edad_0_4` | Cantidad de personas de 0 a 4 años. | personas | 2024 | comuna | 346 | 0 | 294 | Sí |
| `edad_15_29` | Cantidad de personas de 15 a 29 años. | personas | 2024 | comuna | 346 | 346 | 294 | Sí |
| `edad_30_44` | Cantidad de personas de 30 a 44 años. | personas | 2024 | comuna | 346 | 346 | 294 | Sí |
| `edad_45_64` | Cantidad de personas de 45 a 64 años. | personas | 2024 | comuna | 346 | 346 | 294 | Sí |
| `edad_65_mas` | Cantidad de personas de 65 años o más. | personas | 2024 | comuna | 346 | 346 | 294 | Sí |
| `edad_promedio` | Edad media de la población. | años | 2024 | comuna | 295 | 0 | 243 | Sí |
| `escolaridad_promedio_25_mas` | Años medios de escolaridad de las personas de 25 años o más. | años | 2024 | comuna | 295 | 0 | 243 | Sí |
| `hogares` | Hogares censados. | hogares | 2024 | comuna | 346 | 346 | 294 | Sí |
| `hombres` | Hombres censados. | personas | 2024 | comuna | 346 | 346 | 294 | Sí |
| `mujeres` | Mujeres censadas. | personas | 2024 | comuna | 346 | 346 | 294 | Sí |
| `pct_0_14` | Porcentaje de población de 0 a 14 años. | % | 2024 | comuna | 346 | 346 | 294 | Sí |
| `pct_65_mas` | Porcentaje de población de 65 años o más. | % | 2024 | comuna | 346 | 346 | 294 | Sí |
| `pct_con_discapacidad` | Porcentaje de personas con discapacidad. | % | 2024 | comuna | 346 | 0 | 294 | Sí |
| `pct_departamentos` | Porcentaje de viviendas que son departamentos. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `pct_hogares_arrendatarios` | Porcentaje de hogares que arriendan su vivienda. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `pct_hogares_computador` | Porcentaje de hogares con computador. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `pct_hogares_internet_fija` | Porcentaje de hogares con internet fijo. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `pct_hogares_propietarios` | Porcentaje de hogares propietarios de su vivienda. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `pct_nacidos_extranjero` | Porcentaje de personas nacidas en el extranjero. | % | 2024 | comuna | 346 | 0 | 294 | Sí |
| `pct_urbano` | Porcentaje de población urbana. | % | 2024 | comuna | 346 | 0 | 294 | Sí |
| `pct_viviendas_hacinadas` | Porcentaje de viviendas con hacinamiento. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `personas` | Población censada. | personas | 2024 | comuna | 346 | 346 | 294 | Sí |
| `personas_por_hogar` | Número medio de personas por hogar. | personas/hogar | 2024 | comuna | 346 | 0 | 294 | Sí |
| `tasa_desocupacion_pct` | Tasa de desocupación. | % | 2024 | comuna | 346 | 0 | 294 | Sí |
| `tasa_ocupacion_pct` | Tasa de ocupación. | % | 2024 | comuna | 346 | 0 | 294 | Sí |
| `viviendas` | Viviendas censadas. | viviendas | 2024 | comuna | 346 | 346 | 294 | Sí |
| `viviendas_ocupadas` | Viviendas ocupadas. | viviendas | 2024 | comuna | 345 | 0 | 293 | Sí |

<a id="vector-5"></a>

### 5. Censos históricos de población y vivienda, incluidos 1992, 2002 y 2017

Población · INE

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `edad_0_14_2017` | Población censada de 0 a 14 años. | personas | 2017 | comuna | 346 | 0 | 294 | Sí |
| `edad_65_mas_2017` | Población censada de 65 años o más. | personas | 2017 | comuna | 346 | 0 | 294 | Sí |
| `hombres_2017` | Hombres censados. | personas | 2017 | comuna | 346 | 0 | 294 | Sí |
| `mujeres_2017` | Mujeres censadas. | personas | 2017 | comuna | 346 | 0 | 294 | Sí |
| `pct_65_mas_2017` | Porcentaje de población de 65 años o más. | % | 2017 | comuna | 346 | 0 | 294 | Sí |
| `pct_urbano_2017` | Porcentaje de población urbana. | % | 2017 | comuna | 346 | 0 | 294 | Sí |
| `poblacion_2017` | Población censada. | personas | 2017 | comuna | 346 | 0 | 294 | Sí |
| `rural_2017` | Población rural censada. | personas | 2017 | comuna | 346 | 0 | 294 | Sí |
| `urbana_2017` | Población urbana censada. | personas | 2017 | comuna | 346 | 0 | 294 | Sí |

<a id="vector-6"></a>

### 6. Estimaciones y proyecciones de población

Población · INE

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `edad_0_14_2026` | Población estimada de 0 a 14 años. | personas | 2026 | comuna | 346 | 0 | 294 | Sí |
| `edad_0_4_2026` | Población estimada de 0 a 4 años. | personas | 2026 | comuna | 346 | 0 | 294 | Sí |
| `edad_15_29_2026` | Población estimada de 15 a 29 años. | personas | 2026 | comuna | 346 | 0 | 294 | Sí |
| `edad_30_44_2026` | Población estimada de 30 a 44 años. | personas | 2026 | comuna | 346 | 0 | 294 | Sí |
| `edad_45_64_2026` | Población estimada de 45 a 64 años. | personas | 2026 | comuna | 346 | 0 | 294 | Sí |
| `edad_65_mas_2026` | Población estimada de 65 años o más. | personas | 2026 | comuna | 346 | 0 | 294 | Sí |
| `edad_80_mas_2026` | Población estimada de 80 años o más. | personas | 2026 | comuna | 346 | 0 | 294 | Sí |
| `hombres_2026` | Hombres estimados. | personas | 2026 | comuna | 346 | 0 | 294 | Sí |
| `indice_envejecimiento_2026` | Personas de 65 años o más por cada 100 menores de 15 años. | personas mayores por 100 menores de 15 años | 2026 | comuna | 346 | 0 | 294 | Sí |
| `mujeres_2026` | Mujeres estimadas. | personas | 2026 | comuna | 346 | 0 | 294 | Sí |
| `pct_65_mas_2026` | Porcentaje estimado de población de 65 años o más. | % | 2026 | comuna | 346 | 0 | 294 | Sí |
| `poblacion_2017` | Población estimada en 2017. | personas | 2017 | comuna | 346 | 0 | 294 | Sí |
| `poblacion_2026` | Población proyectada para 2026. | personas | 2026 | comuna | 346 | 0 | 294 | Sí |
| `poblacion_2035` | Población proyectada para 2035. | personas | 2035 | comuna | 346 | 0 | 294 | Sí |
| `variacion_2017_2026_pct` | Cambio porcentual de población entre 2017 y 2026. | % | 2017–2026 | comuna | 346 | 0 | 294 | Sí |
| `variacion_2026_2035_pct` | Cambio porcentual de población entre 2026 y 2035. | % | 2026–2035 | comuna | 346 | 0 | 294 | Sí |

<a id="vector-10"></a>

### 10. Encuesta Casen: microdatos y bases comunales/provinciales

Pobreza y temas sociales · Desarrollo Social y Familia

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `escolaridad_promedio_15_mas` | Escolaridad media de personas de 15 años o más. | años | 2024 | comuna | 335 | 0 | 283 | Sí |
| `hogares_encuestados` | Hogares de la muestra encuestada. | hogares | 2024 | comuna | 335 | 0 | 283 | Sí |
| `ingreso_hogar_promedio_clp` | Ingreso promedio del hogar. | CLP | 2024 | comuna | 335 | 0 | 283 | Sí |
| `ingreso_per_capita_promedio_clp` | Ingreso promedio por persona. | CLP | 2024 | comuna | 335 | 0 | 283 | Sí |
| `pct_hogares_quintil_i` | Porcentaje de hogares del primer quintil de ingreso. | % | 2024 | comuna | 335 | 0 | 283 | Sí |
| `pct_hogares_quintil_v` | Porcentaje de hogares del quinto quintil de ingreso. | % | 2024 | comuna | 335 | 0 | 283 | Sí |
| `pct_isapre` | Porcentaje estimado de personas afiliadas a Isapre. | % | 2024 | comuna | 335 | 0 | 283 | Sí |
| `pct_pobreza_ingresos` | Porcentaje estimado de personas en pobreza por ingresos. | % | 2024 | comuna | 335 | 0 | 283 | Sí |
| `pct_pobreza_multidimensional` | Porcentaje estimado de personas en pobreza multidimensional. | % | 2024 | comuna | 335 | 0 | 283 | Sí |
| `personas_encuestadas` | Personas de la muestra encuestada. | personas | 2024 | comuna | 335 | 0 | 283 | Sí |
| `tasa_desocupacion_pct` | Tasa de desocupación estimada. | % | 2024 | comuna | 335 | 0 | 283 | Sí |

<a id="vector-11"></a>

### 11. Panel Casen

Pobreza y temas sociales · Desarrollo Social y Familia

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `edad_promedio` | Edad media de la muestra del Panel Casen. | años | 2006 | comuna | 224 | 0 | 172 | Sí |
| `pct_mujeres` | Porcentaje de mujeres de la muestra. | % | 2006 | comuna | 224 | 0 | 172 | Sí |
| `personas_en_muestra` | Personas observadas en la muestra del panel. | personas | 2006 | comuna | 224 | 0 | 172 | Sí |

<a id="vector-19"></a>

### 19. Estimaciones de pobreza comunal por ingresos y multidimensional

Pobreza y temas sociales · Desarrollo Social y Familia

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `poblacion_estimada_2024` | Población comunal estimada. | personas | 2024 | comuna | 345 | 0 | 293 | Sí |
| `pobreza_ingresos_limite_inferior_pct` | Límite inferior del intervalo de pobreza por ingresos. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `pobreza_ingresos_limite_superior_pct` | Límite superior del intervalo de pobreza por ingresos. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `pobreza_ingresos_pct` | Porcentaje estimado en pobreza por ingresos. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `pobreza_ingresos_personas` | Personas estimadas en pobreza por ingresos. | personas | 2024 | comuna | 345 | 0 | 293 | Sí |
| `pobreza_multidimensional_pct` | Porcentaje estimado en pobreza multidimensional. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `pobreza_multidimensional_personas` | Personas estimadas en pobreza multidimensional. | personas | 2024 | comuna | 345 | 0 | 293 | Sí |
| `tipo_estimacion` | Método de estimación informado por la fuente. | categoría | 2024 | comuna | 345 | 0 | 0 | No |

<a id="vector-20"></a>

### 20. Estimaciones de inseguridad alimentaria comunal

Pobreza y temas sociales · Desarrollo Social y Familia

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `inseguridad_alimentaria_pct` | Porcentaje estimado con inseguridad alimentaria moderada o severa. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `limite_inferior_pct` | Límite inferior del intervalo publicado. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `limite_superior_pct` | Límite superior del intervalo publicado. | % | 2024 | comuna | 345 | 0 | 293 | Sí |
| `tipo_estimacion` | Método de estimación informado por la fuente. | categoría | 2024 | comuna | 345 | 0 | 0 | No |

<a id="vector-21"></a>

### 21. Índice Global de Vulnerabilidad Socioterritorial (IGVUST/SIVUST)

Pobreza y temas sociales · Desarrollo Social y Familia — BIDAT

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `clasificacion` | Clasificación de vulnerabilidad socioterritorial. | categoría | 2026 | comuna | 346 | 0 | 0 | No |
| `cuartil_nacional` | Cuartil dentro del país. | cuartil | 2026 | comuna | 346 | 0 | 294 | Sí |
| `cuartil_regional` | Cuartil dentro de la región. | cuartil | 2026 | comuna | 346 | 0 | 294 | Sí |
| `hogares_rsh` | Hogares del Registro Social de Hogares. | hogares | 2026 | comuna | 346 | 0 | 294 | Sí |
| `poblacion_rsh` | Personas del Registro Social de Hogares. | personas | 2026 | comuna | 346 | 0 | 294 | Sí |
| `ranking_nacional` | Posición de la comuna en el orden nacional del índice. | posición | 2026 | comuna | 346 | 0 | 294 | Sí |

<a id="vector-29"></a>

### 29. Nacimientos

Salud · MINSAL — DEIS

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `nacimientos_2023` | Nacimientos registrados por comuna de residencia en 2023, publicados por INE vía chile-hub. | nacimientos | 2023 | comuna | 0 | 346 | 294 | Sí |

<a id="vector-40"></a>

### 40. Establecimientos de salud vigentes

Salud · MINSAL

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `atencion_primaria` | Establecimientos de atención primaria. | establecimientos | 2026 | comuna | 344 | 0 | 292 | No |
| `con_urgencia` | Establecimientos con urgencia. | establecimientos | 2026 | comuna | 344 | 0 | 292 | Sí |
| `establecimientos` | Total de establecimientos de salud. | establecimientos | 2026 | comuna | 344 | 0 | 292 | Sí |
| `hospitales_y_clinicas` | Hospitales y clínicas. | establecimientos | 2026 | comuna | 344 | 0 | 292 | Sí |
| `por_tipo` | Recuento de establecimientos por tipo. | establecimientos | 2026 | comuna | 344 | 0 | 0 | No |
| `privados` | Establecimientos privados. | establecimientos | 2026 | comuna | 344 | 0 | 292 | Sí |
| `publicos` | Establecimientos públicos. | establecimientos | 2026 | comuna | 344 | 0 | 292 | Sí |

<a id="vector-75"></a>

### 75. Permisos de edificación: viviendas y superficie por comuna

Vivienda y urbanismo · MINVU, con datos del INE

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `casas_2025` | Casas autorizadas por permisos de edificación. | viviendas | 2025 | comuna | 346 | 346 | 294 | Sí |
| `departamentos_2025` | Departamentos autorizados por permisos de edificación. | viviendas | 2025 | comuna | 346 | 346 | 294 | Sí |
| `m2_autorizados_2025` | Superficie autorizada por permisos. | m² | 2025 | comuna | 346 | 346 | 294 | Sí |
| `promedio_viviendas_2021_2025` | Promedio anual de viviendas autorizadas en los años disponibles del período. | viviendas | 2021–2025 | comuna | 346 | 0 | 294 | Sí |
| `viviendas_autorizadas_2025` | Viviendas autorizadas por permisos. | viviendas | 2025 | comuna | 346 | 346 | 294 | Sí |

<a id="vector-78"></a>

### 78. Déficit habitacional cuantitativo y cualitativo censal

Vivienda y urbanismo · MINVU

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `hogares_2017` | Hogares censados. | hogares | 2017 | comuna | 346 | 0 | 294 | Sí |
| `hogares_2024` | Hogares censados. | hogares | 2024 | comuna | 346 | 0 | 294 | Sí |
| `hogares_allegados_2017` | Hogares allegados. | hogares | 2017 | comuna | 346 | 0 | 294 | Sí |
| `hogares_allegados_2024` | Hogares allegados. | hogares | 2024 | comuna | 346 | 0 | 294 | Sí |
| `nucleos_allegados_hacinados_2017` | Núcleos allegados hacinados. | núcleos | 2017 | comuna | 346 | 0 | 294 | Sí |
| `nucleos_allegados_hacinados_2024` | Núcleos allegados hacinados. | núcleos | 2024 | comuna | 346 | 0 | 294 | Sí |
| `nucleos_allegados_hacinados_dependientes_2017` | Núcleos allegados hacinados dependientes. | núcleos | 2017 | comuna | 346 | 0 | 294 | Sí |
| `nucleos_allegados_hacinados_e_2017` | Núcleos allegados, hacinados e independientes. | núcleos | 2017 | comuna | 346 | 0 | 294 | Sí |
| `total_deficit_habitacional_2017` | Déficit habitacional cuantitativo total. | viviendas | 2017 | comuna | 346 | 0 | 294 | Sí |
| `total_deficit_habitacional_2024` | Déficit habitacional cuantitativo total. | viviendas | 2024 | comuna | 346 | 0 | 294 | Sí |
| `vivienda_con_hacinamiento_no_2017` | Viviendas con hacinamiento no ampliables. | viviendas | 2017 | comuna | 346 | 0 | 294 | Sí |
| `vivienda_con_hacinamiento_no_2024` | Viviendas con hacinamiento no ampliables. | viviendas | 2024 | comuna | 346 | 0 | 294 | Sí |
| `viviendas_2017` | Viviendas censadas. | viviendas | 2017 | comuna | 346 | 0 | 294 | Sí |
| `viviendas_2024` | Viviendas censadas. | viviendas | 2024 | comuna | 346 | 0 | 294 | Sí |
| `viviendas_irrecuperables_2017` | Viviendas irrecuperables. | viviendas | 2017 | comuna | 346 | 0 | 294 | Sí |
| `viviendas_irrecuperables_2024` | Viviendas irrecuperables. | viviendas | 2024 | comuna | 346 | 0 | 294 | Sí |

<a id="vector-86"></a>

### 86. Extracto público de transferencias de bienes raíces — F2890

Vivienda y urbanismo · SII

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `monto_mediano_2025_clp` | Monto mediano de las transferencias inscritas. | CLP | 2025 | comuna | 343 | 0 | 291 | Sí |
| `monto_promedio_2025_clp` | Monto medio de las transferencias inscritas. | CLP | 2025 | comuna | 343 | 0 | 291 | Sí |
| `transferencias_2021_2025` | Número de transferencias inscritas durante el período. | transferencias | 2021–2025 | comuna | 345 | 0 | 293 | Sí |
| `transferencias_2025` | Número de transferencias inscritas en el año. | transferencias | 2025 | comuna | 345 | 0 | 293 | Sí |
| `ultima_inscripcion` | Fecha más reciente de inscripción en el extracto. | fecha | — | comuna | 345 | 0 | 0 | No |

<a id="vector-107"></a>

### 107. ARClim: datos climáticos diarios por comuna, índices de amenazas y riesgos

Clima · Ministerio del Medio Ambiente / CR2 / Centro de Cambio Global UC

Si el proyecto especifica temporada, Smart Match usa los meses de operación. Para viento, humedad, radiación y temperatura, promedia los días seleccionados. Para lluvia acumulada y conteos de días, calcula el total medio de esos meses por año.

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `dias_lluvia_por_anio` | Días por año con al menos 1 mm de precipitación, promedio histórico. | días/año | 1979–2018 | comuna | 345 | 0 | 293 | Sí |
| `dias_secos_templados_por_anio` | Días por año con menos de 1 mm de precipitación y máxima diaria entre 15 y 25 °C inclusive, promedio histórico. | días/año | 1979–2018 | comuna | 345 | 0 | 293 | Sí |
| `dias_sobre_30c_por_anio` | Número medio anual de días con temperatura máxima superior a 30 °C. | días/año | 1979–2018 | comuna | 345 | 0 | 293 | Sí |
| `humedad_especifica_media_g_kg` | Humedad específica media histórica del aire (1980–2016). | g/kg | 1980–2016 | comuna | 345 | 0 | 293 | Sí |
| `precipitacion_anual_mm` | Precipitación anual media del período de referencia. | mm/año | 1979–2018 | comuna | 345 | 0 | 293 | Sí |
| `radiacion_solar_media_w_m2` | Radiación solar global horizontal media histórica (2004–2014). | W/m² | 2004–2014 | comuna | 341 | 0 | 289 | Sí |
| `tmax_media_anual_c` | Temperatura máxima diaria media anual. | °C | 1979–2018 | comuna | 345 | 0 | 293 | Sí |
| `tmax_media_verano_c` | Temperatura máxima diaria media de verano. | °C | 1979–2018 | comuna | 345 | 0 | 293 | Sí |
| `viento_medio_ms` | Velocidad media histórica del viento (1980–2016). | m/s | 1980–2016 | comuna | 345 | 0 | 293 | Sí |

<a id="vector-198"></a>

### 198. Estadísticas de empresas: ventas, trabajadores y remuneraciones

Economía y empresas · SII

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `empresas` | Empresas con domicilio tributario en la comuna. | empresas | 2025 | comuna | 346 | 0 | 294 | Sí |
| `trabajadores_dependientes` | Trabajadores dependientes informados por esas empresas. | personas | 2025 | comuna | 346 | 0 | 294 | Sí |
| `ventas_anuales_uf` | Ventas anuales de las empresas domiciliadas en la comuna. | UF | 2025 | comuna | 344 | 0 | 292 | Sí |

<a id="vector-212"></a>

### 212. Sistema Nacional de Información Municipal (SINIM): indicadores comunales

Municipios y territorio · SUBDERE

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `areas_verdes_con_mantencion_m2` | Superficie de áreas verdes con mantención. | m² | 2025 | comuna | 322 | 0 | 274 | Sí |
| `densidad_hab_km2` | Habitantes por kilómetro cuadrado. | habitantes/km² | 2025 | comuna | 335 | 0 | 283 | Sí |
| `gasto_salud_por_inscrito_miles_clp` | Gasto municipal en salud por persona inscrita. | miles de CLP | 2025 | comuna | 316 | 0 | 267 | Sí |
| `ingresos_municipales_miles_clp` | Ingresos municipales. | miles de CLP | 2025 | comuna | 340 | 0 | 288 | Sí |
| `ingresos_propios_permanentes_per_capita_miles_clp` | Ingresos propios permanentes por habitante. | miles de CLP | 2025 | comuna | 340 | 0 | 288 | Sí |
| `inscritos_salud_municipal` | Personas inscritas en salud municipal. | personas | 2025 | comuna | 345 | 0 | 293 | Sí |
| `matricula_municipal` | Estudiantes matriculados en educación municipal. | personas | 2025 | comuna | 345 | 0 | 293 | Sí |
| `patentes_municipales_pagadas_miles_clp` | Monto pagado en patentes municipales. | miles de CLP | 2025 | comuna | 340 | 0 | 288 | Sí |
| `pct_poblacion_rural` | Porcentaje de población rural. | % | 2025 | comuna | 345 | 0 | 293 | Sí |
| `personas_rsh` | Personas en el Registro Social de Hogares. | personas | 2025 | comuna | 345 | 0 | 293 | Sí |
| `superficie_km2` | Superficie de la comuna. | km² | 2025 | comuna | 335 | 0 | 283 | Sí |

<a id="vector-218"></a>

### 218. Matriz de Bienestar Humano Territorial

Municipios y territorio · SUBDERE

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `dimension_accesibilidad` | Promedio comunal de la dimensión accesibilidad. | índice 0–1 | 2022 | comuna | 345 | 0 | 293 | Sí |
| `dimension_ambiental` | Promedio comunal de la dimensión ambiental. | índice 0–1 | 2022 | comuna | 345 | 0 | 293 | Sí |
| `dimension_seguridad` | Promedio comunal de la dimensión seguridad. | índice 0–1 | 2022 | comuna | 345 | 0 | 293 | Sí |
| `dimension_social` | Promedio comunal de la dimensión social. | índice 0–1 | 2022 | comuna | 345 | 0 | 293 | Sí |
| `manzanas` | Manzanas consideradas en la agregación. | manzanas | 2022 | comuna | 345 | 0 | 293 | Sí |
| `manzanas_por_categoria` | Recuento de manzanas por categoría del índice. | manzanas | 2022 | comuna | 345 | 0 | 0 | No |
| `mbht_promedio` | Promedio simple del índice de bienestar de las manzanas. | índice 0–1 | 2022 | comuna | 345 | 0 | 293 | Sí |

<a id="vector-261"></a>

### 261. Establecimientos de salud de Chile: cobertura georreferenciada, febrero de 2026

Salud · MINSAL — DEIS / IDE MINSAL

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `atencion_primaria` | Establecimientos de atención primaria. | establecimientos | 2026 | comuna | 344 | 0 | 292 | Sí |
| `con_urgencia` | Establecimientos con urgencia. | establecimientos | 2026 | comuna | 344 | 0 | 292 | Sí |
| `establecimientos` | Total de establecimientos de salud. | establecimientos | 2026 | comuna | 344 | 0 | 292 | Sí |
| `hospitales_y_clinicas` | Hospitales y clínicas. | establecimientos | 2026 | comuna | 344 | 0 | 292 | Sí |
| `por_tipo` | Recuento de establecimientos por tipo. | establecimientos | 2026 | comuna | 344 | 0 | 0 | No |
| `privados` | Establecimientos privados. | establecimientos | 2026 | comuna | 344 | 0 | 292 | No |
| `publicos` | Establecimientos públicos. | establecimientos | 2026 | comuna | 344 | 0 | 292 | No |

<a id="vector-347"></a>

### 347. Número de afiliados al sistema previsional por comuna (tabla HTML)

Trabajo y previsión · Superintendencia de Pensiones

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `afiliados_sistema_previsional` | Personas afiliadas al sistema previsional según la comuna registrada en su AFP. | personas | — | comuna | 346 | 0 | 294 | Sí |

<a id="vector-350"></a>

### 350. Cartera anual de beneficiarios ISAPRE a nivel comunal

Salud · Superintendencia de Salud

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `beneficiarios_isapre` | Personas beneficiarias de Isapre. | personas | 2025 | comuna | 346 | 0 | 294 | Sí |
| `cargas_isapre` | Personas registradas como cargas de Isapre. | personas | 2025 | comuna | 346 | 0 | 294 | Sí |
| `cotizantes_isapre` | Personas cotizantes de Isapre. | personas | 2025 | comuna | 346 | 0 | 294 | Sí |

<a id="vector-358"></a>

### 358. WorldPop: estructura de edad y sexo de Chile, colección 2015–2030 (100 m; enlace 2025)

Población · WorldPop — University of Southampton

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `area_km2` | Superficie considerada para el cálculo territorial. | km² | 2025 | comuna | 343 | 0 | 291 | Sí |
| `densidad_hab_km2_2025` | Densidad estimada de habitantes. | habitantes/km² | 2025 | comuna | 343 | 0 | 291 | Sí |
| `edad_0_4_2025` | Población estimada de 0 a 4 años. | personas | 2025 | comuna | 343 | 0 | 291 | Sí |
| `edad_65_mas_2025` | Población estimada de 65 años o más. | personas | 2025 | comuna | 343 | 0 | 291 | Sí |
| `hombres_2025` | Hombres estimados. | personas | 2025 | comuna | 343 | 0 | 291 | Sí |
| `mujeres_2025` | Mujeres estimadas. | personas | 2025 | comuna | 343 | 0 | 291 | Sí |
| `pct_65_mas_2025` | Porcentaje estimado de personas de 65 años o más. | % | 2025 | comuna | 343 | 0 | 291 | Sí |
| `poblacion_2025` | Población total estimada mediante la grilla de WorldPop. | personas | 2025 | comuna | 343 | 0 | 291 | Sí |

<a id="vector-361"></a>

### 361. Población comunal de Chile 1952–2024: serie histórica armonizada

Población · Nicolás Álamos — Zenodo

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `poblacion_1952` | Población comunal de la serie armonizada. | personas | 1952 | comuna | 282 | 0 | 249 | Sí |
| `poblacion_1970` | Población comunal de la serie armonizada. | personas | 1970 | comuna | 327 | 0 | 278 | Sí |
| `poblacion_1982` | Población comunal de la serie armonizada. | personas | 1982 | comuna | 327 | 0 | 278 | Sí |
| `poblacion_1992` | Población comunal de la serie armonizada. | personas | 1992 | comuna | 333 | 0 | 283 | Sí |
| `poblacion_2002` | Población comunal de la serie armonizada. | personas | 2002 | comuna | 334 | 0 | 284 | Sí |
| `poblacion_2017` | Población comunal de la serie armonizada. | personas | 2017 | comuna | 334 | 0 | 284 | Sí |
| `poblacion_2024` | Población comunal de la serie armonizada. | personas | 2024 | comuna | 334 | 0 | 284 | Sí |
| `variacion_1992_2024_pct` | Variación porcentual de población entre 1992 y 2024. | % | 1992–2024 | comuna | 333 | 0 | 283 | Sí |
| `variacion_2002_2024_pct` | Variación porcentual de población entre 2002 y 2024. | % | 2002–2024 | comuna | 334 | 0 | 284 | Sí |

<a id="vector-363"></a>

### 363. Previsión de salud por comuna y unidad vecinal: personas del RSH afiliadas a FONASA o Isapre según tramo CSE (junio de 2026)

Salud · Ministerio de Desarrollo Social y Familia — BIDAT

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `fonasa_tramo_0_40` | Personas de Fonasa en el tramo socioeconómico de 0 a 40 % del RSH. | personas | 2026 | comuna | 345 | 0 | 293 | Sí |
| `pct_isapre` | Porcentaje en Isapre entre personas registradas en Fonasa o Isapre. | % | 2026 | comuna | 345 | 0 | 293 | Sí |
| `personas_rsh_fonasa` | Personas del RSH registradas en Fonasa. | personas | 2026 | comuna | 345 | 0 | 293 | Sí |
| `personas_rsh_isapre` | Personas del RSH registradas en Isapre. | personas | 2026 | comuna | 345 | 0 | 293 | Sí |

<a id="vector-364"></a>

### 364. Dependencia funcional por comuna y unidad vecinal: personas del RSH con dependencia moderada o postración, por CSE (octubre de 2026)

Salud · Ministerio de Desarrollo Social y Familia — BIDAT

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `dependencia_en_tramo_0_40` | Personas con dependencia en el tramo de 0 a 40 % del RSH. | personas | 2026 | comuna | 333 | 0 | 281 | Sí |
| `dependencia_moderada` | Personas con dependencia moderada. | personas | 2026 | comuna | 329 | 0 | 277 | Sí |
| `dependencia_moderada_o_postradas` | Personas con dependencia moderada o postradas. | personas | 2026 | comuna | 334 | 0 | 282 | Sí |
| `postradas` | Personas postradas. | personas | 2026 | comuna | 326 | 0 | 274 | Sí |

<a id="vector-365"></a>

### 365. Discapacidad registrada por comuna y unidad vecinal: personas del RSH presentes en el RND, por CSE (diciembre de 2025)

Salud · Ministerio de Desarrollo Social y Familia — BIDAT, con datos del Registro Nacional de Discapacidad

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `en_tramo_0_40` | Personas con discapacidad registrada en el tramo de 0 a 40 % del RSH. | personas | 2025 | comuna | 337 | 0 | 285 | Sí |
| `personas_con_discapacidad_registrada` | Personas del RSH con discapacidad registrada. | personas | 2025 | comuna | 345 | 0 | 293 | Sí |

<a id="vector-369"></a>

### 369. Centros Diurnos del Adulto Mayor: directorio por comuna (2025)

Salud · Servicio Nacional del Adulto Mayor (SENAMA)

| Clave | Qué mide | Unidad | Período | Nivel | Local | Hub | Comparables | Varía entre comunas elegibles |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `centros_diurnos` | Centros diurnos del directorio de SENAMA. | centros | 2025 | comuna | 182 | 0 | 156 | Sí |
| `por_componente` | Recuento de centros diurnos por componente. | centros | 2025 | comuna | 182 | 0 | 0 | No |

## Catálogo completo de vectores

Los números son los identificadores de la tabla `fuente`. En la columna «Indicadores», el enlace abre el detalle de la fuente. Un cero indica que Smart Match aún no tiene indicadores configurados para esa fuente.

| N.º | Vector o fuente | Área | Organismo | Indicadores | Datos comunales |
| --- | --- | --- | --- | --- | --- |
| 1 | Catálogo nacional de datos abiertos | Catálogos generales | Secretaría de Gobierno Digital — Ministerio de Hacienda | 0 | Sin carga |
| 2 | Inventario de Registros Administrativos (metadatos) | Catálogos generales | INE | 0 | Sin carga |
| 3 | Censo 2024: microdatos de personas, hogares y viviendas | Población | INE | [29](#vector-3) | SQLite y chile-hub |
| 4 | Censo 2024: base manzana–entidad y cartografía censal | Población | INE | 0 | Sin carga |
| 5 | Censos históricos de población y vivienda, incluidos 1992, 2002 y 2017 | Población | INE | [9](#vector-5) | SQLite |
| 6 | Estimaciones y proyecciones de población | Población | INE | [16](#vector-6) | SQLite |
| 7 | Permisos de residencias temporales y definitivas, acogidos y resueltos | Población | Servicio Nacional de Migraciones (SERMIG) | 0 | Sin carga |
| 8 | Solicitudes de refugio formalizadas, reconocidas y rechazadas | Población | SERMIG | 0 | Sin carga |
| 9 | Registros de nacimientos, matrimonios y defunciones: extractos estadísticos no publicados | Población | Servicio de Registro Civil e Identificación | 0 | Sin carga |
| 10 | Encuesta Casen: microdatos y bases comunales/provinciales | Pobreza y temas sociales | Desarrollo Social y Familia | [11](#vector-10) | SQLite |
| 11 | Panel Casen | Pobreza y temas sociales | Desarrollo Social y Familia | [3](#vector-11) | SQLite |
| 12 | Encuesta de Bienestar Social (EBS) | Pobreza y temas sociales | Desarrollo Social y Familia | 0 | Sin carga |
| 13 | Encuesta Nacional de Discapacidad y Dependencia (ENDIDE) | Pobreza y temas sociales | Desarrollo Social y Familia / SENADIS / SENAMA | 0 | Sin carga |
| 14 | Encuesta Nacional de Discapacidad (ENDISC) | Pobreza y temas sociales | Desarrollo Social y Familia / SENADIS | 0 | Sin carga |
| 15 | Encuesta Longitudinal de Primera Infancia (ELPI) | Pobreza y temas sociales | Desarrollo Social y Familia | 0 | Sin carga |
| 16 | Encuesta de Actividades de Niños, Niñas y Adolescentes (EANNA) | Pobreza y temas sociales | Desarrollo Social y Familia / Ministerio del Trabajo | 0 | Sin carga |
| 17 | Registro Social de Hogares: muestra aleatoria anonimizada | Pobreza y temas sociales | Desarrollo Social y Familia — BIDAT | 0 | Sin carga |
| 18 | Registro Social de Hogares y cruces del RIS: acceso para investigación en sala segura | Pobreza y temas sociales | Desarrollo Social y Familia — Subsecretaría de Evaluación Social | 0 | Sin carga |
| 19 | Estimaciones de pobreza comunal por ingresos y multidimensional | Pobreza y temas sociales | Desarrollo Social y Familia | [8](#vector-19) | SQLite |
| 20 | Estimaciones de inseguridad alimentaria comunal | Pobreza y temas sociales | Desarrollo Social y Familia | [4](#vector-20) | SQLite |
| 21 | Índice Global de Vulnerabilidad Socioterritorial (IGVUST/SIVUST) | Pobreza y temas sociales | Desarrollo Social y Familia — BIDAT | [6](#vector-21) | SQLite |
| 22 | Encuesta Nacional de Juventudes | Pobreza y temas sociales | INJUV | 0 | Sin carga |
| 23 | Sondeos de juventudes INJUV | Pobreza y temas sociales | INJUV | 0 | Sin carga |
| 24 | Encuesta de Vulnerabilidad de JUNAEB | Pobreza y temas sociales | JUNAEB | 0 | Sin carga |
| 25 | Índice de Vulnerabilidad Multidimensional de JUNAEB | Pobreza y temas sociales | JUNAEB | 0 | Sin carga |
| 26 | Registro Nacional de Discapacidad: extractos estadísticos no publicados | Pobreza y temas sociales | Servicio de Registro Civil e Identificación | 0 | Sin carga |
| 27 | Encuesta Nacional sobre Uso del Tiempo (ENUT) | Pobreza y temas sociales | INE | 0 | Sin carga |
| 28 | Mapa Nutricional de JUNAEB | Salud | JUNAEB | 0 | Sin carga |
| 29 | Nacimientos | Salud | MINSAL — DEIS | [1](#vector-29) | chile-hub |
| 30 | Defunciones por causa; suplemento COVID-19 por comuna y edad | Salud | MINSAL — DEIS / Epidemiología; suplemento: Registro Civil y archivo MinCiencia / Observa | 0 | Sin carga |
| 31 | Defunciones fetales | Salud | MINSAL — DEIS | 0 | Sin carga |
| 32 | Egresos hospitalarios disociados | Salud | MINSAL — DEIS | 0 | Sin carga |
| 33 | Atenciones de urgencia | Salud | MINSAL — DEIS | 0 | Sin carga |
| 34 | Resúmenes Estadísticos Mensuales (REM) | Salud | MINSAL — DEIS | 0 | Sin carga |
| 35 | Resúmenes Estadísticos Mensuales de establecimientos privados (REM/REMSAS) | Salud | MINSAL — DEIS | 0 | Sin carga |
| 36 | Encuesta Nacional de Salud (ENS) | Salud | MINSAL — Epidemiología | 0 | Sin carga |
| 37 | Encuesta Nacional de Calidad de Vida y Salud (ENCAVI) | Salud | MINSAL | 0 | Sin carga |
| 38 | Encuesta Nacional de Salud, Sexualidad y Género (ENSSEX) | Salud | MINSAL | 0 | Sin carga |
| 39 | Enfermedades de Notificación Obligatoria (ENO), base pública | Salud | MINSAL | 0 | Sin carga |
| 40 | Establecimientos de salud vigentes | Salud | MINSAL | [7](#vector-40) | SQLite |
| 41 | Farmacias en Chile | Salud | MINSAL | 0 | Sin carga |
| 42 | Bases administrativas de Isapres: beneficiarios, planes, coberturas, prestaciones y licencias | Salud | Superintendencia de Salud | 0 | Sin carga |
| 43 | Estudios nacionales de drogas en población general y escolar | Salud | SENDA — Observatorio Chileno de Drogas | 0 | Sin carga |
| 44 | FONASA: estadísticas abiertas de población beneficiaria y cotizantes | Salud | Fondo Nacional de Salud | 0 | Sin carga |
| 45 | FONASA: estadísticas abiertas de prestaciones y protección financiera | Salud | Fondo Nacional de Salud | 0 | Sin carga |
| 46 | Sistema de Gestión de Tiempos de Espera (SIGTE): extractos no publicados | Salud | MINSAL — Subsecretaría de Redes Asistenciales | 0 | Sin carga |
| 47 | Registro Nacional de Inmunizaciones (RNI): extractos no publicados | Salud | MINSAL — DEIS / Subsecretaría de Salud Pública | 0 | Sin carga |
| 48 | Notificaciones nacionales de sospechas de RAM y ESAVI (anonimizadas) | Salud | Instituto de Salud Pública — ANAMED | 0 | Sin carga |
| 49 | Registros sanitarios de medicamentos, cosméticos y productos regulados: extracción masiva | Salud | Instituto de Salud Pública | 0 | Sin carga |
| 50 | Resultados de vigilancia de laboratorio del ISP: extractos no publicados | Salud | Instituto de Salud Pública | 0 | Sin carga |
| 51 | Brotes de enfermedades transmitidas por alimentos (ETA) | Salud | MINSAL — Departamento de Epidemiología | 0 | Sin carga |
| 52 | Matrícula oficial por estudiante | Educación | MINEDUC — Centro de Estudios | 0 | Sin carga |
| 53 | Matrícula en educación parvularia | Educación | MINEDUC — Centro de Estudios | 0 | Sin carga |
| 54 | Rendimiento académico por estudiante | Educación | MINEDUC — Centro de Estudios | 0 | Sin carga |
| 55 | Asistencia declarada mensual | Educación | MINEDUC — Centro de Estudios | 0 | Sin carga |
| 56 | Cargos docentes | Educación | MINEDUC — Centro de Estudios | 0 | Sin carga |
| 57 | Asistentes de la educación | Educación | MINEDUC — Centro de Estudios | 0 | Sin carga |
| 58 | Directorio de establecimientos educacionales | Educación | MINEDUC — Centro de Estudios | 0 | Sin carga |
| 59 | Directorio oficial de sostenedores | Educación | MINEDUC — Centro de Estudios | 0 | Sin carga |
| 60 | Sistema de Admisión Escolar (SAE): postulaciones, vacantes y asignaciones | Educación | MINEDUC — Centro de Estudios | 0 | Sin carga |
| 61 | Alumnos prioritarios, preferentes y beneficiarios SEP | Educación | MINEDUC — Centro de Estudios | 0 | Sin carga |
| 62 | Evaluación docente | Educación | MINEDUC — Centro de Estudios / CPEIP | 0 | Sin carga |
| 63 | Matrícula en educación superior | Educación | MINEDUC — SIES | 0 | Sin carga |
| 64 | Titulados en educación superior | Educación | MINEDUC — SIES | 0 | Sin carga |
| 65 | Notas y egresados de enseñanza media | Educación | MINEDUC — Centro de Estudios | 0 | Sin carga |
| 66 | Pruebas de admisión a educación superior: PAES, PDT y PSU | Educación | MINEDUC / DEMRE | 0 | Sin carga |
| 67 | Asignaciones de becas y créditos en educación superior | Educación | MINEDUC | 0 | Sin carga |
| 68 | Simce e Indicadores de Desarrollo Personal y Social por establecimiento | Educación | Agencia de Calidad de la Educación | 0 | Sin carga |
| 69 | Simce e IDPS: microdatos anonimizados por estudiante | Educación | Agencia de Calidad de la Educación | 0 | Sin carga |
| 70 | Encuesta de Educación de Personas Jóvenes y Adultas de JUNAEB | Educación | JUNAEB | 0 | Sin carga |
| 71 | Registro de Estudiantes Padres, Madres y/o Embarazadas de JUNAEB | Educación | JUNAEB | 0 | Sin carga |
| 72 | Catastro Nacional de Campamentos (base innominada y cartografía) | Vivienda y urbanismo | MINVU | 0 | Sin carga |
| 73 | Catastro Nacional de Vivienda Social | Vivienda y urbanismo | MINVU – Centro de Estudios, Ciudad y Territorio | 0 | Sin carga |
| 74 | Catastro Nacional de Condominios Sociales | Vivienda y urbanismo | MINVU – Centro de Estudios, Ciudad y Territorio | 0 | Sin carga |
| 75 | Permisos de edificación: viviendas y superficie por comuna | Vivienda y urbanismo | MINVU, con datos del INE | [5](#vector-75) | SQLite y chile-hub |
| 76 | Subsidios habitacionales otorgados | Vivienda y urbanismo | MINVU | 0 | Sin carga |
| 77 | Subsidios habitacionales pagados | Vivienda y urbanismo | MINVU | 0 | Sin carga |
| 78 | Déficit habitacional cuantitativo y cualitativo censal | Vivienda y urbanismo | MINVU | [16](#vector-78) | SQLite |
| 79 | Déficit habitacional cuantitativo y cualitativo Casen | Vivienda y urbanismo | MINVU | 0 | Sin carga |
| 80 | Sistema de Indicadores y Estándares de Desarrollo Urbano (SIEDU) | Vivienda y urbanismo | INE / CNDT / MINVU | 0 | Sin carga |
| 81 | Registro del Programa de Arriendo | Vivienda y urbanismo | MINVU – Subsecretaría de Vivienda y Urbanismo | 0 | Sin carga |
| 82 | Registro de Programas Urbanos | Vivienda y urbanismo | MINVU – Subsecretaría de Vivienda y Urbanismo | 0 | Sin carga |
| 83 | Registro de Atención al Déficit Cualitativo | Vivienda y urbanismo | MINVU – Subsecretaría de Vivienda y Urbanismo | 0 | Sin carga |
| 84 | Registro de Habitabilidad Rural | Vivienda y urbanismo | MINVU – Subsecretaría de Vivienda y Urbanismo | 0 | Sin carga |
| 85 | Instrumentos de Planificación Territorial: zonificación y planes reguladores | Vivienda y urbanismo | MINVU | 0 | Sin carga |
| 86 | Extracto público de transferencias de bienes raíces — F2890 | Vivienda y urbanismo | SII | [5](#vector-86) | SQLite |
| 87 | GTFS de Red Movilidad, Metro y trenes metropolitanos | Transporte público y movilidad | MTT – DTPM | 0 | Sin carga |
| 88 | Encuesta Origen Destino de Santiago | Transporte público y movilidad | MTT – SECTRA | 0 | Sin carga |
| 89 | Encuestas Origen Destino de ciudades de Valparaíso | Transporte público y movilidad | MTT – SECTRA | 0 | Sin carga |
| 90 | Siniestros de tránsito georreferenciados | Transporte público y movilidad | CONASET / Carabineros | 0 | Sin carga |
| 91 | Series estadísticas de siniestros de tránsito | Transporte público y movilidad | CONASET / Carabineros | 0 | Sin carga |
| 92 | Permisos de circulación y parque vehicular | Transporte público y movilidad | INE / municipalidades | 0 | Sin carga |
| 93 | Licencias de conducir otorgadas | Transporte público y movilidad | INE / municipalidades | 0 | Sin carga |
| 94 | Encuesta Estructural de Transporte de Carga por Carretera | Transporte público y movilidad | INE | 0 | Sin carga |
| 95 | Encuesta Estructural de Transporte Interurbano de Pasajeros | Transporte público y movilidad | INE | 0 | Sin carga |
| 96 | Posicionamiento GPS de buses de Red Movilidad | Transporte público y movilidad | MTT – DTPM | 0 | Sin carga |
| 97 | Alertas operacionales de Red Movilidad | Transporte público y movilidad | MTT – DTPM | 0 | Sin carga |
| 98 | Registro Nacional de Servicios de Transporte de Pasajeros (extractos masivos) | Transporte público y movilidad | MTT – Subsecretaría de Transportes | 0 | Sin carga |
| 99 | Registro Nacional de Servicios de Transporte Remunerado de Escolares (extractos masivos) | Transporte público y movilidad | MTT – Subsecretaría de Transportes | 0 | Sin carga |
| 100 | Sistema de Gestión de Plantas de Revisiones Técnicas (extractos masivos) | Transporte público y movilidad | MTT – Subsecretaría de Transportes | 0 | Sin carga |
| 101 | Tráfico aéreo de pasajeros, carga y correo | Transporte público y movilidad | Junta de Aeronáutica Civil | 0 | Sin carga |
| 102 | Operaciones de aeronaves en aeropuertos | Transporte público y movilidad | Junta de Aeronáutica Civil / DGAC | 0 | Sin carga |
| 103 | Encuestas Origen Destino y de movilidad de otras ciudades y regiones | Transporte público y movilidad | MTT – SECTRA | 0 | Sin carga |
| 104 | Validaciones y transacciones bip! / matrices de viaje ADATRAP (extractos anonimizados) | Transporte público y movilidad | MTT – DTPM | 0 | Sin carga |
| 105 | Banco Nacional de Datos Climatológicos: series por estación con comuna en metadatos | Clima | Dirección Meteorológica de Chile (DGAC) | 0 | Sin carga |
| 106 | CR2MET: precipitación y temperaturas diarias en grilla | Clima | Centro de Ciencia del Clima y la Resiliencia (CR2) | 0 | Sin carga |
| 107 | ARClim: datos climáticos diarios por comuna, índices de amenazas y riesgos | Clima | Ministerio del Medio Ambiente / CR2 / Centro de Cambio Global UC | [9](#vector-107) | SQLite |
| 108 | Registros meteorológicos no publicados e información meteorológica especial | Clima | Dirección Meteorológica de Chile / DGAC | 0 | Sin carga |
| 109 | Listados de impuesto verde | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 110 | Destinatarios de residuos peligrosos (SIDREP) | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 111 | Generación de residuos peligrosos (SIDREP) | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 112 | Generación de lodos de plantas de tratamiento de aguas servidas | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 113 | Gestores destinatarios de residuos no peligrosos | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 114 | Emisiones al aire de fuentes puntuales | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 115 | Generación industrial de residuos no peligrosos | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 116 | Generación municipal de residuos no peligrosos | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 117 | REP: productos prioritarios | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 118 | Destinatarios finales de residuos no peligrosos | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 119 | Emisiones al agua | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 120 | Emisiones al aire del transporte en ruta | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 121 | Emisiones al aire de fuentes difusas | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 122 | Instalaciones de recepción y almacenamiento de residuos no peligrosos | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 123 | Establecimientos registrados en Ventanilla Única RETC | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 124 | REP: sistemas de gestión aprobados | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 125 | Transferencia de residuos industriales líquidos al alcantarillado: series históricas descargables | Medio ambiente | MMA / RETC | 0 | Sin carga |
| 126 | Calidad del aire: mediciones históricas y meteorología de estaciones (SINCA) | Medio ambiente | MMA | 0 | Sin carga |
| 127 | Emisiones de termoeléctricas (DS 13/2011) | Medio ambiente | SMA | 0 | Sin carga |
| 128 | Catastro de unidades fiscalizables e instrumentos ambientales | Medio ambiente | SMA | 0 | Sin carga |
| 129 | Procedimientos sancionatorios ambientales | Medio ambiente | SMA | 0 | Sin carga |
| 130 | REP: residuos generados y tratamientos reportados | Medio ambiente | SMA | 0 | Sin carga |
| 131 | Monitoreo de residuos industriales líquidos (RILES) | Medio ambiente | SMA | 0 | Sin carga |
| 132 | Fiscalizaciones ambientales históricas | Medio ambiente | SMA | 0 | Sin carga |
| 133 | Registro de sanciones ambientales firmes | Medio ambiente | SMA | 0 | Sin carga |
| 134 | Monitoreo de biodiversidad de proyectos con RCA | Medio ambiente | SMA | 0 | Sin carga |
| 135 | Catastro de recursos vegetacionales y uso de la tierra (capas geográficas) | Medio ambiente | CONAF | 0 | Sin carga |
| 136 | Ocurrencias de especies en zona continental de Chile (GBIF curado) | Medio ambiente | MMA / Universidad de Chile | 0 | Sin carga |
| 137 | Ocurrencias de especies en zona marítima de Chile (GBIF curado) | Medio ambiente | MMA / Universidad de Chile | 0 | Sin carga |
| 138 | Humedales urbanos declarados | Medio ambiente | MMA (IDE MMA) | 0 | Sin carga |
| 139 | Sistema Nacional de Áreas Silvestres Protegidas del Estado (SNASPE) | Medio ambiente | MMA (IDE MMA) | 0 | Sin carga |
| 140 | Pisos vegetacionales (Pliscoff) | Medio ambiente | MMA (IDE MMA) | 0 | Sin carga |
| 141 | Listado de proyectos y titulares de e-SEIA (exportación Excel) | Medio ambiente | Servicio de Evaluación Ambiental (SEA) | 0 | Sin carga |
| 142 | Estadística histórica de la Red Hidrométrica: caudales, meteorología, calidad, pozos y sedimentos | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 143 | Derechos de aprovechamiento de aguas registrados | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 144 | Inventario Público de Glaciares | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 145 | Cuencas, subcuencas y subsubcuencas hidrográficas | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 146 | Acuíferos y sectores hidrogeológicos de aprovechamiento común (SHAC) | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 147 | Inventario Público de Cobertura Nival | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 148 | Inventario de embalses | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 149 | Inventario de lagos | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 150 | Inventario de juntas de vigilancia | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 151 | Inventario Público de Lagos Glaciares | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 152 | Áreas de restricción, prohibición, agotamiento y reservas de caudales | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 153 | Decretos de escasez hídrica (cobertura geográfica) | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 154 | Red Hidrométrica Nacional y de Alta Montaña | Agua | Dirección General de Aguas (MOP) | 0 | Sin carga |
| 155 | Resultados publicados del control de calidad del agua potable por servicio | Agua | Superintendencia de Servicios Sanitarios (SISS) | 0 | Sin carga |
| 156 | Coberturas de agua potable, alcantarillado y tratamiento de aguas servidas | Agua | Superintendencia de Servicios Sanitarios (SISS) | 0 | Sin carga |
| 157 | Base histórica hidrográfica y oceanográfica (batimetría, temperatura, salinidad, nivel del mar, corrientes y olas) | Agua y océano | SHOA / CENDHOC | 0 | Sin carga |
| 158 | Capas geográficas de amenazas y evacuación de Chile Preparado (SHP/KMZ) | Riesgos naturales | SENAPRED | 0 | Sin carga |
| 159 | Ocurrencia y daño de incendios forestales de magnitud | Riesgos naturales | CONAF | 0 | Sin carga |
| 160 | Cartas de Inundación por Tsunami (CITSU): cartografía PDF y KMZ | Riesgos naturales | Servicio Hidrográfico y Oceanográfico de la Armada (SHOA) | 0 | Sin carga |
| 161 | Catálogo histórico de sismicidad | Riesgos naturales | Centro Sismológico Nacional, Universidad de Chile | 0 | Sin carga |
| 162 | Formas de onda y metadatos de estaciones sísmicas y GNSS | Riesgos naturales | Centro Sismológico Nacional, Universidad de Chile | 0 | Sin carga |
| 163 | Amenaza, riesgo de incendios forestales y zonas de interfaz | Riesgos naturales | CONAF | 0 | Sin carga |
| 164 | Cartografía geológica y de peligros geológicos y volcánicos (SIG) | Riesgos naturales | SERNAGEOMIN | 0 | Sin carga |
| 165 | Encuesta Nacional Urbana de Seguridad Ciudadana (ENUSC) | Seguridad y justicia | INE / Subsecretaría de Prevención del Delito | 0 | Sin carga |
| 166 | Estadísticas delictuales: denuncias, detenciones y casos policiales | Seguridad y justicia | Subsecretaría de Prevención del Delito – CEAD | 0 | Sin carga |
| 167 | Víctimas de homicidios consumados (base con variables del informe) | Seguridad y justicia | Subsecretaría de Prevención del Delito | 0 | Sin carga |
| 168 | Estadísticas de causas, delitos y términos del Ministerio Público | Seguridad y justicia | Fiscalía de Chile | 0 | Sin carga |
| 169 | Microdatos y estadísticas judiciales (causas, audiencias y duración) | Seguridad y justicia | Poder Judicial / CAPJ | 0 | Sin carga |
| 170 | Población penitenciaria, ingresos y egresos por subsistema | Seguridad y justicia | Gendarmería de Chile | 0 | Sin carga |
| 171 | Cantidad de delitos y faltas investigadas (PDI) | Seguridad y justicia | Policía de Investigaciones | 0 | Sin carga |
| 172 | Estadísticas policiales y judiciales integradas | Seguridad y justicia | INE | 0 | Sin carga |
| 173 | Sistema Informático de Internos (extractos anonimizados) | Seguridad y justicia | Gendarmería de Chile | 0 | Sin carga |
| 174 | Sistema Informático para la Reinserción Social (extractos anonimizados) | Seguridad y justicia | Gendarmería de Chile | 0 | Sin carga |
| 175 | Sistema Informático Medio Libre (extractos anonimizados) | Seguridad y justicia | Gendarmería de Chile | 0 | Sin carga |
| 176 | Encuesta Nacional de Empleo (ENE) | Trabajo y previsión | INE | 0 | Sin carga |
| 177 | Encuesta Suplementaria de Ingresos (ESI) | Trabajo y previsión | INE | 0 | Sin carga |
| 178 | Encuesta Laboral (ENCLA) | Trabajo y previsión | Dirección del Trabajo / INE | 0 | Sin carga |
| 179 | Encuesta de Protección Social (EPS), bases innominadas | Trabajo y previsión | Subsecretaría de Previsión Social | 0 | Sin carga |
| 180 | Accidentes del trabajo y enfermedades profesionales (estadísticas) | Trabajo y previsión | SUSESO | 0 | Sin carga |
| 181 | Índices de Remuneraciones y Costos Laborales | Trabajo y previsión | INE | 0 | Sin carga |
| 182 | Registros de fiscalizaciones y multas laborales: detalle no publicado | Trabajo y previsión | Dirección del Trabajo | 0 | Sin carga |
| 183 | Registro de organizaciones sindicales: detalle no publicado | Trabajo y previsión | Dirección del Trabajo | 0 | Sin carga |
| 184 | Registros de negociación colectiva y huelgas: detalle no publicado | Trabajo y previsión | Dirección del Trabajo | 0 | Sin carga |
| 185 | Registros de capacitación, franquicia tributaria e intermediación laboral: detalle no publicado | Trabajo y previsión | SENCE | 0 | Sin carga |
| 186 | Pensionados por retiro programado, microdatos disociados | Trabajo y previsión | Superintendencia de Pensiones | 0 | Sin carga |
| 187 | Pensiones pagadas del antiguo sistema de reparto | Trabajo y previsión | Superintendencia de Pensiones | 0 | Sin carga |
| 188 | Beneficiarios del Pilar Solidario, microdatos disociados | Trabajo y previsión | Superintendencia de Pensiones | 0 | Sin carga |
| 189 | Muestras de afiliados al Seguro de Cesantía | Trabajo y previsión | Superintendencia de Pensiones | 0 | Sin carga |
| 190 | EPS con Historia Previsional de Afiliados (HPA), datos innominados | Trabajo y previsión | Subsecretaría de Previsión Social / Superintendencia de Pensiones | 0 | Sin carga |
| 191 | SISESAT: registros de accidentes y enfermedades laborales, extractos | Trabajo y previsión | SUSESO | 0 | Sin carga |
| 192 | Encuesta de Presupuestos Familiares (EPF) | Economía y empresas | INE | 0 | Sin carga |
| 193 | Encuesta de Microemprendimiento (EME), bases Full y Empleo | Economía y empresas | Ministerio de Economía / INE | 0 | Sin carga |
| 194 | Encuesta Longitudinal de Empresas (ELE) | Economía y empresas | Ministerio de Economía / INE | 0 | Sin carga |
| 195 | Base de Datos Estadísticos (BDE): macroeconomía, precios y finanzas | Economía y empresas | Banco Central de Chile | 0 | Sin carga |
| 196 | Encuesta Financiera de Hogares (EFH; uso científico, sin uso comercial ni cesión) | Economía y empresas | Banco Central de Chile | 0 | Sin carga |
| 197 | Nóminas de empresas y personas jurídicas | Economía y empresas | SII | 0 | Sin carga |
| 198 | Estadísticas de empresas: ventas, trabajadores y remuneraciones | Economía y empresas | SII | [3](#vector-198) | SQLite |
| 199 | Estadísticas tributarias de personas naturales | Economía y empresas | SII | 0 | Sin carga |
| 200 | Estadísticas de declaraciones de renta — Formulario 22 | Economía y empresas | SII | 0 | Sin carga |
| 201 | Estadísticas de IVA y otros impuestos mensuales — Formulario 29 | Economía y empresas | SII | 0 | Sin carga |
| 202 | Estadísticas de impuestos — Formulario 50 | Economía y empresas | SII | 0 | Sin carga |
| 203 | Registro de importaciones (DIN) | Economía y empresas | Servicio Nacional de Aduanas | 0 | Sin carga |
| 204 | Registro de exportaciones (DUS) | Economía y empresas | Servicio Nacional de Aduanas | 0 | Sin carga |
| 205 | Balances y estados de resultados bancarios (TXT) | Economía y empresas | Comisión para el Mercado Financiero (CMF) | 0 | Sin carga |
| 206 | Reportes mensuales de información financiera bancaria (XLSX) | Economía y empresas | CMF | 0 | Sin carga |
| 207 | BEST+: series de bancos, valores y seguros | Economía y empresas | CMF | 0 | Sin carga |
| 208 | Estados financieros IFRS de emisores de valores (TXT) | Economía y empresas | CMF | 0 | Sin carga |
| 209 | Índice de Precios al Consumidor (IPC), series y tabulados | Economía y empresas | INE | 0 | Sin carga |
| 210 | Índice de Precios de Productor (IPP), series y tabulados | Economía y empresas | INE | 0 | Sin carga |
| 211 | Encuesta Mensual de Alojamiento Turístico (EMAT), tabulados | Economía y empresas | INE | 0 | Sin carga |
| 212 | Sistema Nacional de Información Municipal (SINIM): indicadores comunales | Municipios y territorio | SUBDERE | [11](#vector-212) | SQLite |
| 213 | Balances de Ejecución Presupuestaria Municipal (BEP), compilado nacional | Municipios y territorio | SUBDERE – SINIM | 0 | Sin carga |
| 214 | Encuesta de Realidad Tecnológica Municipal | Municipios y territorio | SUBDERE – SINIM | 0 | Sin carga |
| 215 | Gastos mensuales y pasivos trimestrales municipales | Municipios y territorio | SUBDERE – SINIM / municipalidades | 0 | Sin carga |
| 216 | División Político Administrativa: regiones, provincias y comunas | Municipios y territorio | SUBDERE / IDE Chile / INE / IGM / DIFROL | 0 | Sin carga |
| 217 | Localidades aisladas y no aisladas | Municipios y territorio | SUBDERE | 0 | Sin carga |
| 218 | Matriz de Bienestar Humano Territorial | Municipios y territorio | SUBDERE | [7](#vector-218) | SQLite |
| 219 | Proyectos de inversión SUBDERE georreferenciados | Municipios y territorio | SUBDERE | 0 | Sin carga |
| 220 | Patentes comerciales, industriales y de alcoholes: extractos municipales no publicados | Municipios y territorio | Municipalidad correspondiente (Rentas, DOM o Tránsito) | 0 | Sin carga |
| 221 | Permisos de edificación: registros de las direcciones de obras municipales | Municipios y territorio | Municipalidad correspondiente (Rentas, DOM o Tránsito) | 0 | Sin carga |
| 222 | Recepciones finales de obras: registros municipales | Municipios y territorio | Municipalidad correspondiente (Rentas, DOM o Tránsito) | 0 | Sin carga |
| 223 | Permisos de circulación: extractos municipales detallados | Municipios y territorio | Municipalidad correspondiente (Rentas, DOM o Tránsito) | 0 | Sin carga |
| 224 | Precios mayoristas de frutas y hortalizas | Agricultura | ODEPA | 0 | Sin carga |
| 225 | Precios al consumidor de alimentos | Agricultura | ODEPA | 0 | Sin carga |
| 226 | Comercio exterior silvoagropecuario | Agricultura | ODEPA / Servicio Nacional de Aduanas | 0 | Sin carga |
| 227 | Catastro frutícola | Agricultura | CIREN / ODEPA | 0 | Sin carga |
| 228 | VIII Censo Nacional Agropecuario y Forestal 2021: Actividad Silvoagropecuaria y Hogar Agrícola | Agricultura | INE | 0 | Sin carga |
| 229 | Tratamientos antimicrobianos y antiparasitarios en salmonicultura | Pesca y acuicultura | SERNAPESCA | 0 | Sin carga |
| 230 | Mortalidades de centros de engorda de salmones | Pesca y acuicultura | SERNAPESCA | 0 | Sin carga |
| 231 | Escapes históricos de salmónidos de centros de cultivo | Pesca y acuicultura | SERNAPESCA | 0 | Sin carga |
| 232 | Cosechas de salmónidos de centros de engorda | Pesca y acuicultura | SERNAPESCA | 0 | Sin carga |
| 233 | Capacidad instalada de generación eléctrica | Energía | CNE | 0 | Sin carga |
| 234 | Balance Nacional y Regional de Energía | Energía | Ministerio de Energía / CNE | 0 | Sin carga |
| 235 | Precios de combustibles y kerosene (conjuntos de Energía Abierta) | Energía | CNE / Bencina en Línea | 0 | Sin carga |
| 236 | Estadísticas fiscales: operaciones, deuda, erogaciones y empleo público | Finanzas públicas y compras | DIPRES | 0 | Sin carga |
| 237 | Ley de Presupuestos: presupuesto inicial y vigente | Finanzas públicas y compras | DIPRES | 0 | Sin carga |
| 238 | Ejecución presupuestaria del Gobierno Central | Finanzas públicas y compras | DIPRES | 0 | Sin carga |
| 239 | Ejecución presupuestaria de gobiernos regionales | Finanzas públicas y compras | DIPRES | 0 | Sin carga |
| 240 | Mercado Público: órdenes de compra, licitaciones y convenios | Finanzas públicas y compras | ChileCompra | 0 | Sin carga |
| 241 | Presupuesto Abierto: transacciones de gasto público | Finanzas públicas y compras | DIPRES | 0 | Sin carga |
| 242 | Transferencias del Registro Central de Colaboradores del Estado — Ley 19.862 | Finanzas públicas y compras | Subsecretaría de Hacienda | 0 | Sin carga |
| 243 | Resultados electorales históricos | Gobierno y elecciones | SERVEL | 0 | Sin carga |
| 244 | Estadísticas del padrón, participación, candidaturas y partidos | Gobierno y elecciones | SERVEL | 0 | Sin carga |
| 245 | Audiencias de lobby, viajes, donativos y sujetos activos/pasivos | Gobierno y elecciones | Consejo para la Transparencia (CPLT) | 0 | Sin carga |
| 246 | Declaraciones de Intereses y Patrimonio (InfoProbidad) | Gobierno y elecciones | CPLT / Contraloría General de la República | 0 | Sin carga |
| 247 | Estudio Nacional de Transparencia | Gobierno y elecciones | CPLT | 0 | Sin carga |
| 248 | Estudio Nacional de Funcionarios Públicos | Gobierno y elecciones | CPLT | 0 | Sin carga |
| 249 | Encuesta Nacional de Innovación en Empresas | Ciencia, cultura y telecomunicaciones | INE / Ministerio de Ciencia | 0 | Sin carga |
| 250 | Encuesta sobre Gasto y Personal en Investigación y Desarrollo | Ciencia, cultura y telecomunicaciones | INE / Ministerio de Ciencia | 0 | Sin carga |
| 251 | Encuesta Nacional de Participación Cultural y Comportamiento Lector | Ciencia, cultura y telecomunicaciones | Ministerio de las Culturas / INE | 0 | Sin carga |
| 252 | Registro Nacional de Agentes Culturales, Artísticos y Patrimoniales, base pública | Ciencia, cultura y telecomunicaciones | Ministerio de las Culturas | 0 | Sin carga |
| 253 | Conexiones y tráfico de internet fijo y móvil | Ciencia, cultura y telecomunicaciones | SUBTEL | 0 | Sin carga |
| 254 | Líneas, abonados y tráfico de telefonía fija y móvil | Ciencia, cultura y telecomunicaciones | SUBTEL | 0 | Sin carga |
| 255 | Series REM Población Bajo Control (Serie P) | Salud | MINSAL — DEIS | 0 | Sin carga |
| 256 | Defunciones por semana epidemiológica, sexo, grupo de edad y región | Salud | MINSAL — DEIS | 0 | Sin carga |
| 257 | Directorio de establecimientos de salud vigentes | Salud | MINSAL — DEIS | 0 | Sin carga |
| 258 | Encuesta Nacional de Calidad de Vida y Salud (ENCAVI) | Salud | MINSAL | 0 | Sin carga |
| 259 | Encuesta Nacional de Salud, Sexualidad y Género (ENSSEX) | Salud | MINSAL | 0 | Sin carga |
| 260 | Sistema de Información Territorial en Salud (SITS): visores de mapas e indicadores | Salud | MINSAL | 0 | Sin carga |
| 261 | Establecimientos de salud de Chile: cobertura georreferenciada, febrero de 2026 | Salud | MINSAL — DEIS / IDE MINSAL | [7](#vector-261) | SQLite |
| 262 | Sectorización de CESFAM y población asignada por sector: extractos y cartografía existentes | Salud | Servicio de Salud o municipalidad administradora del CESFAM | 0 | Sin carga |
| 263 | Catastro Nacional de Campamentos 2024: polígonos | Vivienda y urbanismo | MINVU | 0 | Sin carga |
| 264 | Catastro Nacional de Campamentos 2022: base y polígonos | Vivienda y urbanismo | MINVU | 0 | Sin carga |
| 265 | Catastro Nacional de Campamentos 2018–2019: capa Catastro 2019 | Vivienda y urbanismo | MINVU | 0 | Sin carga |
| 266 | Déficit habitacional cuantitativo y cualitativo 2024: Censo y Casen | Vivienda y urbanismo | MINVU — Centro de Estudios, Ciudad y Territorio | 0 | Sin carga |
| 267 | Visor de déficit habitacional por comuna y manzana censal | Vivienda y urbanismo | MINVU — Centro de Estudios, Ciudad y Territorio | 0 | Sin carga |
| 268 | Déficit habitacional cuantitativo 2023 por zona y entidad censal: cobertura basada en Censo 2017 | Vivienda y urbanismo | MINVU — Centro de Estudios, Ciudad y Territorio | 0 | Sin carga |
| 269 | Visor interactivo de indicadores habitacionales comunales del CECT | Vivienda y urbanismo | MINVU — Centro de Estudios, Ciudad y Territorio | 0 | Sin carga |
| 270 | Visor de catastros de viviendas y condominios sociales | Vivienda y urbanismo | MINVU | 0 | Sin carga |
| 271 | Áreas Funcionales de las Ciudades: delimitación basada en metodología OCDE | Vivienda y urbanismo | MINVU | 0 | Sin carga |
| 272 | Plan Comunal de Salud de Arauco 2024 (tablas en PDF) | Salud | Municipalidad de Arauco, Departamento de Salud | 0 | Sin carga |
| 273 | Plan de Salud Comunal de Calle Larga 2025 (PDF; por confirmar) | Salud | Municipalidad de Calle Larga | 0 | Sin carga |
| 274 | PLADECO de Casablanca 2022–2030 (tablas en PDF) | Municipios y territorio | Municipalidad de Casablanca | 0 | Sin carga |
| 275 | PLADECO de Cochrane 2020–2026 (PDF; enlace por confirmar) | Municipios y territorio | Municipalidad de Cochrane | 0 | Sin carga |
| 276 | Población por unidades vecinales propuestas y sectores de El Quisco 2025 (tablas en PDF) | Municipios y territorio | Municipalidad de El Quisco | 0 | Sin carga |
| 277 | PLADECO de La Cruz: diagnóstico socioeconómico (datos en PDF) | Municipios y territorio | Municipalidad de La Cruz | 0 | Sin carga |
| 278 | Estudio de Equipamiento Comunal de La Florida 2023 (tablas en PDF) | Municipios y territorio | Municipalidad de La Florida | 0 | Sin carga |
| 279 | Plan de Salud de La Florida 2025 (PDF) | Salud | Municipalidad de La Florida / Servicio de Salud Metropolitano Sur Oriente | 0 | Sin carga |
| 280 | Informe Ejecutivo del CESFAM José Alvo 2024 (tablas en PDF) | Salud | Corporación Municipal de La Florida (COMUDEF), CESFAM José Alvo | 0 | Sin carga |
| 281 | PLADECO de La Granja 2021–2025: hogares RSH por unidad vecinal (tablas en PDF) | Municipios y territorio | Municipalidad de La Granja | 0 | Sin carga |
| 282 | Plan de Salud de La Granja 2025 (tablas en PDF) | Salud | Municipalidad de La Granja / Servicio de Salud Metropolitano Sur Oriente | 0 | Sin carga |
| 283 | Plan de Salud de La Pintana 2025 (PDF) | Salud | Municipalidad de La Pintana / Servicio de Salud Metropolitano Sur Oriente | 0 | Sin carga |
| 284 | Estudio del PRC de La Reina: población por unidad vecinal (PDF; por confirmar) | Municipios y territorio | Municipalidad de La Reina / MINVU (atribución del listado) | 0 | Sin carga |
| 285 | Plan de Salud Comunal de La Serena 2026 (PDF; por confirmar) | Salud | Corporación Municipal de La Serena (atribución del listado) | 0 | Sin carga |
| 286 | Programa de Salud Municipal de Lampa 2026 (tablas en PDF) | Salud | Corporación Municipal de Lampa | 0 | Sin carga |
| 287 | Plan de Salud Comunal de Las Cabras 2026 (tablas y gráficos en PDF) | Salud | Municipalidad de Las Cabras / CESFAM Las Cabras | 0 | Sin carga |
| 288 | Centros Comunitarios de Las Condes 2025 (PDF; tabla poblacional por confirmar) | Municipios y territorio | Municipalidad de Las Condes | 0 | Sin carga |
| 289 | Diagnóstico del PLADECO de Macul 2020–2026 (PDF; por confirmar) | Municipios y territorio | Municipalidad de Macul | 0 | Sin carga |
| 290 | Perfil Comunal de Macul 2019 (tablas en PDF) | Municipios y territorio | Municipalidad de Macul | 0 | Sin carga |
| 291 | Plan de Salud Comunal de Maipú 2026 (tablas en PDF) | Salud | Municipalidad de Maipú | 0 | Sin carga |
| 292 | PLADECO de Ñuñoa 2022–2028 (tablas en PDF) | Municipios y territorio | Municipalidad de Ñuñoa | 0 | Sin carga |
| 293 | Plan de Salud Comunal de Osorno 2025–2028 (tablas en PDF) | Salud | Municipalidad de Osorno, Departamento de Salud Municipal (DESMO) | 0 | Sin carga |
| 294 | Plan de Salud Comunal de Paine 2026 (tablas y gráficos en PDF) | Salud | Municipalidad de Paine, Departamento de Salud | 0 | Sin carga |
| 295 | PLADECO de Pencahue 2019–2026 (PDF) | Municipios y territorio | Municipalidad de Pencahue / Gobierno Regional del Maule | 0 | Sin carga |
| 296 | Variación de población por unidad vecinal de Providencia, memoria PRC 2007 (tablas en PDF) | Municipios y territorio | Municipalidad de Providencia | 0 | Sin carga |
| 297 | Portal de Datos Abiertos de Puente Alto: Censo 2017 y matrícula (visor; descarga por confirmar) | Municipios y territorio | Municipalidad de Puente Alto | 0 | Sin carga |
| 298 | Plan de Salud Comunal de Puente Alto 2026–2028 (tablas en PDF) | Municipios y territorio | Corporación Municipal de Puente Alto | 0 | Sin carga |
| 299 | PLADECO Quilpué 2024–2029, resumen ejecutivo (estadísticas en PDF) | Municipios y territorio | Municipalidad de Quilpué | 0 | Sin carga |
| 300 | Plan Comunal de Reducción del Riesgo de Desastres de Quinta Normal 2025 (PDF; datos por unidad vecinal por verificar) | Municipios y territorio | Municipalidad de Quinta Normal / SENAPRED PRRD | 0 | Sin carga |
| 301 | PLADECO Recoleta 2020–2026: Tomo I, caracterización comunal (tablas en PDF) | Municipios y territorio | Municipalidad de Recoleta | 0 | Sin carga |
| 302 | Plan de Salud Comunal de Requínoa 2024 (tablas en PDF) | Municipios y territorio | Municipalidad de Requínoa | 0 | Sin carga |
| 303 | Plan de Salud Comunal de Río Negro 2026 (tablas en PDF) | Municipios y territorio | Municipalidad de Río Negro | 0 | Sin carga |
| 304 | Estrategia Energética Local de Romeral: habitantes por distrito censal (tablas en PDF) | Municipios y territorio | Municipalidad de Romeral / Comuna Energética | 0 | Sin carga |
| 305 | Plan de Salud Comunal de San Bernardo 2025 (tablas en PDF) | Municipios y territorio | Municipalidad de San Bernardo / CORSABER | 0 | Sin carga |
| 306 | Diagnóstico Comunal PLADECO San Miguel 2019–2024 (PDF; descarga por confirmar) | Municipios y territorio | Municipalidad de San Miguel | 0 | Sin carga |
| 307 | Plan de Salud Comunal de San Pedro de Atacama 2025–2028 (tablas en PDF) | Municipios y territorio | Municipalidad de San Pedro de Atacama | 0 | Sin carga |
| 308 | Visor Interactivo Censo 2024 de Santiago por sectores (descarga por confirmar) | Municipios y territorio | Municipalidad de Santiago — Observatorio Santiago | 0 | Sin carga |
| 309 | Estadísticas comunales históricas de Santiago, censos 1940–2024 (archivos por confirmar) | Municipios y territorio | Municipalidad de Santiago — Observatorio Santiago | 0 | Sin carga |
| 310 | Plan de Salud Comunal de Talagante 2025 (tablas en PDF) | Municipios y territorio | Municipalidad de Talagante | 0 | Sin carga |
| 311 | PLADECO Talca 2024–2028 (tablas en PDF) | Municipios y territorio | Municipalidad de Talca | 0 | Sin carga |
| 312 | PLADECO Temuco 2020–2024, resumen ejecutivo (tablas en PDF) | Municipios y territorio | Municipalidad de Temuco | 0 | Sin carga |
| 313 | PLADECO Valparaíso 2020–2030, tercera edición 2025 (tablas en PDF) | Municipios y territorio | Municipalidad de Valparaíso | 0 | Sin carga |
| 314 | PLADECO Villa Alegre 2022–2025 (tablas en PDF) | Municipios y territorio | Municipalidad de Villa Alegre | 0 | Sin carga |
| 315 | Plan de Salud Comunal de Villa Alemana 2026–2028 (tablas en PDF) | Municipios y territorio | Corporación Municipal de Villa Alemana | 0 | Sin carga |
| 316 | Tablas territoriales, poblacionales y de vivienda por sectores de Viña del Mar (17 PDF) | Municipios y territorio | Municipalidad de Viña del Mar | 0 | Sin carga |
| 317 | Estadísticas comunales de Vitacura (tablas en PDF) | Municipios y territorio | Municipalidad de Vitacura | 0 | Sin carga |
| 318 | PLADECO, PRC, planes de salud y estadísticas por unidad vecinal o barrio: documentos/extractos municipales no publicados | Municipios y territorio | Municipalidad correspondiente | 0 | Sin carga |
| 319 | Nivel socioeconómico y de salud de las comunas de Chile: IDSE e indicadores (tablas en PDF) | Salud | Observatorio Chileno de Salud Pública — OCHISAP | 0 | Sin carga |
| 320 | Índice Socio-Material Territorial (ISMT) y paquete de cálculo ismtchile | Pobreza y temas sociales | Observatorio de Ciudades UC (OCUC) | 0 | Sin carga |
| 321 | Población por manzana censal del Censo 2017: publicación IDE OCUC | Población | Observatorio de Ciudades UC / INE | 0 | Sin carga |
| 322 | Distribución socioeconómica por manzana del Área Metropolitana de Santiago 2012 | Pobreza y temas sociales | Observatorio de Ciudades UC / fuente INE | 0 | Sin carga |
| 323 | Índice de Déficit de Ciudad: resultados y metodología (tablas y mapas en PDF) | Vivienda y urbanismo | CNDT / Observatorio de Ciudades UC | 0 | Sin carga |
| 324 | Encuestas Origen–Destino de Viajes en Hogares (EOD-H): Biblioteca Digital SECTRA | Transporte público y movilidad | MTT — SECTRA | 0 | Sin carga |
| 325 | EOD recientes de Talca–Maule, Vilcún e Iquique–Alto Hospicio: antecedentes disponibles de estudios, con Iquique–Alto Hospicio en desarrollo | Transporte público y movilidad | MTT — SECTRA / Gobierno Regional de Tarapacá | 0 | Sin carga |
| 326 | Reporte de Movilidad UC: síntesis EOD Gran Santiago 1991, 2001 y 2012 (visor) | Transporte público y movilidad | Pontificia Universidad Católica / fuente SECTRA | 0 | Sin carga |
| 327 | III Estudio Nacional de la Discapacidad / ENDIDE 2022 | Pobreza y temas sociales | Desarrollo Social y Familia / SENADIS / SENAMA | 0 | Sin carga |
| 328 | Índice de Prioridad Social de Comunas de la Región Metropolitana 2024 (tablas en PDF) | Pobreza y temas sociales | SEREMI de Desarrollo Social y Familia Metropolitana | 0 | Sin carga |
| 329 | Fichas Comunales de Salud de la Región del Biobío 2024: 33 comunas (tablas en PDF) | Salud | SEREMI de Salud del Biobío | 0 | Sin carga |
| 330 | Líneas de base de medio humano de proyectos EIA: sistema de consulta por proyecto | Medio ambiente | Servicio de Evaluación Ambiental | 0 | Sin carga |
| 331 | Estadísticas de personas naturales contribuyentes | Economía y empresas | SII | 0 | Sin carga |
| 332 | Portal de Datos Abiertos del Registro Civil: inscripciones y actuaciones (descarga por confirmar) | Población | Servicio de Registro Civil e Identificación | 0 | Sin carga |
| 333 | Estadísticas con enfoque de género del Registro Civil (acceso por confirmar) | Población | Servicio de Registro Civil e Identificación | 0 | Sin carga |
| 334 | Estadísticas globales del padrón electoral desde 2012 | Gobierno y elecciones | SERVEL | 0 | Sin carga |
| 335 | Padrón Electoral Definitivo de las elecciones 2025, territorio nacional | Gobierno y elecciones | SERVEL | 0 | Sin carga |
| 336 | Resultados electorales históricos: padrón y votación | Gobierno y elecciones | SERVEL | 0 | Sin carga |
| 337 | Anuario Estadístico de Movilidad Humana en Chile 2024 (tablas en PDF) | Población | Servicio Jesuita a Migrantes | 0 | Sin carga |
| 338 | Residencias temporales: solicitudes acogidas y resueltas | Población | Servicio Nacional de Migraciones | 0 | Sin carga |
| 339 | Residencias definitivas: solicitudes acogidas y resueltas | Población | Servicio Nacional de Migraciones | 0 | Sin carga |
| 340 | Solicitudes de refugio formalizadas, reconocidas y rechazadas | Población | Servicio Nacional de Migraciones | 0 | Sin carga |
| 341 | Minutas demográficas por comuna y nacionalidad, Censo 2024 (reportes) | Población | Servicio Nacional de Migraciones | 0 | Sin carga |
| 342 | Reporte Estadístico N°4: población extranjera y NNA (tablas en PDF) | Población | Servicio Nacional de Migraciones | 0 | Sin carga |
| 343 | SINIM: datos municipales de demografía, RSH, salud y educación | Municipios y territorio | SUBDERE — SINIM | 0 | Sin carga |
| 344 | SINIM: ficha comunal | Municipios y territorio | SUBDERE — SINIM | 0 | Sin carga |
| 345 | Localidades aisladas y asentamientos rurales: clasificación comunal (capas y tablas en PDF) | Municipios y territorio | SUBDERE | 0 | Sin carga |
| 346 | Sufragio: base histórica electoral y población adulta (consulta web) | Gobierno y elecciones | Sufragio.cl | 0 | Sin carga |
| 347 | Número de afiliados al sistema previsional por comuna (tabla HTML) | Trabajo y previsión | Superintendencia de Pensiones | [1](#vector-347) | SQLite |
| 348 | Prestaciones del Seguro de Cesantía aceptadas por sexo y comuna | Trabajo y previsión | Superintendencia de Pensiones | 0 | Sin carga |
| 349 | Cotizantes AFP y beneficiarios PGU / Pilar Solidario (estadísticas) | Trabajo y previsión | Superintendencia de Pensiones | 0 | Sin carga |
| 350 | Cartera anual de beneficiarios ISAPRE a nivel comunal | Salud | Superintendencia de Salud | [3](#vector-350) | SQLite |
| 351 | Cartera mensual de beneficiarios ISAPRE (tabulados) | Salud | Superintendencia de Salud | 0 | Sin carga |
| 352 | Catastro Nacional de Campamentos 2024–2025 — TECHO | Vivienda y urbanismo | TECHO-Chile | 0 | Sin carga |
| 353 | Planificación Estratégica CESFAM Pudahuel Poniente 2026–2028 (documento PDF, referencia sin confirmar) | Salud | Universidad de Chile — repositorio | 0 | Sin carga |
| 354 | Anexo de evaluación del bienestar infantil urbano por zona censal (ZIP, referencia sin confirmar) | Pobreza y temas sociales | Universidad de Chile — repositorio | 0 | Sin carga |
| 355 | Calidad de vida en ciudades pequeñas chilenas: Coelemu (artículo con tablas en PDF) | Municipios y territorio | Revista Tiempo y Espacio — Universidad del Bío-Bío | 0 | Sin carga |
| 356 | Índices de movilidad comunal durante cuarentenas locales (2020) | Transporte público y movilidad | Universidad del Desarrollo — Instituto de Data Science; archivo MinCiencia / Observa | 0 | Sin carga |
| 357 | WorldPop: distribución de población de Chile, colección 2015–2030 R2025A (GeoTIFF; enlace 2025) | Población | WorldPop — University of Southampton | 0 | Sin carga |
| 358 | WorldPop: estructura de edad y sexo de Chile, colección 2015–2030 (100 m; enlace 2025) | Población | WorldPop — University of Southampton | [8](#vector-358) | SQLite |
| 359 | WorldPop: conteos de población de Chile 2000–2020 (enlace a edición 2020, 1 km) | Población | WorldPop / CIESIN | 0 | Sin carga |
| 360 | WorldPop: densidad de población de Chile (colección histórica; enlace 2020, 1 km) | Población | WorldPop / CIESIN | 0 | Sin carga |
| 361 | Población comunal de Chile 1952–2024: serie histórica armonizada | Población | Nicolás Álamos — Zenodo | [9](#vector-361) | SQLite |
| 362 | GlobPOP v2.0: población global 1990–2022, con cobertura de Chile | Población | Luling Liu y colaboradores — Beijing Normal University / Zenodo | 0 | Sin carga |
| 363 | Previsión de salud por comuna y unidad vecinal: personas del RSH afiliadas a FONASA o Isapre según tramo CSE (junio de 2026) | Salud | Ministerio de Desarrollo Social y Familia — BIDAT | [4](#vector-363) | SQLite |
| 364 | Dependencia funcional por comuna y unidad vecinal: personas del RSH con dependencia moderada o postración, por CSE (octubre de 2026) | Salud | Ministerio de Desarrollo Social y Familia — BIDAT | [4](#vector-364) | SQLite |
| 365 | Discapacidad registrada por comuna y unidad vecinal: personas del RSH presentes en el RND, por CSE (diciembre de 2025) | Salud | Ministerio de Desarrollo Social y Familia — BIDAT, con datos del Registro Nacional de Discapacidad | [2](#vector-365) | SQLite |
| 366 | Base de Personas Cuidadoras (BPC): estadísticas mensuales por comuna (enero–noviembre de 2026) | Salud | Ministerio de Desarrollo Social y Familia — BIDAT | 0 | Sin carga |
| 367 | Establecimientos de óptica y salas de venta de lentes por comuna — MIDAS (julio de 2026) | Salud | Ministerio de Salud — MIDAS / Subsecretaría de Salud Pública | 0 | Sin carga |
| 368 | Sistema de Registro de Animales Mordedores (SIRAM): notificaciones y tasas por comuna del establecimiento | Salud | MINSAL — MIDAS / DIPOL; publicación de SEREMI de Salud de Atacama | 0 | Sin carga |
| 369 | Centros Diurnos del Adulto Mayor: directorio por comuna (2025) | Salud | Servicio Nacional del Adulto Mayor (SENAMA) | [2](#vector-369) | SQLite |
| 370 | Organismos ejecutores del programa Cuidados Domiciliarios de SENAMA (tabla comunal en PDF) | Salud | Servicio Nacional del Adulto Mayor (SENAMA) | 0 | Sin carga |
| 371 | Farmacias comunales de Quillota: inscritos, medicamentos y finanzas (2016–2023) | Salud | Municipalidad de Quillota — Departamento de Salud Municipal | 0 | Sin carga |
| 372 | Farmacia en tu Barrio de Quillota: operativos y beneficiarios por unidad vecinal (2022–2024) | Salud | Municipalidad de Quillota — Departamento de Salud Municipal | 0 | Sin carga |
| 373 | Plan Comunal de Salud de Providencia 2026: diagnóstico e indicadores sanitarios (tablas en PDF) | Salud | Corporación de Desarrollo Social de Providencia | 0 | Sin carga |
| 374 | Plan de Salud de San Miguel 2026: diagnóstico e indicadores sanitarios (tablas en PDF) | Salud | Corporación Municipal de San Miguel — Dirección de Salud | 0 | Sin carga |
| 375 | Plan de Salud Comunal de Valdivia 2023–2024: indicadores y diagnóstico sanitario (tablas en PDF) | Salud | Municipalidad de Valdivia — Departamento de Salud Municipal | 0 | Sin carga |
| 376 | COVID-19: casos acumulados e incidencia por comuna (productos 1, 2, 6 y 18) | Salud | Ministerio de Salud; publicación y archivo: Ministerio de Ciencia / Observa | 0 | Sin carga |
| 377 | COVID-19: casos por semana de inicio de síntomas y condición de notificación (productos 15 y 45) | Salud | Ministerio de Salud; publicación y archivo: Ministerio de Ciencia / Observa | 0 | Sin carga |
| 378 | COVID-19: casos activos y casos actuales por comuna (productos 19 y 25) | Salud | Ministerio de Salud; publicación y archivo: Ministerio de Ciencia / Observa | 0 | Sin carga |
| 379 | COVID-19: positividad de exámenes PCR por comuna (productos 55 y 65) | Salud | MINSAL; ICOVID Chile y Fundación Ciencia & Vida, según producto; archivo MinCiencia / Observa | 0 | Sin carga |
| 380 | COVID-19: intensidad de testeo PCR por 1.000 habitantes y comuna (producto 68) | Salud | ICOVID Chile, MINSAL y MinCiencia; archivo Observa | 0 | Sin carga |
| 381 | COVID-19: personas notificadas con PCR positivo y cobertura de testeo (productos 63 y 66) | Salud | MINSAL — Epidemiología; procesamiento Fundación Ciencia & Vida; archivo MinCiencia / Observa | 0 | Sin carga |
| 382 | COVID-19: proporción de testeo por búsqueda activa de casos (BAC), por comuna (producto 64) | Salud | MINSAL — Epidemiología; procesamiento Fundación Ciencia & Vida; archivo MinCiencia / Observa | 0 | Sin carga |
| 383 | COVID-19: oportunidad de notificación y trazabilidad comunal (productos 67, 93 y 94) | Salud | MINSAL — Epidemiología; procesamiento Fundación Ciencia & Vida en DP67; archivo MinCiencia / Observa | 0 | Sin carga |
| 384 | COVID-19: vacunación por comuna de residencia, dosis, fecha y edad (productos 80 y 81) | Salud | MINSAL — DEIS; archivo MinCiencia / Observa | 0 | Sin carga |
| 385 | COVID-19: cuarentenas y etapas del Plan Paso a Paso por comuna (productos 29 y 74) | Salud | MINSAL / Gobierno de Chile; archivo MinCiencia / Observa; contribuciones documentadas en DP29 | 0 | Sin carga |
| 386 | COVID-19: semáforo de circulación viral en aguas servidas de San Pedro de la Paz (producto 86) | Salud | MiDaS / Pontificia Universidad Católica de Chile y Universidad Católica de la Santísima Concepción; iniciativa Seremi de Ciencia Macrozona Centro Sur; archivo MinCiencia / Observa | 0 | Sin carga |
| 387 | Red Agrometeorológica de INIA: datos observados por estación con comuna identificada | Clima | Instituto de Investigaciones Agropecuarias (INIA) y redes colaboradoras | 0 | Sin carga |
