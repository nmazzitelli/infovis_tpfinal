"""Integrantes y resumen del contraste guardado con Data360."""
from datetime import datetime, timezone

from preparar_datos import PAISES, SERIES

INTEGRANTES = 'Nicolás Mazzitelli, Franco Ferrari y Mateo Pirola'


def estado_contraste(reporte):
    esperadas = {(serie, pais) for serie in SERIES for pais in PAISES}
    consultas = reporte.get('consultas', [])
    recibidas = {(c.get('serie'), c.get('country')) for c in consultas}
    if (reporte.get('errores') or recibidas != esperadas
            or len(consultas) != len(esperadas)):
        return 'incompleto'
    if not all(c.get('coincide_con_original') is True for c in consultas):
        return 'diferencias'
    return 'coincidente'


def resumen_contraste(reporte):
    try:
        momento = datetime.fromisoformat(reporte['checked_at'])
        if momento.tzinfo is None:
            raise ValueError('Falta la zona horaria del contraste')
        fecha = momento.astimezone(timezone.utc).strftime('%d/%m/%Y')
    except (KeyError, ValueError, TypeError):
        return 'No hay un contraste con fecha válida registrado para esta descarga.'
    estado = estado_contraste(reporte)
    total = len(SERIES) * len(PAISES)
    if estado == 'coincidente':
        return (f'El contraste del {fecha} (UTC) completó las {total} consultas '
                'país/indicador: los períodos, las unidades y los valores coinciden con los originales.')
    if estado == 'diferencias':
        diferencias = sum(c.get('coincide_con_original') is not True for c in reporte['consultas'])
        return (f'El contraste del {fecha} (UTC) encontró diferencias en {diferencias} '
                f'de las {total} consultas. Los gráficos conservan la descarga original.')
    return (f'El contraste del {fecha} (UTC) quedó incompleto. '
            'Los gráficos conservan la descarga original; no se afirma una coincidencia total con la API.')
