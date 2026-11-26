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

