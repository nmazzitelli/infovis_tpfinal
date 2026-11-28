"""Reconstruye CSV, tres especificaciones Altair y docs/index.html sin red."""
import html
import json
import shutil
import re
from pathlib import Path
from datetime import datetime, timezone
import vl_convert as vlc
import nbformat
from nbconvert import HTMLExporter
from preparar_datos import ROOT, preparar
from graficos import construir
from contenido import historia
from procedencia import INTEGRANTES, resumen_contraste


def generar_exploracion(docs):
    notebook = nbformat.read(ROOT/'notebooks/TP_Final_Data360.ipynb', as_version=4)
    inicio = next(i for i, c in enumerate(notebook.cells)
                  if c.cell_type == 'markdown' and '# Exploración de la API' in c.source)
    notebook.cells = notebook.cells[inicio:]
    cuerpo, _ = HTMLExporter(template_name='basic', exclude_input_prompt=True,
                             exclude_output_prompt=True).from_notebook_node(notebook)
    cuerpo = re.sub(r'<h1\b[^>]*>.*?</h1>', '', cuerpo, count=1, flags=re.S)
    cuerpo = cuerpo.replace('<table', '<div class="tabla-desplazable" role="region" aria-label="Tabla de datos" tabindex="0"><table')
    cuerpo = cuerpo.replace('</table>', '</table></div>')
    documento = f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Exploración de Data360 | InfoVis</title><link rel="stylesheet" href="assets/estilos.css"></head>
<body><main class="exploracion"><header><a href="index.html">Volver a la nota</a>
<h1>Exploración de Data360</h1><p>{INTEGRANTES}</p>
<p>Consultas, indicadores y preparación de los datos del trabajo.</p>
<a href="https://github.com/nmazzitelli/infovis_tpfinal/blob/main/notebooks/TP_Final_Data360.ipynb">Ver el notebook completo en GitHub</a></header>
{cuerpo}<footer><p>Visualización de Información · ITBA · 2026</p></footer></main></body></html>'''
    (docs/'exploracion.html').write_text(documento)


def generar():
    tablas, informe=preparar()
    textos=historia(tablas)
    reporte=json.loads((ROOT/'data/metadata/contraste_api.json').read_text())
    contraste=html.escape(resumen_contraste(reporte))
    catalogo=json.loads((ROOT/'data/metadata/catalogo.json').read_text())
    cantidad_bases=len(catalogo['@search.facets']['series_description/database_id'])
    docs=ROOT/'docs'
    for d in ['assets','graficos','data']: (docs/d).mkdir(parents=True,exist_ok=True)
    bundle=docs/'assets/vega-bundle.js'
    bundle.write_text(vlc.javascript_bundle(vl_version='v5.20'))
    (docs/'assets/runtime.json').write_text(json.dumps(dict(
        vl_convert=vlc.__version__, vega=vlc.get_vega_version(),
        vega_embed=vlc.get_vega_embed_version(), vega_lite='5.20',
        procedencia='vl-convert-python: javascript_bundle', licencia='BSD-3-Clause (Vega, Vega-Lite, Vega-Embed; ver LICENSES.txt)'),indent=2)+'\n')
    specs=[]
    for i,chart in enumerate(construir(tablas),1):
        spec=chart.to_dict()
        specs.append(spec)
        (docs/f'graficos/grafico{i}.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n')
        (docs/f'graficos/grafico{i}.svg').write_text(vlc.vegalite_to_svg(spec,vl_version='v5.20',
            format_locale=dict(decimal=',',thousands='.',grouping=[3],currency=['$',''],percent='%')))
    for f in (ROOT/'data/processed').glob('*'): shutil.copyfile(f,docs/'data'/f.name)
    shutil.copyfile(ROOT/'data/metadata/contraste_api.json', docs/'data/contraste_api.json')
    generar_exploracion(docs)
    fechas=sorted({datetime.fromisoformat(d['downloaded_at'].replace('Z', '+00:00'))
                   .astimezone(timezone.utc).strftime('%d/%m/%Y')
                   for d in informe['originales'].values()})
    descarga='; '.join(fechas)
    fuente=f'Fuente: FAO, vía World Bank Data360. Descarga: {descarga} (UTC). Período: 2017–2025.'
    secciones=[]
    for i,(titulo,clave,archivo,nota) in enumerate([
        ('La inflación después del pico','inflacion','argentina_inflacion','FAO_CP_23014 · Variación interanual, observada mensualmente.'),
        ('Una dieta en pesos corrientes','costo','argentina_costo_dieta','FAO_CAHD_7004 · Costo nominal por persona por día. No ajustado por inflación.'),
        (f'Costo y acceso en {textos["anio"]}','regional','grafico3_comparacion','FAO_CAHD_7004 y FAO_CAHD_7005 · Ocho países, un mismo año. Argentina sin observaciones PPP ni de accesibilidad. pp: puntos porcentuales.'),
    ],1):
        secciones.append(f'''<section aria-labelledby="titulo{i}">
<h2 id="titulo{i}">{titulo}</h2><p>{html.escape(textos[clave])}</p>
<figure><div id="grafico{i}" class="grafico" role="group" aria-label="{titulo}"><img src="graficos/grafico{i}.svg" alt="{titulo}. {html.escape(textos[clave])}"></div>
<figcaption>{fuente} {nota} <a href="data/{archivo}.csv" download>Descargar datos del gráfico {i}</a>.</figcaption></figure></section>''')
    specs_json=json.dumps(specs,ensure_ascii=False).replace('</','<\\/')
    # El resumen metodológico compartido también se presenta en el notebook.
    documento=f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{textos['titulo']} | InfoVis</title><meta name="description" content="Inflación alimentaria argentina y costo y accesibilidad de una dieta saludable, 2017–2025.">
<link rel="stylesheet" href="assets/estilos.css"><script src="assets/vega-bundle.js" defer></script></head>
<body><main><header><h1>{textos['titulo']}</h1><p class="bajada">{textos['bajada']}</p>
<p class="integrantes">{INTEGRANTES}</p>
<p>{textos['pregunta']}</p><a class="inicio" href="#titulo1">Leer los datos</a></header>
{''.join(secciones)}
<section><h2>Qué podemos concluir</h2><p>{textos['cierre']}</p><p>{textos['limites']}</p></section>
<section><h2>Fuentes y método</h2><p>Datos de FAO distribuidos por <a href="https://data360.worldbank.org/en/api">World Bank Data360</a>. Descarga utilizada: {descarga} (UTC). {contraste}</p>
<p><a href="exploracion.html">Ver la exploración de la API y el código</a>.</p>
<details><summary>Cómo se prepararon y qué significan</summary><p>Se consultaron nueve países: Argentina, Bolivia, Brasil, Chile, Colombia, México, Paraguay, Perú y Uruguay. Ocho tienen costo PPP y porcentaje sin acceso durante los nueve años. Se filtra por año numérico para conservar 2017 en las series anuales; el filtro completo de fecha de la API excluía ese año.</p>
<p>PPP significa paridad de poder adquisitivo. Convierte monedas a dólares internacionales para comparar su capacidad de compra entre países; no es una cotización de mercado. El costo estima la combinación más barata de alimentos locales que cumple una dieta saludable de referencia.</p>
<p>La accesibilidad compara ese costo con los recursos disponibles para alimentación, descontadas otras necesidades básicas, y utiliza distribuciones de ingresos para estimar el porcentaje sin capacidad de pago. Este trabajo usa el indicador publicado; no analiza por separado los ingresos. Véanse el <a href="https://www.fao.org/in-action/coahd/methods/en">método de FAO</a> y el <a href="https://datacatalog.worldbank.org/search/dataset/0061222/food-prices-for-nutrition-fpn">catálogo FPN 5.0</a>, que explica la exclusión de Argentina por supuestos PPP no resueltos.</p>
<p>La exploración guardada identifica {cantidad_bases} bases con indicadores en el catálogo de Data360. La tabla de 15 bases del notebook es un extracto. Incluye los nombres de los 3 indicadores de FAO_CP y los 9 de FAO_CAHD. FAO_CAHD_7006 (millones de personas sin acceso) se conserva como auxiliar.</p>
<p>El notebook, la página y los CSV utilizan la misma preparación Python. <a href="data/validacion.json">Informe de validación</a> y <a href="data/contraste_api.json">detalle del contraste con la API</a>.</p></details></section>
<footer><p>{INTEGRANTES}</p><p>Trabajo final de Visualización de Información · ITBA · 2026</p></footer></main>
<script id="especificaciones" type="application/json">{specs_json}</script>
<script src="assets/pagina.js" defer></script></body></html>'''
    (docs/'index.html').write_text(documento)
    print('Regenerados docs/index.html, 3 gráficos, SVG de respaldo y datos descargables.')


if __name__=='__main__': generar()
