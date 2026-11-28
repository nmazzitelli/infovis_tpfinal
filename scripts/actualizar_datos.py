"""Consultas explícitas; guarda candidatos completos, nunca sobrescribe data/raw.

Sin --descargar solo contrasta la API con los originales y guarda evidencia.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
from pathlib import Path
import requests
from preparar_datos import ROOT, PAISES, SERIES, leer_original
from procedencia import estado_contraste

API = 'https://data360api.worldbank.org/data360'


def consultar(base, indicador, pais, **filtros):
    filas, paginas, total = [], [], None
    while total is None or len(filas) < total:
        params = dict(DATABASE_ID=base, INDICATOR=indicador, REF_AREA=pais,
                      top=100, skip=len(filas), **filtros)
        r = requests.get(API+'/data', params=params, timeout=30)
        r.raise_for_status()
        d = r.json()
        n = int(d['count'])
        if total is not None and total != n:
            raise ValueError('El count cambió durante la paginación')
        total = n
        batch = d['value']
        paginas.append(dict(url=r.url, recibidas=len(batch), count=total))
        if not batch and len(filas) < total:
            raise ValueError('Página vacía antes del count declarado')
        filas.extend(batch)
    if len(filas) != total:
        raise ValueError('Cantidad recibida distinta al count')
    keys = [(x['REF_AREA'], x['TIME_PERIOD'], x['UNIT_MEASURE']) for x in filas]
    if len(set(keys)) != len(keys):
        raise ValueError('Paginación repetida/duplicada')
    return filas, dict(country=pais, count=total, pages=paginas)


def canon(filas):
    return {(r['REF_AREA'],r['TIME_PERIOD'],r['UNIT_MEASURE']): str(r['OBS_VALUE']) for r in filas}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--descargar', action='store_true')
    args = parser.parse_args()
    now = datetime.now(timezone.utc).isoformat()
    report = dict(checked_at=now, source=API, consultas=[], errores=[])
    candidatos = {}
    tareas = [(nombre,*spec[:2],pais) for nombre,spec in SERIES.items() for pais in PAISES]
    def tarea(t):
        nombre,base,indicador,pais=t
        try:
            return nombre,pais,consultar(base,indicador,pais),None
        except Exception as e:
            return nombre,pais,None,str(e)
    with ThreadPoolExecutor(max_workers=4) as pool:
        for nombre,pais,res,error in pool.map(tarea,tareas):
            if error:
                report['errores'].append(dict(serie=nombre,pais=pais,error=error))
                continue
            filas,req=res
            original=json.loads((ROOT/'data/raw'/f'{nombre}.json').read_text())
            prev=[r for r in original['value'] if r['REF_AREA']==pais]
            report['consultas'].append(dict(serie=nombre, **req, coincide_con_original=canon(prev)==canon(filas)))
            candidato=candidatos.setdefault(nombre,dict(source='World Bank Data360',downloaded_at=now,
                     database_id=SERIES[nombre][0],indicator=SERIES[nombre][1],requests=[],value=[]))
            candidato['value'].extend(filas)
            candidato['requests'].append(req)
    # Reproduce específicamente el problema del filtro anual.
    try:
        anual, req=consultar('FAO_CAHD','FAO_CAHD_7004','ARG',timePeriodFrom='2017-01-01',timePeriodTo='2025-12-31')
        report['prueba_filtro_anual']=dict(**req,periodos=[r['TIME_PERIOD'] for r in anual])
    except Exception as e:
        report['errores'].append(dict(prueba_filtro_anual=str(e)))
    for nombre,payload in {
        'catalogo':dict(search='*',filter="type eq 'indicator'", facets=['series_description/database_id,count:1000'],top=0),
        'indicadores':dict(search='*', filter="type eq 'indicator' and (series_description/database_id eq 'FAO_CP' or series_description/database_id eq 'FAO_CAHD')",top=100),
    }.items():
        try:
            r=requests.post(API+'/searchv2',json=payload,timeout=30);r.raise_for_status()
            body=r.json()
            if nombre=='catalogo':
                groups=body['@search.facets']['series_description/database_id']
                if len(groups)>=1000: raise ValueError('Facetas posiblemente truncadas')
                report['bases_identificadas']=len(groups)
            else:
                if len(body['value'])!=12: raise ValueError('Se esperaban 12 metadatos en las dos bases')
            (ROOT/'data/metadata'/f'{nombre}.json').write_text(json.dumps(body,ensure_ascii=False,indent=2)+'\n')
            report[nombre+'_consulta']=dict(url=API+'/searchv2',payload=payload)
        except Exception as e:
            report['errores'].append(dict(metadata=nombre,error=str(e)))
    if args.descargar and not report['errores']:
        out=ROOT/'data/updates'/now.replace(':','-')
        out.mkdir(parents=True)
        for nombre,d in candidatos.items():
            d['value'].sort(key=lambda r:(r['REF_AREA'],r['TIME_PERIOD'],r['UNIT_MEASURE']))
            d['count']=len(d['value'])
            (out/f'{nombre}.json').write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
        # Validación completa de cada candidato antes de considerarlo utilizable.
        for nombre in SERIES: leer_original(nombre,out)
        report['candidatos']=str(out.relative_to(ROOT))
    report['estado'] = estado_contraste(report)
    (ROOT/'data/metadata/contraste_api.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    coincidencias = sum(c['coincide_con_original'] for c in report['consultas'])
    print(f"Consultas completas: {len(report['consultas'])}/{len(tareas)}; "
          f"coincidentes: {coincidencias}; errores: {len(report['errores'])}")
    if report['estado'] == 'incompleto': raise SystemExit(1)
    if report['estado'] == 'diferencias': raise SystemExit(2)


if __name__=='__main__': main()
