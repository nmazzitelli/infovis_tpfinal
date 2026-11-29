# Datos

Los datos se obtienen de la API de [World Bank Data360](https://data360.worldbank.org/en/api).

## Carpetas

- `raw/`: respuestas de la API, sin modificar las observaciones.
- `processed/`: CSV preparados para las visualizaciones.

## Indicadores

| Archivo original | Indicador | Contenido |
| --- | --- | --- |
| `inflacion_alimentos.json` | `FAO_CP_23014` | Inflación interanual de alimentos, observada mensualmente |
| `costo_dieta_saludable.json` | `FAO_CAHD_7004` | Costo diario de una dieta saludable |
| `porcentaje_sin_acceso.json` | `FAO_CAHD_7005` | Población que no puede pagar una dieta saludable |
| `personas_sin_acceso.json` | `FAO_CAHD_7006` | Personas que no pueden pagar una dieta saludable |

Se consultan Argentina, Bolivia, Brasil, Chile, Colombia, México, Paraguay, Perú y Uruguay.

## Archivos procesados

- `argentina_inflacion.csv`: inflación alimentaria mensual de Argentina, 2017-2025.
- `argentina_costo_dieta.csv`: costo diario de una dieta saludable en pesos argentinos, 2017-2025.
- `latinoamerica_accesibilidad.csv`: costo en dólares PPP y población sin acceso para los países latinoamericanos con información completa, 2017-2025.

Argentina no tiene datos para los indicadores `FAO_CAHD_7005` y `FAO_CAHD_7006`. Por eso no aparece en el último archivo.

## Reproducir la descarga

Desde la raíz del proyecto:

```bash
node scripts/descargar_datos.mjs
node scripts/preparar_datos.mjs
```

Cada archivo original registra la fecha de descarga, las consultas realizadas y la cantidad de observaciones recibidas.
