/* Local evidence panel. Generated data comes from python -m model.export_dashboard. */
(function () {
  'use strict';
  const escape = (value) => String(value).replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const metric = (name, value) => `<article><small>${name}</small><p><strong>${escape(value)}</strong></p></article>`;
  function render(data) {
    const b = data.backtest_results, s = data.sensitivity;
    const total = Object.values(b.winter.districts).reduce((n, d) => n + d.nights, 0);
    const redTotal = Object.values(b.winter.districts).reduce((n, d) => n + d.red_nights, 0);
    return `<h2>Backtest and sensitivity</h2>
      <p>Small news-based sample; calibration on Emergency Dept alarm logs is our pilot request. Six-case results are exploratory. A green weather score does not establish safe indoor air.</p>
      <div class="validation-metrics">${metric('Incident nights / red', `${b.cases.n} / ${b.cases.red_nights}`)}${metric('Control nights / red', `${b.controls.n} / ${b.controls.red_nights}`)}${metric('Mean index: cases / controls', `${b.cases.mean_index.toFixed(2)} / ${b.controls.mean_index.toFixed(2)}`)}${metric('Winter district-nights / red', `${total} / ${redTotal}`)}${metric('Winter city nights / red', `${b.winter.nights} / ${b.winter.city_red_nights}`)}${metric('Documented unique events', b.incident_registry.unique_incident_location_dates)}</div>
      <p>Winter: ${escape(b.winter.start)} to ${escape(b.winter.end)}. Citywide incident coverage is unknown. Controls are matched by location, month, year and weekday; their true incident status is unknown.</p>
      <details><summary>Weight sensitivity: ${s.variants.length} variations (each weight ±20%, renormalised)</summary>
      <div style="overflow:auto"><table><thead><tr><th>Weight</th><th>Change</th><th>Case mean</th><th>Control mean</th><th>Red cases</th><th>Red controls</th><th>City red nights</th></tr></thead><tbody>${s.variants.map(v => `<tr><td>${escape(v.factor)}</td><td>${Math.round(v.relative_change * 100)}%</td><td>${v.cases.mean_index}</td><td>${v.controls.mean_index}</td><td>${v.cases.red_nights}</td><td>${v.controls.red_nights}</td><td>${v.winter_city_red_nights}</td></tr>`).join('')}</tbody></table></div></details>
      <h3>Historical replay · ERA5 archive</h3><p>Inversion proxied by humidity + calm wind. Reconstructed full-night peaks may occur after the event; this is not an advance forecast.</p>
      <label for="validation-case">Documented incident (outside Almaty)</label>
      <select id="validation-case">${b.studies.map((v, i) => `<option value="${i}">${escape(v.place)} · ${escape(v.night)}</option>`).join('')}</select>
      <div id="validation-replay"></div><p>${escape(b.cohort_selection_note)}</p>`;
  }
  function replay(study) {
    const rows = study.timeline, y = v => 150 - v * 1.2;
    const x = i => 40 + i * 720 / Math.max(1, rows.length - 1);
    const points = rows.map((r, i) => `${x(i)},${y(r.index)}`).join(' ');
    const i = rows.findIndex(r => r.night === study.night);
    const source = /^https?:\/\//.test(study.source) ? study.source : '#';
    return `<p><strong>${escape(study.place)} · ${escape(study.night)} · index ${study.index.toFixed(2)}</strong> · <a href="${escape(source)}" target="_blank" rel="noreferrer">Incident source</a></p>
      <svg role="img" aria-label="Index seven nights before and after incident; red threshold 60" viewBox="0 0 800 190" style="width:100%;max-height:240px;background:#fafbf9"><line x1="40" x2="760" y1="${y(60)}" y2="${y(60)}" stroke="#c54c36" stroke-dasharray="4 4"/><text x="42" y="${y(60)-5}" font-size="12">Red threshold 60</text><polyline points="${points}" fill="none" stroke="#17824f" stroke-width="3"/><circle cx="${x(i)}" cy="${y(study.index)}" r="6" fill="#d89b00"/>${[0, i, rows.length-1].map(n => `<text x="${x(n)}" y="178" text-anchor="middle" font-size="12">${escape(rows[n].night)}</text>`).join('')}</svg>
      <details><summary>Exact timeline and matched control scores</summary><p>${rows.map(r => `${escape(r.night)}: ${r.index.toFixed(2)}${r.night === study.night ? ' (incident)' : ''}`).join(' · ')}</p><p>Controls: ${study.controls.map(r => `${escape(r.night)}: ${r.index.toFixed(2)}`).join(' · ')}</p></details>`;
  }
  if (typeof module !== 'undefined') module.exports = {render, replay};
  if (typeof document === 'undefined') return;
  const root = document.getElementById('validation');
  if (!window.CO_VALIDATION) { root.textContent = 'Validation data unavailable. Run python -m model.export_dashboard.'; return; }
  root.innerHTML = render(window.CO_VALIDATION);
  const select = document.getElementById('validation-case');
  const update = () => { document.getElementById('validation-replay').innerHTML = replay(window.CO_VALIDATION.backtest_results.studies[Number(select.value)]); };
  select.addEventListener('change', update); update();
})();
