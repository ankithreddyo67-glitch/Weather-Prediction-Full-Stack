function makeModel(training) {
  const mean = units.map((_, i) => training.reduce((sum, row) => sum + row.x[i], 0) / training.length);
  const scale = mean.map((m, i) => Math.sqrt(training.reduce((sum, row) => sum + (row.x[i]-m)**2, 0) / training.length) || 1);
  return values => {
    const nearest = [];
    for (const row of training) {
      const distance = row.x.reduce((sum, x, i) => sum + ((x - values[i])/scale[i])**2, 0);
      if (nearest.length === 5 && distance >= nearest[4].distance) continue;
      nearest.push({distance, y:row.y});
      nearest.sort((a,b) => a.distance-b.distance);
      if (nearest.length > 5) nearest.pop();
    }
    const weights = nearest.map(row => 1/(0.1 + Math.sqrt(row.distance)));
    const total = weights.reduce((sum, w) => sum + w, 0);
    return units.map((_, i) => nearest.reduce((sum, row, j) => sum + row.y[i] * weights[j], 0)/total);
  };
}
