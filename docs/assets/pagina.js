/* Especificaciones generadas por Altair. Sin consultas remotas ni datos ocultos. */
window.addEventListener('DOMContentLoaded', () => {
  const specs = JSON.parse(document.getElementById('especificaciones').textContent);
  const locale = {decimal: ',', thousands: '.', grouping: [3], currency: ['$', ''], minus: '−', percent: '%'};
  window.chartViews = [];
  window.chartsReady = Promise.all(specs.map(async (spec, i) => {
    const el = document.getElementById(`grafico${i + 1}`);
    const backup = el.innerHTML;
    spec.width = el.clientWidth;
    spec.autosize = {type: 'fit', contains: 'padding', resize: true};
    if (innerWidth < 600 && i === 1) spec.layer[0].encoding.x.axis.labelExpr = 'datum.value % 2 ? datum.label : ""';
    try {
      const result = await vegaEmbed(el, spec, {actions: false, renderer: 'svg', formatLocale: locale});
      window.chartViews[i] = result.view;
      el.dataset.loaded = 'true';
      new ResizeObserver(() => result.view.width(el.clientWidth).runAsync()).observe(el);
      return true;
    } catch (error) {
      el.innerHTML = backup;
      el.dataset.loaded = 'false';
      console.error(`No se pudo cargar el gráfico ${i + 1}`, error);
      return false;
    }
  }));
});
