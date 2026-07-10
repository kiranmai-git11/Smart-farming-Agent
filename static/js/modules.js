/* ============================================================
   modules.js  —  Smart Farming Agent (Kiranmai Kandhari)
   Shared utilities for crop/soil/pest module pages
   ============================================================ */

'use strict';

// Market price refresh via AJAX
async function refreshMarketPrices(crop, tableBodyId) {
  const url = '/api/market-prices' + (crop ? '?crop=' + encodeURIComponent(crop) : '');
  try {
    const res  = await fetch(url);
    const data = await res.json();
    const tbody = document.getElementById(tableBodyId);
    if (!tbody || !Array.isArray(data)) return;

    tbody.innerHTML = data.map((p, i) => `
      <tr>
        <td>${i + 1}</td>
        <td><strong>${p.crop}</strong></td>
        <td>${p.mandi}</td>
        <td><small class="badge bg-light text-dark border">${p.state}</small></td>
        <td><strong class="${p.above_msp === true ? 'text-success' : p.above_msp === false ? 'text-danger' : ''}">
          ₹${p.price}</strong></td>
        <td>${p.msp ? '₹' + p.msp : '—'}</td>
        <td>${renderMspBadge(p.above_msp)}</td>
        <td>${renderTrend(p.trend)}</td>
        <td><small class="text-muted">${p.date}</small></td>
      </tr>
    `).join('');
  } catch (err) {
    console.error('Market refresh error:', err);
  }
}

function renderMspBadge(above_msp) {
  if (above_msp === true)  return '<span class="badge bg-success-subtle text-success">Above MSP</span>';
  if (above_msp === false) return '<span class="badge bg-danger-subtle text-danger">Below MSP</span>';
  return '<span class="badge bg-secondary-subtle text-secondary">No MSP</span>';
}

function renderTrend(trend) {
  if (trend.includes('↑')) return '<span class="text-success fw-500">' + trend + '</span>';
  if (trend.includes('↓')) return '<span class="text-danger fw-500">'  + trend + '</span>';
  return '<span class="text-muted">' + trend + '</span>';
}

// Weather refresh via AJAX (updates a simple display block)
async function refreshWeather(city, displayId) {
  const url = '/api/weather-advice?city=' + encodeURIComponent(city || 'New Delhi');
  try {
    const res  = await fetch(url);
    const data = await res.json();
    const el   = document.getElementById(displayId);
    if (!el) return;
    el.innerHTML = `
      <strong>${data.temp}°C</strong> · ${data.description} · 
      Humidity ${data.humidity}% · Wind ${data.wind_speed} m/s
    `;
  } catch (err) {
    console.error('Weather refresh error:', err);
  }
}
