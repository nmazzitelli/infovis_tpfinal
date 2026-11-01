# Inflación alimentaria y acceso a una dieta saludable

Trabajo Práctico Final de Visualización de Información (2C 2026).

## Pregunta de investigación

> ¿Cómo afectó la inflación de los alimentos la posibilidad de acceder a una dieta saludable en Argentina y Latinoamérica?

El proyecto busca comparar la evolución de los precios de los alimentos con el costo y la accesibilidad de una dieta saludable. Argentina será el caso principal y se utilizarán otros países latinoamericanos como contexto regional.

## Objetivos

1. Explorar la API de [World Bank Data360](https://data360.worldbank.org/en/api) para conocer sus bases, indicadores y estructura.
2. Identificar y auditar indicadores comparables de inflación alimentaria y accesibilidad de una dieta saludable.
3. Desarrollar hasta tres visualizaciones, preferentemente interactivas, aptas para una nota periodística.
4. Construir una historia basada en los resultados y documentar sus fuentes, transformaciones y limitaciones.

## Fuentes e indicadores iniciales

Data360 funciona como catálogo y API. Para este proyecto se utilizarán principalmente datos producidos por la Organización de las Naciones Unidas para la Alimentación y la Agricultura (FAO) y el Banco Mundial.

| Base | Indicador | Descripción | Frecuencia |
| --- | --- | --- | --- |
| `FAO_CP` | `FAO_CP_23012` | Índice general de precios al consumidor | Mensual |
| `FAO_CP` | `FAO_CP_23013` | Índice de precios de alimentos | Mensual |
| `FAO_CP` | `FAO_CP_23014` | Inflación alimentaria interanual | Mensual |
| `FAO_CAHD` | `FAO_CAHD_7004` | Costo de una dieta saludable | Anual |
| `FAO_CAHD` | `FAO_CAHD_7005` | Población que no puede pagar una dieta saludable | Anual |
| `FAO_CAHD` | `FAO_CAHD_7006` | Cantidad de personas que no puede pagar una dieta saludable | Anual |

La selección definitiva dependerá de la cobertura, las unidades y los valores faltantes encontrados durante la auditoría.

## Alcance inicial

- **País protagonista:** Argentina.
- **Comparación regional tentativa:** Brasil, Chile, Uruguay, Paraguay, Bolivia, Perú, Colombia y México.
- **Período principal:** 2017-2025.
- **Detalle mensual de inflación:** 2020-2025.

## Visualizaciones tentativas

1. **Argentina en el tiempo:** precios generales frente a precios de alimentos.
2. **Argentina frente a la región:** comparación de la inflación alimentaria entre países.
3. **Consecuencia social:** evolución de la población que no puede pagar una dieta saludable.

Estas visualizaciones son hipótesis de trabajo. Su forma final se decidirá después de explorar y validar los datos.

## Metodología de trabajo

El proyecto seguirá estas etapas:

1. Exploración de la API y de los metadatos.
2. Descarga reproducible de datos crudos.
3. Auditoría de cobertura, unidades y valores faltantes.
4. Limpieza y transformación, sin modificar los archivos originales.
5. Análisis exploratorio.
6. Prototipado de visualizaciones.
7. Storytelling, validación y publicación.

Cada indicador tendrá documentados su productor, definición, unidad, frecuencia, cobertura y limitaciones. Los datos originales se conservarán separados de los datos procesados.

## Estructura prevista

```text
.
├── README.md
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── notebooks/
├── scripts/
├── site/
└── visualizaciones/
```

## Sitio

La versión publicada estará disponible en:

<https://nmazzitelli.github.io/infovis_tpfinal/>

El contenido de `site/` se despliega automáticamente mediante GitHub Actions cada vez que se actualiza la rama `main`.

## Estado

Proyecto en etapa de exploración y auditoría de datos.

