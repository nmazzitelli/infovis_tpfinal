"""Textos y cifras compartidos por notebook y página, calculados desde los originales."""
from graficos import contraste


def numero(v,dec=1):
    return f'{v:,.{dec}f}'.replace(',','X').replace('.',',').replace('X','.')


def historia(t):
    i=t['argentina_inflacion']; a=t['argentina_costo_dieta'].set_index('anio'); r=t['grafico3_comparacion']
    pico=i.loc[i.inflacion_alimentos_porcentaje.idxmax()]
    meses=['enero','febrero','marzo','abril','mayo','junio','julio','agosto','septiembre','octubre','noviembre','diciembre']
    fecha=lambda f:f"{meses[int(f[5:7])-1]} de {f[:4]}"
    minimo=i[i.fecha>pico.fecha].sort_values('inflacion_alimentos_porcentaje').iloc[0]
    ultimo=i.iloc[-1]; cambio=(a.loc[2025,'costo_pesos_por_persona_dia']/a.loc[2024,'costo_pesos_por_persona_dia']-1)*100
    c=contraste(r); anio=int(r.anio.iloc[0])
    regional=(f"En {anio}, México y Uruguay registran el mismo costo al redondeo publicado: {numero(c['costo'],2)} dólares PPP por persona por día. "
        f"Sin embargo, el {numero(c['mexico'],0)}% de la población mexicana y el {numero(c['uruguay'],0)}% de la uruguaya no podía pagar esa dieta: una diferencia de {numero(c['diferencia'],0)} puntos porcentuales." if c else
        f"La comparación de {anio} reúne ocho países con datos de costo y accesibilidad del mismo año.")
    return dict(
        titulo='Comer saludable, ¿a qué costo?',
        bajada='Entre 2017 y 2025, el costo de una dieta saludable aumentó en Argentina. La inflación alimentaria se desaceleró después del pico de 2024. En ocho países de la región, comparamos cuánto cuesta esa dieta y qué proporción de la población no puede pagarla.',
        pregunta='¿Cómo evolucionaron la inflación alimentaria y el costo de una dieta saludable en Argentina, y qué relación se observa entre costo y accesibilidad en los ocho países latinoamericanos con datos?',
        inflacion=f"La inflación alimentaria interanual, observada mensualmente, alcanzó el máximo del período en {fecha(pico.fecha)}: {numero(pico.inflacion_alimentos_porcentaje)}%. Después bajó hasta {numero(minimo.inflacion_alimentos_porcentaje)}% en {fecha(minimo.fecha)}, pero cerró {fecha(ultimo.fecha)} en {numero(ultimo.inflacion_alimentos_porcentaje)}%. La desaceleración no fue continua hasta el final. Una tasa menor indica aumentos más lentos frente al mismo mes del año anterior; no una baja del nivel de precios.",
        costo=f"El costo estimado de una dieta saludable pasó de {numero(a.loc[2017,'costo_pesos_por_persona_dia'],2)} pesos por persona por día en 2017 a {numero(a.loc[2025,'costo_pesos_por_persona_dia'],2)} en 2025. Entre 2024 y 2025 subió {numero(cambio)}%, desde {numero(a.loc[2024,'costo_pesos_por_persona_dia'],2)} pesos diarios. Son pesos corrientes: esta serie no mide por sí sola el poder adquisitivo, porque no se analizaron ingresos ni se deflactó el costo.",
        regional=regional,
        cierre='Los datos muestran una inflación alimentaria argentina menor que en el pico de 2024 y un costo nominal de la dieta mayor en 2025. En los ocho países comparados, costos PPP similares pueden coexistir con porcentajes distintos de población que no puede pagar la dieta. El precio por sí solo no describe esa diferencia. No se midió el efecto de los ingresos ni se probó una relación causal.',
        limites='La inflación se observa mensualmente y expresa una variación interanual; el costo y la accesibilidad son estimaciones anuales. Para Argentina usamos pesos corrientes y para la comparación entre países, dólares internacionales PPP. Los ocho países seleccionados no representan a toda Latinoamérica. Argentina queda fuera de esa comparación porque la fuente no publica su costo PPP ni su accesibilidad. La falta de acceso económico tampoco equivale a una medición de consumo o de hambre.',
        anio=anio, aumento_nominal=cambio)
