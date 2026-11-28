# Datos, procedencia y validación

Fuente: [World Bank Data360 API](https://data360.worldbank.org/en/api), distribución de indicadores FAO. Las respuestas de `raw/` conservan observaciones, fecha UTC, URLs, conteos por país y conteo agregado de la descarga original del **2/11/2026 UTC**. La actualización es separada y no sobrescribe estos archivos.

## Indicadores

| Original | Indicador / nombre oficial | Frecuencia | Unidad y multiplicador |
| --- | --- | --- | --- |
| `inflacion_alimentos.json` | FAO_CP_23014 / Food price inflation | Mensual; inflación alimentaria interanual, observada mensualmente | PT: porcentaje, UNIT_MULT=0 |
| `costo_dieta_saludable.json` | FAO_CAHD_7004 / Cost of a healthy diet (PPP dollar per person per day) | Anual | XDC_PS_D: moneda local/persona/día; PPP_PS_D: dólar PPP/persona/día; UNIT_MULT=0 |
| `porcentaje_sin_acceso.json` | FAO_CAHD_7005 / Percentage of the population unable to afford a healthy diet (percent) | Anual | PT_POP: % de población, UNIT_MULT=0 |
| `personas_sin_acceso.json` | FAO_CAHD_7006 / Number of people unable to afford a healthy diet (million) | Anual, auxiliar | PS: personas, UNIT_MULT=6 → millones |

7004 admite moneda local aunque su nombre mencione PPP. Argentina solo tiene moneda local. 7006 queda como auxiliar y no determina la inclusión en la comparación de costo y porcentaje.

## Cobertura e integridad

Los originales contienen 2727 filas de inflación (303 por país, enero de 2001–marzo de 2026), 153 de costo (Argentina: 9 en moneda local; otros ocho países: 18, dos unidades × nueve años), 72 de porcentaje y 72 de personas sin acceso. Los tres indicadores anuales abarcan 2017–2025.

Se consultaron **nueve** países: Argentina, Bolivia, Brasil, Chile, Colombia, México, Paraguay, Perú y Uruguay. Los **ocho** presentes en accesibilidad son todos salvo Argentina. No representan a toda Latinoamérica.

`metadata/contraste_api.json` guarda la revisión del 28/11/2026 UTC. Se hicieron las 36 consultas país/indicador, paginadas con `top=100`, y los conteos y valores por clave coinciden con los originales en 36/36. Las consultas mensuales requieren cuatro páginas de 100, 100, 100 y 3 filas. Se conservaron los originales del 2/11. El script histórico solo pedía `skip=0`, pero los conteos completos guardados y el nuevo contraste verifican que estas descargas no quedaron truncadas. La nueva descarga pagina explícitamente y rechaza respuestas incompletas.

**Causa del desacuerdo notebook/CSV:** la prueba de API guardada en `prueba_filtro_anual` confirma que `timePeriodFrom=2017-01-01` excluye la cadena anual `2017`: devuelve 2018–2025, ocho filas de costo argentino. Para ocho países, perder un año reducía 72 filas a 64. La fuente incluye 2017; no es necesario recortarlo. Ahora se descarga sin filtros completos de fecha y se recorta el año numérico localmente.

La preparación valida todos los originales: unicidad país/período/unidad, frecuencia, formato de período, unidades, multiplicadores, valores numéricos finitos, porcentajes en [0,100], conteos de descarga y cobertura. El período de estudio es 2017–2025: se conservan exactamente 108 meses argentinos y nueve años anuales. El scatter usa el último año común completo de los ocho países: **2025**.

## Tablas preparadas

| CSV | Filas | Uso |
| --- | ---: | --- |
| `processed/argentina_inflacion.csv` | 108 | Inflación interanual, observaciones mensuales 2017–2025 |
| `processed/argentina_costo_dieta.csv` | 9 | Pesos corrientes por persona por día, 2017–2025 |
| `processed/latinoamerica_accesibilidad.csv` | 72 | Ocho países × nueve años, costo PPP, porcentaje y millones auxiliares |
| `processed/grafico3_comparacion.csv` | 8 | Tabla exacta del scatterplot, año común 2025 |

`processed/validacion.json` incluye hashes SHA-256 y fechas de cada original. Los CSV se reconstruyen con `python scripts/preparar_datos.py`; `python scripts/generar_pagina.py` reconstruye además la página. El notebook importa la misma función, sin descargar datos.

## Catálogo y metadatos

`metadata/catalogo.json` contiene la faceta completa de la consulta `searchv2` del 28/11/2026: **171 bases con indicadores indexados** (límite solicitado 1000; no alcanzado). No se afirma que esta cifra sea una constante o cubra bases sin indicadores indexados. La tabla de 15 bases del notebook es solo un extracto ordenado por cantidad de indicadores.

`metadata/indicadores.json` contiene nombres, unidades, periodicidad, definiciones y referencias de todos los indicadores de las dos bases: 3 en Consumer Prices (FAO_CP), 9 en Cost and Affordability of a Healthy Diet (FAO_CAHD). Se muestran íntegramente sus nombres en el notebook. Las consultas exactas están en `contraste_api.json`.

## Definiciones y límites

**PPP** (paridad de poder adquisitivo) expresa el costo en dólares internacionales para comparar capacidad de compra entre países. No es una conversión a dólares al tipo de cambio de mercado. El costo de la dieta estima la combinación local de alimentos más barata compatible con una dieta saludable de referencia. La serie en moneda local es nominal y se estima a partir de precios de referencia actualizados mediante índices de precios; no mide ingresos, consumo observado o poder adquisitivo por sí sola.

La **accesibilidad** compara el costo con los recursos disponibles para alimentación tras reservar los necesarios para otras necesidades básicas; usa distribuciones de ingresos para estimar la proporción de personas que no puede pagarlo. Este trabajo utiliza el indicador de la fuente y no estudia independientemente los ingresos ni demuestra su efecto causal. No equivale a prevalencia de hambre.

Referencias consultadas el 28/11/2026:

- [FAO: definiciones y métodos CoAHD](https://www.fao.org/in-action/coahd/methods/en).
- [Banco Mundial: catálogo Food Prices for Nutrition, versión 5.0 (julio de 2026)](https://datacatalog.worldbank.org/search/dataset/0061222/food-prices-for-nutrition-fpn). Documenta el uso de PPP de 2021 y la ausencia de indicadores PPP y de accesibilidad de Argentina por supuestos PPP no resueltos. Por eso se conserva esa ausencia y no se completa con cero ni estimaciones propias.
- [Banco Mundial: Food Prices for Nutrition DataHub](https://www.worldbank.org/en/brief/2022/03/01/foodpricesfornutrition).

Los metadatos originales indican licencia FAO CC BY-NC-SA 3.0 IGO y remiten a sus términos específicos; se mantiene la atribución. Estas series pueden revisarse en futuras ediciones. No se mezclan vintages ni se presupone estabilidad de la metodología histórica.

## Actualizar sin perder la descarga guardada

Ver el README principal. `python scripts/actualizar_datos.py` hace el contraste; con `--descargar` (o `node scripts/descargar_datos.mjs`) guarda candidatos completos en `data/updates/<fecha>/`. No se usan automáticamente en la entrega. Ante errores, el reporte los conserva, el proceso falla y los originales no se tocan. Una adopción posterior exige revisar las cuatro series como conjunto y volver a ejecutar preparación, notebook y generador.
