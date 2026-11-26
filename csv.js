function readCsv(text) {
  const [header, ...lines] = text.trim().split(/\r?\n/);
  if (header.toLowerCase().split(',').map(x => x.trim()).join(',') !== 'date,temperature,humidity,rainfall') {
    throw new Error('Use the four columns shown under CSV format.');
  }
  if (lines.length < 31 || lines.length > 20000) throw new Error('Supply 31 to 20,000 daily rows.');
  const data = lines.map((line, i) => {
    const [date, ...fields] = line.split(',').map(x => x.trim());
    const values = fields.map(Number);
    const time = Date.parse(date);
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date) || !Number.isFinite(time) ||
        new Date(time).toISOString().slice(0,10) !== date || fields.length !== 3 ||
        fields.some(x => !x) || values.some(x => !Number.isFinite(x)) ||
        values[0] < -90 || values[0] > 65 || values[1] < 0 || values[1] > 100 || values[2] < 0 ||
        values[2] > 10000) {
      throw new Error('Invalid reading or date on CSV line ' + (i + 2) + '.');
    }
    return {date, values};
  }).sort((a, b) => a.date.localeCompare(b.date));
  if (data.some((row, i) => i && Date.parse(row.date)-Date.parse(data[i-1].date) !== day)) {
    throw new Error('Dates must be unique and consecutive.');
  }
  return data;
}
