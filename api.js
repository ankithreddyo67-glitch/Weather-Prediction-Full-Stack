async function api(path, options) {
  const response = await fetch(path, options);
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'The server could not complete the request.');
  return result;
}
async function refreshHistory() {
  const status = $('historyStatus');
  try {
    const {records} = await api('/api/history');
    $('historyRows').replaceChildren(...records.map(record => {
      const tr = document.createElement('tr');
      const cells = [record.dataset_name, fmt(record.predicted_temperature) + ' °C',
        fmt(record.predicted_humidity) + ' %', fmt(record.predicted_rainfall) + ' mm',
        record.created_at];
      for (const value of cells) {
        const cell = document.createElement('td');
        cell.textContent = value;
        tr.append(cell);
      }
      return tr;
    }));
    status.textContent = records.length ? '' : 'No predictions saved yet.';
  } catch (error) {
    status.textContent = error.message;
  }
}
