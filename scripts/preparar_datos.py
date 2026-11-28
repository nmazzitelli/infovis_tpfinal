"""Única preparación y validación: no accede a la red. Ejecutar desde cualquier cwd."""
from pathlib import Path
import hashlib
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PAISES = dict(ARG="Argentina", BOL="Bolivia", BRA="Brasil", CHL="Chile",
              COL="Colombia", MEX="México", PRY="Paraguay", PER="Perú", URY="Uruguay")
SERIES = {
    "inflacion_alimentos": ("FAO_CP", "FAO_CP_23014", "M", {"PT": 0}),
    "costo_dieta_saludable": ("FAO_CAHD", "FAO_CAHD_7004", "A", {"XDC_PS_D": 0, "PPP_PS_D": 0}),
    "porcentaje_sin_acceso": ("FAO_CAHD", "FAO_CAHD_7005", "A", {"PT_POP": 0}),
    "personas_sin_acceso": ("FAO_CAHD", "FAO_CAHD_7006", "A", {"PS": 6}),
}


def exigir(condition, message):
    if not condition:
        raise ValueError(message)


def leer_original(nombre, raw_dir=None):
    path = (raw_dir or ROOT / "data/raw") / f"{nombre}.json"
    doc = json.loads(path.read_text())
    df = pd.DataFrame(doc["value"])
    base, indicador, frecuencia, unidades = SERIES[nombre]
    exigir(len(df) == doc["count"], f"{nombre}: count global incompleto")
    requests = doc["requests"]
    exigir(len(requests) == len(PAISES) and {r['country'] for r in requests} == set(PAISES),
           f"{nombre}: países consultados incompletos o repetidos")
    exigir(sum(r['count'] for r in requests) == len(df), f"{nombre}: suma de count incorrecta")
    for r in requests:
        exigir(len(df[df.REF_AREA == r['country']]) == r['count'], f"{nombre}: descarga incompleta {r['country']}")
    exigir(df.DATABASE_ID.eq(base).all() and df.INDICATOR.eq(indicador).all(), f"{nombre}: indicador incorrecto")
    exigir(df.REF_AREA.isin(PAISES).all(), f"{nombre}: país desconocido")
    exigir(not df.duplicated(['REF_AREA', 'TIME_PERIOD', 'UNIT_MEASURE']).any(), f"{nombre}: claves duplicadas")
    exigir(df.FREQ.eq(frecuencia).all(), f"{nombre}: frecuencia inesperada")
    exigir(df.UNIT_MEASURE.isin(unidades).all(), f"{nombre}: unidades inesperadas")
    exigir(df.UNIT_MULT.eq(df.UNIT_MEASURE.map(unidades)).all(), f"{nombre}: multiplicador inesperado")
    patron = r'\d{4}' if frecuencia == 'A' else r'\d{4}-\d{2}-01'
    exigir(df.TIME_PERIOD.str.fullmatch(patron).all(), f"{nombre}: formato de período incorrecto")
    pd.to_datetime(df.TIME_PERIOD, errors='raise')
    df['valor'] = pd.to_numeric(df.OBS_VALUE, errors='raise')
    exigir(df.valor.notna().all() and df.valor.map(lambda x: float('-inf') < x < float('inf')).all(), f"{nombre}: valores faltantes/no finitos")
    if nombre != 'inflacion_alimentos':
        exigir(df.valor.ge(0).all(), f"{nombre}: valores negativos")
    if nombre == 'porcentaje_sin_acceso':
        exigir(df.valor.le(100).all(), f"{nombre}: porcentaje fuera de rango")
    # Año numérico: '2017' no debe compararse con el límite completo '2017-01-01'.
    df['anio'] = df.TIME_PERIOD.str[:4].astype(int)
    info = dict(archivo=str(path.relative_to(ROOT)), sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                downloaded_at=doc['downloaded_at'], filas=len(df),
                frecuencias=sorted(df.FREQ.unique()), unidades=sorted(df.UNIT_MEASURE.unique()),
                periodo_original=[df.TIME_PERIOD.min(), df.TIME_PERIOD.max()],
                conteos_por_pais={r['country']: r['count'] for r in requests},
                estados=df.OBS_STATUS.value_counts().to_dict(), faltantes=0, duplicados=0)
    return df[df.anio.between(2017, 2025)].copy(), info


def preparar(escribir=True):
    tablas, originales = {}, {}
    for nombre in SERIES:
        tablas[nombre], originales[nombre] = leer_original(nombre)
    inflacion = tablas['inflacion_alimentos'].query("REF_AREA == 'ARG'").sort_values('TIME_PERIOD')
    exigir(inflacion.TIME_PERIOD.tolist() == pd.date_range('2017-01-01', '2025-12-01', freq='MS').strftime('%Y-%m-%d').tolist(), 'Inflación: cobertura mensual incompleta')
    inflacion = inflacion.assign(pais='Argentina', codigo_pais='ARG', fecha=inflacion.TIME_PERIOD,
                                inflacion_alimentos_porcentaje=inflacion.valor)[['pais','codigo_pais','fecha','inflacion_alimentos_porcentaje']]
    costo = tablas['costo_dieta_saludable']
    arg = costo.query("REF_AREA == 'ARG' and UNIT_MEASURE == 'XDC_PS_D'").sort_values('anio')
    exigir(arg.anio.tolist() == list(range(2017, 2026)), 'Costo argentino: cobertura anual incompleta')
    arg = arg.assign(pais='Argentina', codigo_pais='ARG', costo_pesos_por_persona_dia=arg.valor)[['pais','codigo_pais','anio','costo_pesos_por_persona_dia']]
    def recortar(df, nombre):
        return df[['REF_AREA','anio','valor']].rename(columns={'valor':nombre})
    regional = recortar(costo.query("UNIT_MEASURE == 'PPP_PS_D'"), 'costo_dieta_ppp_por_dia').merge(
        recortar(tablas['porcentaje_sin_acceso'], 'poblacion_sin_acceso_porcentaje'), on=['REF_AREA','anio'], validate='one_to_one')
    # El indicador auxiliar no condiciona la inclusión en el scatterplot.
    regional = regional.merge(recortar(tablas['personas_sin_acceso'], 'poblacion_sin_acceso_millones'),
                              on=['REF_AREA','anio'], how='left', validate='one_to_one')
    regional = regional.rename(columns={'REF_AREA':'codigo_pais'})
    regional.insert(0,'pais',regional.codigo_pais.map(PAISES))
    regional = regional.sort_values(['pais','anio']).reset_index(drop=True)
    esperados = set(PAISES) - {'ARG'}
    exigir(set(regional.codigo_pais) == esperados, 'Cambió la cobertura de países: revisar la comparación')
    for codigo in esperados:
        exigir(regional[regional.codigo_pais == codigo].anio.tolist() == list(range(2017,2026)), f'{codigo}: cobertura anual incompleta')
    comunes = [a for a, g in regional.groupby('anio') if set(g.codigo_pais) == esperados]
    exigir(bool(comunes), 'No hay un año común a los ocho países')
    final = regional[regional.anio == max(comunes)].copy()
    resultado = {'argentina_inflacion':inflacion, 'argentina_costo_dieta':arg,
                 'latinoamerica_accesibilidad':regional, 'grafico3_comparacion':final}
    informe = dict(periodo=[2017,2025], originales=originales,
                   procesados={k:len(v) for k,v in resultado.items()}, anio_comun=int(max(comunes)),
                   paises_consultados=PAISES, paises_comparados=final.pais.tolist(),
                   argentina_accesibilidad='Ausente; no se imputa ni se interpreta como cero')
    if escribir:
        out = ROOT / 'data/processed'
        out.mkdir(exist_ok=True, parents=True)
        for nombre, df in resultado.items():
            df.to_csv(out / f'{nombre}.csv', index=False)
        (out / 'validacion.json').write_text(json.dumps(informe, ensure_ascii=False, indent=2)+'\n')
    return resultado, informe


if __name__ == '__main__':
    _, informe = preparar()
    print(json.dumps(informe['procesados'], ensure_ascii=False, indent=2))
