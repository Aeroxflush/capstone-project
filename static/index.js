document.addEventListener("DOMContentLoaded", function () {
  const canvas = document.getElementById("causeChart");
  if (!canvas) return;

  const raw = document.getElementById("cause-data");
  if (!raw) return;

  const causes = JSON.parse(raw.textContent);

  const ctx = canvas.getContext("2d");

  const causeData = {
    labels: causes.map(c => c.name),
    datasets: [{
      data: causes.map(c => c.count),
      backgroundColor: causes.map(c => c.color_code),
      borderWidth: 1
    }]
  };

  new Chart(ctx, {
    type: "pie",
    data: causeData,
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false }
      }
    }
  });
});