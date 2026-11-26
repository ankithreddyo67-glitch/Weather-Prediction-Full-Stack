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
