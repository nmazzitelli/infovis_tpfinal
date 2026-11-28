# TP Final — Visualización de Información

**Nicolás Mazzitelli, Franco Ferrari y Mateo Pirola** · ITBA · 2026

¿Cómo evolucionaron la inflación alimentaria y el costo de una dieta saludable en Argentina, y qué relación se observa entre costo y accesibilidad en ocho países latinoamericanos con datos?

El trabajo combina una nota con tres visualizaciones y una exploración de la API de World Bank Data360. Usamos Python, pandas y Altair.

- [Nota y visualizaciones](https://nmazzitelli.github.io/infovis_tpfinal/)
- [Exploración de la API](https://nmazzitelli.github.io/infovis_tpfinal/exploracion.html)
- [Notebook](notebooks/TP_Final_Data360.ipynb)

## Reproducir sin descargar datos

Entorno verificado: Python 3.11.15. Desde la raíz del repositorio:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/generar_pagina.py
```

El último comando valida los originales, reconstruye los cuatro CSV, el informe de validación, las especificaciones Vega-Lite, los SVG de respaldo y `docs/index.html`. También exporta la exploración del notebook a `docs/exploracion.html`; para actualizar sus tablas, ejecutar primero el notebook. La generación no usa la red. La primera instalación de dependencias sí requiere conexión. El JavaScript de Vega se obtiene del paquete instalado `vl-convert-python` y queda en `docs/assets/vega-bundle.js`, sin depender de CDN. Atribuciones en `docs/assets/LICENSES.txt`; versiones del runtime en `docs/assets/runtime.json`.

Abrir `docs/index.html` directamente, o servirlo para una vista equivalente a GitHub Pages:

```bash
python -m http.server 8000 --directory docs
```

Visitar [la vista local](http://localhost:8000). Los datos y especificaciones tienen rutas relativas; no requieren backend. `docs/.nojekyll` se conserva.

## Ejecutar el notebook desde cero

Con el entorno anterior activo:

```bash
python -m nbconvert --to notebook --execute --inplace notebooks/TP_Final_Data360.ipynb --ExecutePreprocessor.timeout=180
```

También se puede abrir con Jupyter/VS Code, seleccionar `.venv/bin/python`, reiniciar el kernel y ejecutar todas las celdas. Para Colab, cargar la carpeta completa, instalar `requirements.txt` y ubicarse dentro de ella; no basta con cargar únicamente el `.ipynb`. El notebook no consulta la API. La ejecución completa produce exactamente los mismos datos y gráficos que la página.

## Fuente de verdad y archivos

- `data/raw/`: cuatro originales de Data360, descargados el **2/11/2026 UTC**; no se modificaron. [Procedencia y metodología](data/README.md).
- `scripts/preparar_datos.py`: única preparación y validación, utilizada por notebook, generador y entrada `.mjs`.
- `scripts/graficos.py`: tres gráficos Altair; no descarga ni transforma originales.
- `scripts/contenido.py`: cifras y storytelling calculados desde las tablas preparadas.
- `scripts/generar_pagina.py`: reconstruye toda la página. `docs/assets/estilos.css` y `pagina.js` contienen presentación y adaptación al ancho.
- `notebooks/TP_Final_Data360.ipynb`: relato, gráficos, exploración y evidencia local de los metadatos.
- `data/metadata/`: catálogo, nombres y metodología de indicadores, contraste de las 36 consultas y prueba del filtro anual.
- `data/processed/validacion.json`: conteos, fechas, unidades, estados y hashes SHA-256 de cada original.

Se conserva `node scripts/preparar_datos.mjs` como entrada de compatibilidad: delega en Python. Si no se usa `.venv`, definir `PYTHON` con el ejecutable adecuado.

## Actualización explícita desde la API

```bash
python scripts/actualizar_datos.py
python scripts/actualizar_datos.py --descargar
# Equivalente a la segunda línea:
node scripts/descargar_datos.mjs
```

La primera línea contrasta sin reemplazar originales. La segunda guarda candidatos completos en `data/updates/<fecha>/`. Cada consulta pagina con `top=100`, incrementa `skip`, verifica estabilidad del `count`, ausencia de páginas vacías prematuras, duplicados y conteos finales. El reporte queda en `data/metadata/contraste_api.json`. El comando termina con código 0 si las consultas coinciden, 1 si el contraste queda incompleto y 2 si encuentra diferencias. Las diferencias pueden corresponder a revisiones de la fuente; requieren revisión antes de adoptar los candidatos. No se reemplaza `data/raw` automáticamente.

Para adoptar una nueva edición, revisar primero los cuatro candidatos como conjunto, sus conteos, cobertura, unidades, cambios de valores y metodología. Solo después reemplazar los originales deliberadamente y regenerar. Las validaciones actuales exigen cobertura 2017–2025 y los ocho países: una revisión de la fuente debe resolverse explícitamente, sin completar datos ni aceptar silenciosamente una descarga menor. El contraste actual confirma coincidencia de **36/36 consultas** el **28/11/2026 UTC**.

## Modificar el gráfico 3

- **Tabla exacta:** `data/processed/grafico3_comparacion.csv` (8 filas, todas de 2025); copia descargable en `docs/data/`.
- **Historia completa:** `data/processed/latinoamerica_accesibilidad.csv` (72 filas, 2017–2025).
- **Código editable:** `scripts/graficos.py`, función `grafico3` y diccionario `ESTILO_G3`: colores, ancho, alto, tamaño de puntos, etiquetas y anotación.
- **Exportaciones:** `docs/graficos/grafico3.json` y `grafico3.svg`.

Para probar alternativas en el notebook: `grafico3(tablas['grafico3_comparacion'], estilo={'alto': 450, 'anotar_contraste': False})`. Para cambiar los textos de etiquetas, modificar el campo `pais` en una copia de la tabla que se pasa a la función. La anotación compara México y Uruguay cuando coinciden sus costos al redondeo de la fuente en el mismo año.

## Verificaciones

```bash
python -m unittest discover -s tests -v
python -m nbconvert --to notebook --execute --inplace notebooks/TP_Final_Data360.ipynb --ExecutePreprocessor.timeout=180
python scripts/generar_pagina.py
```

Las pruebas comprueban la integridad de las descargas, la correspondencia entre datos y gráficos y los resultados del contraste con la API. GitHub Pages publica el contenido de `docs` al hacer push a la rama configurada. La exploración usa rutas relativas y forma parte de la misma publicación.
