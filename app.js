'use strict';
const $ = id => document.getElementById(id);
const inputs = ['temp', 'humidity', 'rain'].map($);
const units = ['°C', '%', 'mm'];
const labels = ['Temperature', 'Humidity', 'Rainfall'];
const day = 86400000;
const fmt = value => value.toFixed(1);
const demo = Array.from({length: 120}, (_, i) => ({
  date: new Date(Date.UTC(2025, 5, 1) + i * day).toISOString().slice(0, 10),
  values: [28 + 4*Math.cos(i/9) + 1.5*Math.sin(i*1.3),
    72 - 12*Math.cos(i/9) + 7*Math.sin(i/3),
    Math.max(0, 9*Math.sin(i/3) - 6*Math.cos(i/9) - 3)].map(x => Number(fmt(x)))
}));
let rows, pairs, name;

let forecastAttempt = 0;
const submit = $('forecast').querySelector('button[type=submit], button:not([type])');

async function predict(event) {
  event?.preventDefault();
  const attempt = ++forecastAttempt;
  const observation = inputs.map(input => input.valueAsNumber);
  const matchesLatest = observation.every((v, i) => v === rows.at(-1).values[i]);
  const nextDate = new Date(Date.parse(rows.at(-1).date) + day).toISOString().slice(0,10);
  const save = Boolean(event);
  const note = $('predictionNote');
  submit.disabled = true;
  note.textContent = 'Calculating prediction…';
  try {
    const result = await api('/api/predict', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({observation, readings: rows.map(row => row.values), source: name, save})
    });
    if (result.saved) refreshHistory();
    if (attempt !== forecastAttempt) return;
    result.prediction.forEach((value, i) => {
      $(['pTemp', 'pHumidity', 'pRain'][i]).textContent = fmt(value) + ' ' + units[i];
    });
    const description = matchesLatest ? 'Prediction for ' + nextDate + '.' :
      'Prediction for the day after your entered observation.';
    note.textContent = [description, result.warning || (result.saved ? 'Saved to MySQL.' : '')].filter(Boolean).join(' ');
  } catch (error) {
    if (attempt !== forecastAttempt) return;
    ['pTemp', 'pHumidity', 'pRain'].forEach(id => { $(id).textContent = '—'; });
    note.textContent = error.message;
  } finally {
    if (attempt === forecastAttempt) submit.disabled = false;
  }
}
function useLatest() {
  inputs.forEach((input,i) => {input.value = rows.at(-1).values[i];});
  predict();
}
function load(data, title) {
  rows = data;
  name = title;
  pairs = rows.slice(0,-1).map((row,i) => ({x:row.values,y:rows[i+1].values}));
  const cutoff = Math.floor(pairs.length*.8);
  const test = pairs.slice(cutoff);
  const evaluate = makeModel(pairs.slice(0,cutoff));
  const errors = [0,0,0], baseline = [0,0,0];
  test.forEach(row => evaluate(row.x).forEach((v,i) => {
    errors[i] += Math.abs(v-row.y[i]);
    baseline[i] += Math.abs(row.x[i]-row.y[i]);
  }));
  $('scores').replaceChildren(...labels.map((label,i) => {
    const tr = document.createElement('tr');
    [label, fmt(errors[i]/test.length)+' '+units[i], fmt(baseline[i]/test.length)+' '+units[i]].forEach((value,j) => {
      const cell = document.createElement(j === 0 ? 'th' : 'td');
      if (j === 0) cell.scope = 'row';
      cell.textContent = value;
      tr.append(cell);
    });
    return tr;
  }));
  $('source').textContent = name + ' · ' + rows.length + ' daily readings';
  $('split').textContent = cutoff + ' training pairs and ' + test.length + ' later test pairs.';
  const history = rows.slice(-14);
  const max = Math.max(...history.map(row => row.values[2]),1);
  $('chart').replaceChildren(...history.map(row => {
    const bar = document.createElement('span');
    bar.style.height = (3 + row.values[2]/max*63) + 'px';
    bar.title = row.date + ' · ' + fmt(row.values[2]) + ' mm';
    return bar;
  }));
  $('chartCaption').textContent = history[0].date + ' to ' + history.at(-1).date +
    ' · Peak ' + fmt(Math.max(...history.map(row => row.values[2]))) + ' mm';

  useLatest();
}
let uploadAttempt = 0;
$('forecast').addEventListener('submit', predict);
$('latest').addEventListener('click', useLatest);
$('reset').addEventListener('click', () => {
  uploadAttempt++;
  $('upload').value = '';
  $('uploadStatus').classList.remove('error');
  $('uploadStatus').textContent = 'Using synthetic demo data.';
  load(demo,'Synthetic demo data');
});
$('upload').addEventListener('change', async event => {
  const attempt = ++uploadAttempt;
  const file = event.target.files[0];
  if (!file) return;
  const status = $('uploadStatus');
  try {
    if (file.size > 3000000) throw new Error('Use a CSV smaller than 3 MB.');
    const csv = await file.text();
    if (attempt !== uploadAttempt) return;
    load(readCsv(csv), file.name.slice(0, 255));
    status.classList.remove('error');
    status.textContent = 'CSV loaded for this session.';
  } catch (error) {
    if (attempt !== uploadAttempt) return;
    status.classList.add('error');
    status.textContent = error.message + ' Current data is still active.';
    event.target.value = '';
  }
});
$('sample').addEventListener('click', () => {
  const csv = ['date,temperature,humidity,rainfall', ...demo.map(row => [row.date,...row.values].join(','))].join('\n');
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([csv], {type:'text/csv'}));
  link.download = 'synthetic-weather-sample.csv';
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
});
$('uploadStatus').textContent = 'Using synthetic demo data.';
load(demo,'Synthetic demo data');


refreshHistory();
