$('sample').addEventListener('click', () => {
  const csv = ['date,temperature,humidity,rainfall', ...demo.map(row => [row.date,...row.values].join(','))].join('\n');
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([csv], {type:'text/csv'}));
  link.download = 'synthetic-weather-sample.csv';
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
});
