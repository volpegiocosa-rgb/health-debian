const HISTORY_LEN = 60;
const POLL_MS = 1000;

function makeChart(canvasId, color, max) {
  const ctx = document.getElementById(canvasId).getContext("2d");
  return new Chart(ctx, {
    type: "line",
    data: {
      labels: Array(HISTORY_LEN).fill(""),
      datasets: [{
        data: Array(HISTORY_LEN).fill(0),
        borderColor: color,
        backgroundColor: color + "33",
        fill: true,
        tension: 0.3,
        pointRadius: 0,
        borderWidth: 2,
      }],
    },
    options: {
      animation: false,
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        x: { display: false },
        y: {
          min: 0,
          max: max,
          ticks: { color: "#8b92a3" },
          grid: { color: "#2c303a" },
        },
      },
      plugins: { legend: { display: false } },
    },
  });
}

function pushValue(chart, value, dynamicMax) {
  const data = chart.data.datasets[0].data;
  data.shift();
  data.push(value);
  if (dynamicMax) {
    chart.options.scales.y.max = Math.max(dynamicMax(data), 1);
  }
  chart.update("none");
}

function formatBytesPerSec(bytesPerSec) {
  if (bytesPerSec >= 1024 * 1024) {
    return (bytesPerSec / (1024 * 1024)).toFixed(2) + " MB/s";
  }
  if (bytesPerSec >= 1024) {
    return (bytesPerSec / 1024).toFixed(1) + " KB/s";
  }
  return bytesPerSec.toFixed(0) + " B/s";
}

const charts = {
  ram: makeChart("ram-chart", "#4fd1c5", 100),
  cpu: makeChart("cpu-chart", "#f6ad55", 100),
  temp: makeChart("temp-chart", "#fc8181", 100),
  lan: makeChart("lan-chart", "#63b3ed", 1),
  wifi: makeChart("wifi-chart", "#b794f4", 1),
  disk: makeChart("disk-chart", "#48bb78", 100),
};

const maxOfArray = (arr) => Math.max(...arr) * 1.2;

async function poll() {
  let stats;
  try {
    const res = await fetch("/api/stats");
    stats = await res.json();
  } catch (err) {
    return;
  }

  document.getElementById("ram-value").textContent =
    `${stats.ram.used_gb} / ${stats.ram.total_gb} GB (${stats.ram.percent}%)`;
  pushValue(charts.ram, stats.ram.percent);

  document.getElementById("cpu-value").textContent = `${stats.cpu_percent}%`;
  pushValue(charts.cpu, stats.cpu_percent);

  const temp = stats.cpu_temp;
  document.getElementById("temp-value").textContent =
    temp !== null && temp !== undefined ? `${temp.toFixed(1)}°C` : "n/d";
  pushValue(charts.temp, temp ?? 0);

  document.getElementById("lan-value").textContent =
    formatBytesPerSec(stats.net.lan_bytes_per_s);
  pushValue(charts.lan, stats.net.lan_bytes_per_s, maxOfArray);

  document.getElementById("wifi-value").textContent =
    formatBytesPerSec(stats.net.wifi_bytes_per_s);
  pushValue(charts.wifi, stats.net.wifi_bytes_per_s, maxOfArray);

  document.getElementById("disk-value").textContent =
    `${stats.disk.used_gb} / ${stats.disk.total_gb} GB (${stats.disk.percent}%)`;
  pushValue(charts.disk, stats.disk.percent);
}

function tickClock() {
  document.getElementById("clock").textContent = new Date().toLocaleTimeString();
}

setInterval(poll, POLL_MS);
setInterval(tickClock, 1000);
poll();
tickClock();
