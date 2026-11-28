"""Regresiones sobre pérdida de 2017, corrupción de descarga y correspondencia visual."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from preparar_datos import ROOT, preparar, leer_original
from graficos import construir, contraste
from actualizar_datos import consultar
from procedencia import estado_contraste, resumen_contraste
from preparar_datos import PAISES, SERIES


class Integridad(unittest.TestCase):
    def test_contraste_completo_incompleto_y_con_diferencias(self):
        reporte = dict(checked_at='2026-11-28T21:04:18+00:00', errores=[],
                       consultas=[dict(serie=s, country=p, coincide_con_original=True)
                                  for s in SERIES for p in PAISES])
        self.assertEqual(estado_contraste(reporte), 'coincidente')
        self.assertIn('28/11/2026', resumen_contraste(reporte))
        self.assertIn('36 consultas', resumen_contraste(reporte))
        reporte['consultas'][0]['coincide_con_original'] = False
        self.assertEqual(estado_contraste(reporte), 'diferencias')
        self.assertIn('diferencias en 1', resumen_contraste(reporte))
        reporte['consultas'].pop()
        self.assertEqual(estado_contraste(reporte), 'incompleto')
        self.assertIn('quedó incompleto', resumen_contraste(reporte))
        reporte['consultas'].append(reporte['consultas'][0].copy())
        self.assertEqual(estado_contraste(reporte), 'incompleto')
        reporte['checked_at'] = 'fecha inválida'
        self.assertIn('No hay un contraste con fecha válida', resumen_contraste(reporte))

    def test_actualizador_devuelve_error_si_api_cambia(self):
        import actualizar_datos
        import shutil
        from unittest.mock import Mock
        originales = {s: json.loads((ROOT/f'data/raw/{s}.json').read_text()) for s in SERIES}
        def api(base, indicador, pais, **filtros):
            serie = next(s for s, spec in SERIES.items() if spec[1] == indicador)
            filas = [r.copy() for r in originales[serie]['value'] if r['REF_AREA'] == pais]
            if serie == 'porcentaje_sin_acceso' and pais == 'MEX':
                filas[0]['OBS_VALUE'] = '99'
            return filas, dict(country=pais, count=len(filas), pages=[])
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            shutil.copytree(ROOT/'data/raw', raiz/'data/raw')
            (raiz/'data/metadata').mkdir()
            respuestas = []
            for nombre in ['catalogo', 'indicadores']:
                r = Mock()
                r.json.return_value = json.loads((ROOT/f'data/metadata/{nombre}.json').read_text())
                respuestas.append(r)
            with patch.object(actualizar_datos, 'ROOT', raiz), \
                 patch.object(actualizar_datos, 'consultar', side_effect=api), \
                 patch.object(actualizar_datos.requests, 'post', side_effect=respuestas), \
                 patch('sys.argv', ['actualizar_datos.py']), patch('builtins.print'):
                with self.assertRaises(SystemExit) as salida:
                    actualizar_datos.main()
            self.assertEqual(salida.exception.code, 2)
            reporte = json.loads((raiz/'data/metadata/contraste_api.json').read_text())
            self.assertEqual(reporte['estado'], 'diferencias')
            self.assertEqual(reporte['errores'], [])
            for s in SERIES:
                self.assertEqual((raiz/f'data/raw/{s}.json').read_bytes(),
                                 (ROOT/f'data/raw/{s}.json').read_bytes())

    def test_original_csv_y_graficos_coinciden(self):
        tablas, info=preparar(escribir=False)
        self.assertEqual(info['procesados'],dict(argentina_inflacion=108,argentina_costo_dieta=9,
                         latinoamerica_accesibilidad=72,grafico3_comparacion=8))
        for nombre, df in tablas.items():
            pd.testing.assert_frame_equal(df.reset_index(drop=True),pd.read_csv(ROOT/f'data/processed/{nombre}.csv'),check_dtype=False)
        for chart,nombre in zip(construir(tablas),['argentina_inflacion','argentina_costo_dieta','grafico3_comparacion']):
            spec=chart.to_dict()
            datasets=list(spec['datasets'].values())
            expected=tablas[nombre].copy().reset_index(drop=True)
            found=False
            for values in datasets:
                actual=pd.DataFrame(values)
                if len(actual)!=len(expected) or not set(expected.columns).issubset(actual): continue
                if 'fecha' in expected:
                    actual['fecha']=pd.to_datetime(actual.fecha).dt.strftime('%Y-%m-%d')
                pd.testing.assert_frame_equal(actual[expected.columns].reset_index(drop=True),expected,check_dtype=False)
                found=True
            self.assertTrue(found, nombre)
        final=tablas['grafico3_comparacion']
        self.assertEqual(final.anio.unique().tolist(),[2025])
        self.assertNotIn('ARG',final.codigo_pais.tolist())
        self.assertEqual(contraste(final),dict(costo=4.54,mexico=20.,uruguay=32.,diferencia=12.))
        spec=construir(tablas)[2].to_dict()
        tooltip=next(layer['encoding']['tooltip'] for layer in spec['layer'] if layer['mark']['type']=='circle')
        self.assertEqual({v['field'] for v in tooltip}, {'pais','anio','costo_dieta_ppp_por_dia','poblacion_sin_acceso_porcentaje'})
        import vl_convert as vlc
        compiled=vlc.vegalite_to_vega(spec,vl_version='v5.20')
        x=next(s for s in compiled['scales'] if s['name']=='x')
        self.assertFalse(x['zero'])
        self.assertAlmostEqual(x['domain'][0],4.1)
        self.assertAlmostEqual(x['domain'][1],6.2)

    def test_rechaza_original_corrupto(self):
        original=json.loads((ROOT/'data/raw/porcentaje_sin_acceso.json').read_text())
        for caso in ['truncado','duplicado','faltante','unidad','frecuencia','rango']:
            d=json.loads(json.dumps(original))
            if caso=='truncado': d['value'].pop()
            if caso=='duplicado': d['value'][1]=d['value'][0].copy()
            if caso=='faltante': d['value'][0]['OBS_VALUE']=None
            if caso=='unidad': d['value'][0]['UNIT_MEASURE']='PS'
            if caso=='frecuencia': d['value'][0]['FREQ']='M'
            if caso=='rango': d['value'][0]['OBS_VALUE']='101'
            with self.subTest(caso=caso), tempfile.TemporaryDirectory() as tmp:
                p=Path(tmp);(p/'porcentaje_sin_acceso.json').write_text(json.dumps(d))
                with self.assertRaises(ValueError): leer_original('porcentaje_sin_acceso',p)

    @patch('actualizar_datos.requests.get')
    def test_paginacion_completa_y_vacia_prematura(self,get):
        def respuesta(rows,count):
            from unittest.mock import Mock
            r=Mock();r.json.return_value=dict(value=rows,count=count);r.url='https://example.test';return r
        a=dict(REF_AREA='ARG',TIME_PERIOD='2017',UNIT_MEASURE='PT',OBS_VALUE='1')
        b={**a,'TIME_PERIOD':'2018'}
        get.side_effect=[respuesta([a],2),respuesta([b],2)]
        rows,req=consultar('FAO_CP','FAO_CP_23014','ARG')
        self.assertEqual(len(rows),2);self.assertEqual(len(req['pages']),2)
        self.assertEqual(get.call_args_list[1].kwargs['params']['skip'],1)
        get.side_effect=[respuesta([a],2),respuesta([],2)]
        with self.assertRaises(ValueError): consultar('FAO_CP','FAO_CP_23014','ARG')
        get.side_effect=[respuesta([a],2),respuesta([a],2)]
        with self.assertRaises(ValueError): consultar('FAO_CP','FAO_CP_23014','ARG')
        get.side_effect=[respuesta([a],2),respuesta([b],3)]
        with self.assertRaises(ValueError): consultar('FAO_CP','FAO_CP_23014','ARG')

    def test_anotacion_condicionada(self):
        t,_=preparar(escribir=False)
        final=t['grafico3_comparacion'].copy()
        final.loc[final.codigo_pais=='MEX','costo_dieta_ppp_por_dia']=9
        self.assertIsNone(contraste(final))

    def test_notebook_ejecutado_coincide_con_pagina(self):
        notebook=json.loads((ROOT/'notebooks/TP_Final_Data360.ipynb').read_text())
        specs=[]
        for cell in notebook['cells']:
            if cell['cell_type']!='code': continue
            self.assertIsNotNone(cell.get('execution_count'),'Hay una celda sin ejecutar')
            for out in cell.get('outputs',[]):
                self.assertNotEqual(out['output_type'],'error')
                for mime,value in out.get('data',{}).items():
                    if mime.startswith('application/vnd.vegalite.'):
                        specs.append(value)
        self.assertEqual(len(specs),3,'El notebook debe producir tres gráficos válidos')
        for i,spec in enumerate(specs,1):
            self.assertEqual(spec,json.loads((ROOT/f'docs/graficos/grafico{i}.json').read_text()))


if __name__=='__main__': unittest.main()
