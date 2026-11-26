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
