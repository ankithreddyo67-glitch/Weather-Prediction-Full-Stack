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
