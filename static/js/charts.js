const canvas = document.getElementById("chart");
const picker = document.getElementById("test");
let readings = [];
let chart;

const label = (r) => r.unit ? `${r.test} (${r.unit})` : r.test;

function draw() {
  const points = readings.filter((r) => label(r) === picker.value);
  if (!points.length) return;
  if (chart) chart.destroy();
  chart = new Chart(canvas, {
    type: "line",
    data: {
      labels: points.map((r) => r.date),
      datasets: [{ label: picker.value, data: points.map((r) => r.value), borderColor: "#5b3df5", tension: 0.2 }]
    }
  });
  const last = points[points.length - 1];
  const before = points[points.length - 2];
  document.getElementById("compare").textContent = before
    ? `Latest: ${last.value}. Previous: ${before.value}. Change: ${(last.value - before.value).toFixed(2)}.`
    : `Latest: ${last.value}. Add one more to compare.`;
}

fetch(canvas.dataset.url)
  .then((response) => response.json())
  .then((data) => {
    readings = data;
    new Set(data.map(label)).forEach((name) => picker.add(new Option(name)));
    draw();
  });

picker.addEventListener("change", draw);
