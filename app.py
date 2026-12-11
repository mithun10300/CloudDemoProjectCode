from flask import Flask, jsonify
import psutil

app = Flask(__name__)
psutil.cpu_percent(interval=None)  # first call primes the counter

@app.route("/stats")
def stats():
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    return jsonify(
        cpu=psutil.cpu_percent(interval=None),
        ram_percent=ram.percent,
        ram_used=round(ram.used / 1024**3, 2),
        ram_total=round(ram.total / 1024**3, 2),
        disk_percent=disk.percent,
        disk_used=round(disk.used / 1024**3, 2),
        disk_total=round(disk.total / 1024**3, 2),
        processes=len(psutil.pids()),
    )

@app.route("/")
def home():
    return """
<!DOCTYPE html>
<html>
<head>
  <title>Server Monitor</title>
  <script src="/static/chart.umd.min.js"></script>
  <style>
    body { font-family: Arial, sans-serif; background: #f4f6f9;
           margin: 0; padding: 30px; }
    h1 { color: #1F3A5F; }
    .row { display: flex; flex-wrap: wrap; gap: 14px; }
    .card { background: white; border-radius: 8px; padding: 16px 20px;
            box-shadow: 0 1px 4px rgba(0,0,0,0.1); flex: 1; min-width: 200px; }
    .chart { background: white; border-radius: 8px; padding: 16px 20px;
             margin-top: 14px; box-shadow: 0 1px 4px rgba(0,0,0,0.1); }
    .label { color: #666; font-size: 14px; }
    .value { font-size: 26px; font-weight: bold; color: #1F3A5F; }
    #alert { display: none; background: #c0392b; color: white;
             padding: 10px 16px; border-radius: 8px; margin-bottom: 14px; }
  </style>
</head>
<body>
  <h1>Server Monitor</h1>
  <div id="alert">Warning: CPU usage is above 80%</div>
  <div class="row">
    <div class="card"><div class="label">CPU usage</div>
      <div class="value" id="cpu">-</div></div>
    <div class="card"><div class="label">RAM</div>
      <div class="value" id="ram">-</div></div>
    <div class="card"><div class="label">Disk</div>
      <div class="value" id="disk">-</div></div>
    <div class="card"><div class="label">Running processes</div>
      <div class="value" id="proc">-</div></div>
  </div>
  <div class="chart"><canvas id="cpuChart" height="90"></canvas></div>
  <div class="chart"><canvas id="ramChart" height="90"></canvas></div>
  <script>
    const MAX_POINTS = 30;

    function makeChart(id, label, color) {
      return new Chart(document.getElementById(id), {
        type: "line",
        data: { labels: [], datasets: [{ label: label, data: [],
                borderColor: color, backgroundColor: color + "22",
                fill: true, tension: 0.3, pointRadius: 0 }] },
        options: { animation: false,
                   scales: { y: { min: 0, max: 100 } } }
      });
    }

    const cpuChart = makeChart("cpuChart", "CPU usage (%)", "#2E5C8A");
    const ramChart = makeChart("ramChart", "RAM usage (%)", "#27AE60");

    function addPoint(chart, value) {
      const now = new Date().toLocaleTimeString();
      chart.data.labels.push(now);
      chart.data.datasets[0].data.push(value);
      if (chart.data.labels.length > MAX_POINTS) {
        chart.data.labels.shift();
        chart.data.datasets[0].data.shift();
      }
      chart.update();
    }

    function show(id, text) {
      document.getElementById(id).textContent = text;
    }

    async function update() {
      const r = await fetch("/stats");
      const d = await r.json();
      show("cpu", d.cpu + " %");
      show("ram", d.ram_used + " / " + d.ram_total + " GB ("
                  + d.ram_percent + " %)");
      show("disk", d.disk_used + " / " + d.disk_total + " GB ("
                   + d.disk_percent + " %)");
      show("proc", d.processes);
      addPoint(cpuChart, d.cpu);
      addPoint(ramChart, d.ram_percent);
      document.getElementById("alert").style.display =
        d.cpu > 80 ? "block" : "none";
    }
    update();
    setInterval(update, 2000);
  </script>
</body>
</html>
"""

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
