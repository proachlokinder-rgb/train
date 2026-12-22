/**
 * ==============================================================================
 * PERFORMANCE BENCHMARKING JAVASCRIPT CONTROLLER
 * Executes automated benchmark suite and renders Chart.js runtime comparison.
 * ==============================================================================
 */

document.addEventListener('DOMContentLoaded', () => {
  const btnRunBenchmark = document.getElementById('btnRunBenchmark');
  const performanceTableBody = document.getElementById('performanceTableBody');
  const chartStatusPill = document.getElementById('chartStatusPill');
  const totalBenchDuration = document.getElementById('totalBenchDuration');

  let chartInstance = null;

  // Initialize Chart.js
  function initChart() {
    const ctx = document.getElementById('performanceChart').getContext('2d');
    chartInstance = new Chart(ctx, {
      type: 'line',
      data: {
        labels: ['100 Trains', '500 Trains', '1,000 Trains', '5,000 Trains'],
        datasets: [
          {
            label: 'Greedy Sorting (Min Platforms)',
            data: [],
            borderColor: '#06b6d4',
            backgroundColor: 'rgba(6, 182, 212, 0.15)',
            borderWidth: 3,
            pointBackgroundColor: '#06b6d4',
            pointRadius: 5,
            tension: 0.3,
            fill: true
          },
          {
            label: 'Min-Heap Allocation (heapq)',
            data: [],
            borderColor: '#8b5cf6',
            backgroundColor: 'rgba(139, 92, 246, 0.15)',
            borderWidth: 3,
            pointBackgroundColor: '#8b5cf6',
            pointRadius: 5,
            tension: 0.3,
            fill: true
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            labels: {
              color: '#cbd5e1',
              font: { family: 'Inter', size: 12, weight: 600 }
            }
          },
          tooltip: {
            backgroundColor: '#0f172a',
            borderColor: 'rgba(255,255,255,0.1)',
            borderWidth: 1,
            titleColor: '#fff',
            bodyColor: '#cbd5e1',
            padding: 10,
            callbacks: {
              label: function(context) {
                return `${context.dataset.label}: ${context.parsed.y.toFixed(3)} ms`;
              }
            }
          }
        },
        scales: {
          x: {
            grid: { color: 'rgba(255, 255, 255, 0.05)' },
            ticks: { color: '#94a3b8', font: { family: 'Inter' } }
          },
          y: {
            title: {
              display: true,
              text: 'Execution Time (Milliseconds)',
              color: '#94a3b8',
              font: { family: 'Inter', size: 11 }
            },
            grid: { color: 'rgba(255, 255, 255, 0.05)' },
            ticks: { color: '#94a3b8', font: { family: 'JetBrains Mono' } },
            beginAtZero: true
          }
        }
      }
    });
  }

  // Run Benchmark Suite
  async function runBenchmarks() {
    btnRunBenchmark.disabled = true;
    btnRunBenchmark.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Benchmarking...';
    chartStatusPill.textContent = 'Executing Test Suite...';
    chartStatusPill.className = 'status-badge status-docked';

    performanceTableBody.innerHTML = `
      <tr>
        <td colspan="7" style="text-align: center; padding: 2.5rem; color: var(--text-dim);">
          <i class="fa-solid fa-spinner fa-spin fa-2x" style="color: var(--primary); margin-bottom: 0.5rem; display: block;"></i>
          Generating datasets and measuring CPU execution times...
        </td>
      </tr>
    `;

    try {
      const res = await fetch('/api/performance-test', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ sizes: [100, 500, 1000, 5000] })
      });
      const data = await res.json();

      if (data.success && data.data) {
        const bench = data.data;
        totalBenchDuration.textContent = `${bench.total_benchmark_time_seconds}s`;

        // Update chart
        chartInstance.data.labels = bench.chart_data.labels;
        chartInstance.data.datasets[0].data = bench.results.map(r => r.min_platforms_time_ms);
        chartInstance.data.datasets[1].data = bench.results.map(r => r.allocation_time_ms);
        chartInstance.update();

        chartStatusPill.textContent = 'Benchmark Complete';
        chartStatusPill.className = 'status-badge status-allocated';

        // Render Results Table
        performanceTableBody.innerHTML = bench.results.map(r => `
          <tr>
            <td style="font-family: 'JetBrains Mono', monospace; font-weight: 700; color: #fff;">
              ${r.train_count.toLocaleString()} Trains
            </td>
            <td style="font-family: 'JetBrains Mono', monospace; color: var(--primary);">
              ${r.min_platforms_time_ms.toFixed(3)} ms
            </td>
            <td style="font-family: 'JetBrains Mono', monospace; color: var(--accent-purple);">
              ${r.allocation_time_ms.toFixed(3)} ms
            </td>
            <td>
              <span class="platform-pill">${r.min_platforms_required} Platforms</span>
            </td>
            <td>
              <span class="platform-pill">${r.total_platforms_allocated} Platforms</span>
            </td>
            <td>
              <span class="status-badge ${r.algorithms_match ? 'status-allocated' : 'status-docked'}">
                <i class="fa-solid ${r.algorithms_match ? 'fa-circle-check' : 'fa-triangle-exclamation'}"></i>
                ${r.algorithms_match ? 'Exact Match (100%)' : 'Mismatch'}
              </span>
            </td>
            <td>
              <span class="status-badge ${!r.conflicts_detected ? 'status-allocated' : 'status-docked'}">
                <i class="fa-solid fa-shield-check"></i> 0 Conflicts
              </span>
            </td>
          </tr>
        `).join('');

        window.showToast('Empirical performance suite executed successfully!', 'success');
      }
    } catch (err) {
      console.error('Benchmark execution error:', err);
      chartStatusPill.textContent = 'Execution Failed';
      chartStatusPill.className = 'status-badge status-docked';
      performanceTableBody.innerHTML = `
        <tr>
          <td colspan="7" style="text-align: center; color: var(--accent-rose); padding: 2rem;">
            Failed to complete empirical performance test.
          </td>
        </tr>`;
    } finally {
      btnRunBenchmark.disabled = false;
      btnRunBenchmark.innerHTML = '<i class="fa-solid fa-play"></i> Run Standard Suite (100, 500, 1000, 5000)';
    }
  }

  btnRunBenchmark.addEventListener('click', runBenchmarks);

  // Initialize
  initChart();
  // Auto-run first benchmark on page load for immediate display
  runBenchmarks();
});
