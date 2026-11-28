"""Presentación Altair, separada de los datos. Editar ESTILO_G3 para rehacer el scatter."""
import altair as alt
import pandas as pd

ESTILO_G3 = {
    'colores': {'México':'#b23a48', 'Uruguay':'#2a6f97', 'Otros':'#737373'},
    'ancho': 720, 'alto': 390, 'tamano_punto': 130,
    'tamano_etiqueta': 13, 'desplazamiento_etiqueta': 8,
    'etiquetas_izquierda': ['Perú'],
    'ajustes_verticales': {'México': 8, 'Brasil': -8},
    'anotar_contraste': True,
}


def acabado(chart, width=720, height=320):
    return chart.properties(width=width, height=height).configure_view(stroke=None).configure_axis(
        labelFontSize=12, titleFontSize=13, titlePadding=14, grid=False,
        labelColor='#303030', titleColor='#303030').configure_title(
        fontSize=16, anchor='start', color='#202020')


def grafico1(df):
    datos=df.copy()
    datos['fecha']=pd.to_datetime(datos.fecha)
    base=alt.Chart(datos).encode(
        x=alt.X('fecha:T', title='Año', axis=alt.Axis(format='%Y', tickCount=5)),
        y=alt.Y('inflacion_alimentos_porcentaje:Q', title='Variación interanual (%)', scale=alt.Scale(domain=[0,350])),
        tooltip=[alt.Tooltip('fecha:T',title='Mes',format='%m/%Y'),
                 alt.Tooltip('inflacion_alimentos_porcentaje:Q',title='Inflación interanual (%)',format='.1f')])
    pico=datos.loc[[datos.inflacion_alimentos_porcentaje.idxmax()]].assign(
        etiqueta=lambda d:d.inflacion_alimentos_porcentaje.map(lambda v:f'Pico: {v:.1f}%'.replace('.',',')))
    # Puntos transparentes amplían el área de interacción a cada observación mensual.
    return acabado(base.mark_line(color='#b23a48',strokeWidth=2.5) +
        base.mark_circle(size=80,opacity=0) +
        alt.Chart(pico).mark_circle(size=70,color='#b23a48').encode(x='fecha:T',y='inflacion_alimentos_porcentaje:Q',
            tooltip=[alt.Tooltip('fecha:T',title='Mes',format='%m/%Y'),alt.Tooltip('inflacion_alimentos_porcentaje:Q',title='Inflación interanual (%)',format='.1f')]) +
        alt.Chart(pico).mark_text(align='right',dx=-8,dy=-14,color='#8b2333',fontSize=13).encode(
            x='fecha:T',y='inflacion_alimentos_porcentaje:Q',text='etiqueta:N'))


def grafico2(df):
    base=alt.Chart(df).encode(
        x=alt.X('anio:O',title='Año',axis=alt.Axis(labelAngle=0)),
        y=alt.Y('costo_pesos_por_persona_dia:Q',title='Pesos por persona por día',
                scale=alt.Scale(domain=[0,float(df.costo_pesos_por_persona_dia.max())*1.18]),
                axis=alt.Axis(format=',.0f',tickCount=5)),
        tooltip=[alt.Tooltip('anio:O',title='Año'),alt.Tooltip('costo_pesos_por_persona_dia:Q',title='ARS / persona / día',format=',.2f')])
    ultimo=df.tail(1).assign(etiqueta=lambda d:d.costo_pesos_por_persona_dia.map(lambda v:f'ARS {v:,.2f}'.replace(',','X').replace('.',',').replace('X','.')))
    return acabado(base.mark_line(point=True,color='#2a6f97',strokeWidth=2.5)+
        alt.Chart(ultimo).mark_text(align='right',dx=-5,dy=-16,color='#205777',fontSize=13).encode(
            x='anio:O',y='costo_pesos_por_persona_dia:Q',text='etiqueta:N'))


def contraste(df):
    """La anotación solo aparece si existe la igualdad al redondeo de la fuente."""
    p=df.set_index('codigo_pais')
    if not {'MEX','URY'}.issubset(p.index): return None
    m,u=p.loc['MEX'],p.loc['URY']
    if m.anio != u.anio or round(m.costo_dieta_ppp_por_dia,2)!=round(u.costo_dieta_ppp_por_dia,2): return None
    return dict(costo=float(m.costo_dieta_ppp_por_dia), mexico=float(m.poblacion_sin_acceso_porcentaje),
                uruguay=float(u.poblacion_sin_acceso_porcentaje), diferencia=float(u.poblacion_sin_acceso_porcentaje-m.poblacion_sin_acceso_porcentaje))


def grafico3(df, estilo=None):
    s={**ESTILO_G3, **(estilo or {})}
    datos=df.assign(grupo=df.pais.where(df.pais.isin(['México','Uruguay']),'Otros'))
    colores=s['colores']
    color=alt.Color('grupo:N',scale=alt.Scale(domain=list(colores),range=list(colores.values())),legend=None)
    base=alt.Chart(datos).encode(
        x=alt.X('costo_dieta_ppp_por_dia:Q',title=['Costo PPP por persona','por día (dólares internacionales)'],
                scale=alt.Scale(domain=[float(df.costo_dieta_ppp_por_dia.min())-.35,float(df.costo_dieta_ppp_por_dia.max())+.55],zero=False),
                axis=alt.Axis(format='.2f',tickCount=4)),
        y=alt.Y('poblacion_sin_acceso_porcentaje:Q',title=['Población que no puede','pagar la dieta (%)'],
                scale=alt.Scale(domain=[0,float(df.poblacion_sin_acceso_porcentaje.max())+6])),
        tooltip=[alt.Tooltip('pais:N',title='País'),alt.Tooltip('anio:O',title='Año'),
            alt.Tooltip('costo_dieta_ppp_por_dia:Q',title='PPP / persona / día',format='.2f'),
            alt.Tooltip('poblacion_sin_acceso_porcentaje:Q',title='No puede pagarla (%)',format='.1f')])
    puntos=base.mark_circle(size=s['tamano_punto'],opacity=1).encode(color=color)
    labels=[]
    for pais in datos.pais:
        izq=pais in s['etiquetas_izquierda']
        labels.append(base.transform_filter(alt.datum.pais == pais).mark_text(
                          dx=(-1 if izq else 1)*s['desplazamiento_etiqueta'],align='right' if izq else 'left',
                          dy=s['ajustes_verticales'].get(pais,0),
                          fontSize=s['tamano_etiqueta']).encode(text='pais:N',color=color))
    layers=[puntos,*labels]
    c=contraste(df)
    if s['anotar_contraste'] and c:
        nota=pd.DataFrame([dict(costo_dieta_ppp_por_dia=c['costo'],poblacion_sin_acceso_porcentaje=c['mexico'],y2=c['uruguay'],
            medio=(c['mexico']+c['uruguay'])/2, texto=f"{c['diferencia']:g} pp")])
        # Detrás de los puntos: la regla no debe interceptar el tooltip de México/Uruguay.
        layers.insert(0,alt.Chart(nota).mark_rule(color='#555',strokeDash=[3,3]).encode(x=base.encoding.x,y=base.encoding.y,y2='y2:Q'))
        layers.append(alt.Chart(nota).mark_text(align='right',dx=-8,fontSize=12).encode(
            x=base.encoding.x,y=alt.Y('medio:Q',scale=alt.Scale(domain=[0,float(df.poblacion_sin_acceso_porcentaje.max())+6])),text='texto:N'))
    return acabado(alt.layer(*layers).properties(title=f"Comparación regional · {int(df.anio.iloc[0])}"),s['ancho'],s['alto'])


def construir(tablas):
    return [grafico1(tablas['argentina_inflacion']), grafico2(tablas['argentina_costo_dieta']),
            grafico3(tablas['grafico3_comparacion'])]
