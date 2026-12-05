const assert = require('node:assert/strict');
const { RISK_WEIGHTS, DEVICES, REPLAY_CASES, scoreHour, frostRunForDate, alertEndpoint, alertPayload, archiveParams } = require('../web/app.js');

assert.deepEqual(RISK_WEIGHTS, {
  draft: 0.30,
  thaw: 0.20,
  inversion: 0.20,
  fog: 0.10,
  gust: 0.10,
  frost: 0.10,
});
assert.deepEqual(DEVICES, {
  stove: { flueTemperature: 200, multiplier: 1.0 },
  open_chamber: { flueTemperature: 120, multiplier: 1.0 },
  closed_chamber: { flueTemperature: 120, multiplier: 0.4 },
});

const fixture = {
  temperature_2m: -2,
  temperature_850hPa: 1,
  relative_humidity_2m: 96,
  wind_speed_10m: 1.5,
  wind_gusts_10m: 16,
  weather_code: 3,
};
const result = scoreHour(fixture, -12, 2, 'open_chamber');

// Same fixture evaluated by Nura/model/index.py: factors_for_hour + index_points.
assert.equal(result.score, 57.343470593);
assert.equal(result.factors.frost, 2 / 3);
assert.equal(result.factors.fog, 1);
assert.equal(scoreHour(fixture, -12, 2, 'stove').score, 56.6609239307);
assert.equal(scoreHour(fixture, -12, 2, 'closed_chamber').score, 22.9373882372);

const rows = [];
for (const [date, minimum] of [['2026-01-01', -18], ['2026-01-02', -16], ['2026-01-03', -15], ['2026-01-04', -20]]) {
  for (let hour = 0; hour < 24; hour += 1) {
    rows.push({ time: `${date}T${String(hour).padStart(2, '0')}:00`, temperature_2m: hour === 5 ? minimum : -10 });
  }
}
assert.equal(frostRunForDate(rows, '2026-01-03'), 2);
assert.equal(frostRunForDate(rows, '2026-01-04'), 0, 'A day with a −15 °C minimum breaks the strict below −15 °C run');
assert.equal(frostRunForDate(rows, '2026-01-05'), 1);
assert.equal(alertEndpoint('https://alerts.example.kz'), 'https://alerts.example.kz/api/alert');
assert.equal(alertEndpoint('https://alerts.example.kz/api/alert'), 'https://alerts.example.kz/api/alert');
assert.deepEqual(alertPayload({ district: { names: { en: 'Nauryzbay' } } }), { district: 'Nauryzbay', force: true });
assert.equal(REPLAY_CASES.length, 3);
assert.equal(archiveParams(REPLAY_CASES[0]).get('start_date'), '2021-02-24');
assert.equal(archiveParams(REPLAY_CASES[0]).get('end_date'), '2021-03-01');

console.log(`Model parity OK: ${result.score}`);
