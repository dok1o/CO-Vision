const DISTRICTS = [
  { id: 'alatau', name: 'Alatau', lat: 43.296, lon: 76.797, x: 190, y: 190 },
  { id: 'almaly', name: 'Almaly', lat: 43.253, lon: 76.928, x: 386, y: 238 },
  { id: 'auezov', name: 'Auezov', lat: 43.238, lon: 76.833, x: 250, y: 278 },
  { id: 'bostandyk', name: 'Bostandyk', lat: 43.191, lon: 76.895, x: 355, y: 356 },
  { id: 'zhetysu', name: 'Zhetysu', lat: 43.301, lon: 76.934, x: 430, y: 158 },
  { id: 'medeu', name: 'Medeu', lat: 43.219, lon: 76.995, x: 514, y: 298 },
  { id: 'nauryzbay', name: 'Nauryzbay', lat: 43.204, lon: 76.774, x: 160, y: 346 },
  { id: 'turksib', name: 'Turksib', lat: 43.319, lon: 77.009, x: 548, y: 118 },
];

const COLORS = { low: '#78e0a0', medium: '#efc75e', high: '#ff7a61' };
const FACTOR_LABELS = { draft: 'Weak draft', thaw: 'Rapid thaw', inversion: 'Inversion', fog: 'Fog / humidity', gust: 'Wind gusts' };
const FORECAST_FIELDS = ['temperature_2m', 'temperature_850hPa', 'relative_humidity_2m', 'wind_speed_10m', 'wind_gusts_10m', 'weather_code'];
const ENSEMBLE_MODEL = 'ecmwf_ifs025';
const ENSEMBLE_MEMBER_SUFFIXES = ['', ...Array.from({ length: 50 }, (_, index) => `_member${String(index + 1).padStart(2, '0')}`)];
const state = { forecasts: new Map(), selected: 'bostandyk', demo: false };
const $ = (id) => document.getElementById(id);

function clamp(value, min = 0, max = 1) { return Math.max(min, Math.min(max, value)); }
function level(score) { return score >= 60 ? 'high' : score >= 35 ? 'medium' : 'low'; }
function levelLabel(score) { return score >= 60 ? 'HIGH RISK' : score >= 35 ? 'WATCH' : 'LOW RISK'; }
function formatHour(iso) { return new Intl.DateTimeFormat('en-GB', { weekday: 'short', hour: '2-digit', minute: '2-digit', hour12: false }).format(new Date(iso)); }
function formatShortHour(iso) { return new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit', hour12: false }).format(new Date(iso)); }

function draftPressure(tempC, flueC = 120, height = 5, pressure = 92000) {
  return 0.0342 * pressure * height * (1 / (tempC + 273.15) - 1 / (flueC + 273.15));
}

function scoreHour(row, temp24hAgo) {
  const temp = Number(row.temperature_2m);
  const t850 = Number(row.temperature_850hPa);
  const rh = Number(row.relative_humidity_2m);
  const wind = Number(row.wind_speed_10m);
  const gust = Number(row.wind_gusts_10m);
  const code = Number(row.weather_code);
  const factors = {
    draft: clamp(1 - draftPressure(temp) / draftPressure(-10)),
    thaw: clamp((temp - temp24hAgo) / 8),
    inversion: Number.isFinite(t850) ? clamp((t850 - temp) / 5) : 0,
    fog: (code === 45 || code === 48 || (rh > 94 && wind < 2.2)) ? 1 : clamp((rh - 82) / 18) * clamp((4 - wind) / 4),
    gust: clamp((gust - 10) / 10),
  };
  const weights = { draft: .32, thaw: .21, inversion: .22, fog: .13, gust: .12 };
  const raw = Object.keys(weights).reduce((sum, key) => sum + weights[key] * factors[key], 0);
  return { score: Math.round(100 * raw), factors };
}

function rowsFromHourly(hourly, memberSuffix = '') {
  return hourly.time.map((time, index) => Object.fromEntries([
    ['time', time],
    ...FORECAST_FIELDS.map((key) => [key, hourly[`${key}${memberSuffix}`]?.[index] ?? null]),
  ]));
}

function analyseForecast(district, rows) {
  const now = Date.now();
  const futureStart = Math.max(0, rows.findIndex((row) => new Date(row.time).getTime() >= now - 60 * 60 * 1000));
  const future = rows.slice(futureStart, futureStart + 48).map((row, idx) => {
    const historyIndex = futureStart + idx - 24;
    const ago = rows[Math.max(0, historyIndex)]?.temperature_2m ?? row.temperature_2m;
    return { ...row, ...scoreHour(row, ago) };
  });
  if (!future.length) throw new Error('No future forecast hours returned');
  const peak = future.reduce((best, row) => row.score > best.score ? row : best, future[0]);
  const highHours = future.filter((row) => row.score >= 60);
  const watchHours = future.filter((row) => row.score >= 35);
  return { district, hours: future, peak, highHours, watchHours };
}

function summarizeEnsemble(memberResults, model = 'ECMWF IFS 0.25°') {
  const counts = memberResults.reduce((total, result) => {
    total[level(result.peak.score)] += 1;
    return total;
  }, { low: 0, medium: 0, high: 0 });
  const memberCount = memberResults.length;
  const percentages = Object.fromEntries(Object.entries(counts).map(([key, count]) => [key, count / memberCount * 100]));
  return {
    model,
    memberCount,
    counts,
    percentages,
    elevatedPercent: percentages.medium + percentages.high,
    highPercent: percentages.high,
  };
}

function analyseEnsemble(district, hourly) {
  const members = ENSEMBLE_MEMBER_SUFFIXES
    .map((suffix) => analyseForecast(district, rowsFromHourly(hourly, suffix)));
  return summarizeEnsemble(members);
}

function demoRows(district, districtIndex, memberIndex = 0) {
  const rows = [];
  const start = new Date(); start.setMinutes(0, 0, 0); start.setHours(start.getHours() - 24);
  for (let i = 0; i < 72; i++) {
    const date = new Date(start.getTime() + i * 3600000);
    const localHour = date.getHours();
    const night = Math.cos((localHour - 4) / 24 * Math.PI * 2);
    const wave = Math.sin((i + districtIndex * 2) / 8);
    const perturbation = memberIndex ? Math.sin((i + memberIndex * 1.7) / 6) * 1.2 + (memberIndex - 25) * .035 : 0;
    const temp = -3 + 5 * night + i * .075 + districtIndex * .12 + perturbation;
    rows.push({
      time: date.toISOString(), temperature_2m: temp, temperature_850hPa: temp + 1.6 + Math.max(0, wave * 2.2),
      relative_humidity_2m: clamp(76 + Math.max(0, night) * 19 + perturbation * 2, 35, 100),
      wind_speed_10m: Math.max(.2, 1.2 + Math.abs(wave) * 3 + perturbation * .2),
      wind_gusts_10m: Math.max(1, 7 + Math.abs(wave) * 9 + perturbation),
      weather_code: localHour > 1 && localHour < 7 && (districtIndex + memberIndex) % 3 === 0 ? 45 : 3,
    });
  }
  return rows;
}

function multiLocationParams(extra = {}) {
  return new URLSearchParams({
    latitude: DISTRICTS.map((district) => district.lat).join(','),
    longitude: DISTRICTS.map((district) => district.lon).join(','),
    hourly: FORECAST_FIELDS.join(','),
    wind_speed_unit: 'ms',
    timezone: 'Asia/Almaty',
    past_hours: '24',
    forecast_hours: '48',
    ...extra,
  });
}

async function fetchJson(url, label) {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${label} returned ${response.status}`);
  return response.json();
}

async function fetchDeterministicForecasts() {
  const params = multiLocationParams();
  const data = await fetchJson(`https://api.open-meteo.com/v1/forecast?${params}`, 'Weather API');
  const locations = Array.isArray(data) ? data : [data];
  if (locations.length !== DISTRICTS.length) throw new Error('Weather API returned an unexpected location count');
  return locations.map((location, index) => analyseForecast(DISTRICTS[index], rowsFromHourly(location.hourly)));
}

async function fetchEnsembleForecasts() {
  const params = new URLSearchParams({
    ...Object.fromEntries(multiLocationParams({ models: ENSEMBLE_MODEL })),
  });
  const data = await fetchJson(`https://ensemble-api.open-meteo.com/v1/ensemble?${params}`, 'Ensemble API');
  const locations = Array.isArray(data) ? data : [data];
  if (locations.length !== DISTRICTS.length) throw new Error('Ensemble API returned an unexpected location count');
  return locations.map((location, index) => analyseEnsemble(DISTRICTS[index], location.hourly));
}

function strongestFactors(factors) {
  return Object.entries(factors).sort((a, b) => b[1] - a[1]).filter(([, value]) => value > .18).slice(0, 2);
}

function whatText(result) {
  const names = {
    draft: 'warmer outdoor air is weakening chimney draft', thaw: 'a rapid thaw is reducing the temperature difference',
    inversion: 'warmer air above the city may trap emissions', fog: 'calm, humid or foggy air is limiting dispersion',
    gust: 'wind gusts may disturb the chimney flow',
  };
  const strongest = strongestFactors(result.peak.factors);
  if (!strongest.length) return 'No strong weather driver is present. Chimney draft should remain comparatively stable.';
  return strongest.map(([key]) => names[key]).join(' and ').replace(/^./, (s) => s.toUpperCase()) + '.';
}

function whenText(result) {
  const hours = result.highHours.length ? result.highHours : result.watchHours;
  if (!hours.length) return 'No elevated weather-risk window is expected in the next 48 hours.';
  const kind = result.highHours.length ? 'highest-risk' : 'watch';
  return `The ${kind} window is ${formatHour(hours[0].time)}–${formatShortHour(hours[hours.length - 1].time)}; peak at ${formatHour(result.peak.time)}.`;
}

function actionText(score) {
  if (score >= 60) return 'Ventilate before sleep, keep the damper open while fuel is burning, and test your CO alarm. If an alarm sounds or anyone feels unwell, leave immediately and call 112.';
  if (score >= 35) return 'Check the chimney and CO alarm, ventilate the room, and never close the damper while fuel is still burning.';
  return 'Keep your certified CO alarm active and maintain normal ventilation. Continue routine chimney and appliance checks.';
}

function renderMap() {
  const group = $('map-markers'); group.textContent = '';
  DISTRICTS.forEach((district) => {
    const result = state.forecasts.get(district.id); if (!result) return;
    const risk = level(result.peak.score); const color = COLORS[risk];
    const g = document.createElementNS('http://www.w3.org/2000/svg', 'g');
    g.classList.add('district-marker'); if (district.id === state.selected) g.classList.add('selected');
    g.setAttribute('transform', `translate(${district.x} ${district.y})`); g.setAttribute('tabindex', '0'); g.setAttribute('role', 'button');
    g.setAttribute('aria-label', `${district.name}: risk ${result.peak.score} out of 100`);
    g.innerHTML = `<circle class="marker-halo" r="27" fill="${color}" filter="url(#glow)"/><circle class="marker-core" r="17" fill="${color}"/><text class="marker-score" y="1">${result.peak.score}</text><text class="marker-label" x="25" y="5">${district.name}</text>`;
    const select = () => { state.selected = district.id; $('district-select').value = district.id; renderAll(); };
    g.addEventListener('click', select); g.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') select(); });
    group.appendChild(g);
  });
}

function renderDetails(result) {
  const score = result.peak.score; const risk = level(score); const color = COLORS[risk];
  $('risk-score').textContent = score; $('risk-badge').textContent = levelLabel(score); $('risk-badge').className = `risk-badge ${risk}`;
  $('risk-meter-fill').style.width = `${score}%`; $('risk-meter-fill').style.background = color;
  $('what-text').textContent = whatText(result); $('when-text').textContent = whenText(result);
  if (result.ensemble) {
    const { memberCount, percentages, elevatedPercent, highPercent } = result.ensemble;
    $('confidence-text').textContent = `${memberCount} ECMWF scenarios: ${Math.round(elevatedPercent)}% reach watch or high risk; ${Math.round(highPercent)}% reach high risk.`;
    $('ensemble-low').style.width = `${percentages.low}%`;
    $('ensemble-watch').style.width = `${percentages.medium}%`;
    $('ensemble-high').style.width = `${percentages.high}%`;
    $('ensemble-low-label').textContent = `${Math.round(percentages.low)}%`;
    $('ensemble-watch-label').textContent = `${Math.round(percentages.medium)}%`;
    $('ensemble-high-label').textContent = `${Math.round(percentages.high)}%`;
    $('ensemble-bar').setAttribute('aria-label', `${Math.round(percentages.low)} percent low, ${Math.round(percentages.medium)} percent watch, ${Math.round(percentages.high)} percent high across ${memberCount} scenarios`);
  } else {
    $('confidence-text').textContent = 'The ensemble feed is unavailable. No confidence percentage is claimed from the deterministic forecast alone.';
    ['ensemble-low', 'ensemble-watch', 'ensemble-high'].forEach((id) => { $(id).style.width = '0'; });
    ['ensemble-low-label', 'ensemble-watch-label', 'ensemble-high-label'].forEach((id) => { $(id).textContent = '--'; });
  }
  $('action-text').textContent = actionText(score);
}

function renderChart(result) {
  const width = 1000, height = 210, padX = 28, padY = 18;
  const x = (i) => padX + i * (width - padX * 2) / (result.hours.length - 1);
  const y = (score) => height - padY - score * (height - padY * 2) / 100;
  const points = result.hours.map((h, i) => `${x(i)},${y(h.score)}`).join(' ');
  const area = `${padX},${height - padY} ${points} ${x(result.hours.length - 1)},${height - padY}`;
  const peakIndex = result.hours.indexOf(result.peak);
  const labels = [0, 12, 24, 36, 47].map((i) => `<text class="chart-label" x="${x(i)}" y="205" text-anchor="middle">${formatHour(result.hours[i].time)}</text>`).join('');
  $('timeline-chart').innerHTML = `<svg class="chart-svg" viewBox="0 0 ${width} ${height}" preserveAspectRatio="none"><defs><linearGradient id="chartGradient" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c7ff68" stop-opacity=".22"/><stop offset="1" stop-color="#c7ff68" stop-opacity="0"/></linearGradient></defs>${[25,50,75].map(v=>`<line class="chart-grid" x1="${padX}" x2="${width-padX}" y1="${y(v)}" y2="${y(v)}"/>`).join('')}<line class="chart-threshold" x1="${padX}" x2="${width-padX}" y1="${y(60)}" y2="${y(60)}"/><polygon class="chart-area" points="${area}"/><polyline class="chart-line" points="${points}"/><circle class="chart-dot" cx="${x(peakIndex)}" cy="${y(result.peak.score)}" r="6"/>${labels}</svg>`;
  $('peak-time').textContent = `${result.peak.score}/100 · ${formatHour(result.peak.time)}`;
}

function renderFactors(result) {
  const contributions = Object.entries(result.peak.factors).sort((a,b) => b[1]-a[1]);
  $('factor-bars').innerHTML = contributions.map(([key, value]) => `<div class="factor"><div class="factor-top"><span>${FACTOR_LABELS[key]}</span><strong>${Math.round(value * 100)}%</strong></div><div class="factor-track"><i style="width:${Math.round(value * 100)}%"></i></div></div>`).join('');
}

function renderCitySummary() {
  const all = [...state.forecasts.values()]; if (!all.length) return;
  const top = all.reduce((best, item) => item.peak.score > best.peak.score ? item : best, all[0]);
  $('city-risk-number').textContent = top.peak.score; $('city-risk-label').textContent = levelLabel(top.peak.score);
  $('city-risk-window').textContent = `${top.district.name} peaks ${formatHour(top.peak.time)}`;
  $('summary-ring').style.borderColor = `${COLORS[level(top.peak.score)]}70`;
}

function renderAll() {
  renderMap(); renderCitySummary(); const result = state.forecasts.get(state.selected); if (!result) return;
  renderDetails(result); renderChart(result); renderFactors(result);
}

async function loadForecasts() {
  $('refresh-btn').classList.add('spinning'); $('status-banner').hidden = true;
  try {
    const results = await fetchDeterministicForecasts();
    let ensembleWarning = '';
    try {
      const ensembles = await fetchEnsembleForecasts();
      results.forEach((result, index) => { result.ensemble = ensembles[index]; });
    } catch (ensembleError) {
      console.warn('Ensemble forecast unavailable.', ensembleError);
      ensembleWarning = 'The live forecast loaded, but the 51-member ensemble feed is unavailable. Confidence percentages are hidden rather than replaced with a heuristic.';
    }
    results.forEach((result) => state.forecasts.set(result.district.id, result)); state.demo = false;
    $('updated-at').textContent = `Updated ${new Intl.DateTimeFormat('en-GB', { hour: '2-digit', minute: '2-digit' }).format(new Date())}`;
    if (ensembleWarning) { $('status-banner').textContent = ensembleWarning; $('status-banner').hidden = false; }
  } catch (error) {
    console.warn('Live forecast unavailable; using demo data.', error); state.demo = true;
    DISTRICTS.forEach((district, districtIndex) => {
      const result = analyseForecast(district, demoRows(district, districtIndex));
      const demoMembers = ENSEMBLE_MEMBER_SUFFIXES.map((_, memberIndex) => analyseForecast(district, demoRows(district, districtIndex, memberIndex)));
      result.ensemble = summarizeEnsemble(demoMembers, 'Demonstration ensemble');
      state.forecasts.set(district.id, result);
    });
    $('status-banner').textContent = 'Live weather is unavailable. Showing a clearly marked demonstration ensemble so the interface remains testable; these percentages are not a live forecast.';
    $('status-banner').hidden = false; $('updated-at').textContent = 'Demo forecast';
  } finally { $('refresh-btn').classList.remove('spinning'); renderAll(); }
}

function init() {
  $('district-select').innerHTML = DISTRICTS.map((d) => `<option value="${d.id}">${d.name} District</option>`).join('');
  $('district-select').value = state.selected;
  $('district-select').addEventListener('change', (event) => { state.selected = event.target.value; renderAll(); });
  $('refresh-btn').addEventListener('click', loadForecasts);
  loadForecasts();
}

init();
