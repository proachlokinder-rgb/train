/**
 * ==============================================================================
 * REPORTS & ANALYTICS JAVASCRIPT CONTROLLER
 * Aggregates platform utilization statistics and handles print formatting.
 * ==============================================================================
 */

document.addEventListener('DOMContentLoaded', () => {
  const reportGenTimestamp = document.getElementById('reportGenTimestamp');
  const repTotalTrains = document.getElementById('repTotalTrains');
  const repMinPlatforms = document.getElementById('repMinPlatforms');
  const repAllocatedPlatforms = document.getElementById('repAllocatedPlatforms');
  const repConflictCount = document.getElementById('repConflictCount');
  const utilizationTableBody = document.getElementById('utilizationTableBody');
  const reportScheduleTableBody = document.getElementById('reportScheduleTableBody');
  const btnPrintReport = document.getElementById('btnPrintReport');

  async function loadReportData() {
    reportGenTimestamp.textContent = new Date().toLocaleString();

    try {
      const [allocRes, statsRes] = await Promise.all([
        fetch('/api/allocations'),
        fetch('/api/statistics')
      ]);

      const allocJson = await allocRes.json();
      const statsJson = await statsRes.json();

      if (allocJson.success && statsJson.success) {
        const allocData = allocJson.data;

        repTotalTrains.textContent = statsJson.total_trains;
        repMinPlatforms.textContent = statsJson.minimum_platforms_required;
        repAllocatedPlatforms.textContent = allocData.total_platforms_used;
        repConflictCount.textContent = allocData.conflicts_detected ? 'CONFLICT!' : '0';

        renderUtilizationTable(allocData);
        renderScheduleTable(allocData.allocations);
      }
    } catch (err) {
      console.error('Error fetching report analytics:', err);
    }
  }

  function renderUtilizationTable(allocData) {
    const totalTrains = allocData.total_trains;
    const totalPlatforms = allocData.total_platforms_used;
    const schedules = allocData.platform_schedules;

    if (totalPlatforms === 0) {
      utilizationTableBody.innerHTML = `
        <tr><td colspan="5" style="text-align: center; color: var(--text-dim); padding: 1.5rem;">No trains scheduled.</td></tr>
      `;
      return;
    }

    let rowsHtml = '';
    for (let p = 1; p <= totalPlatforms; p++) {
      const trainsOnPlat = schedules[p] || [];
      const count = trainsOnPlat.length;
      const share = totalTrains > 0 ? ((count / totalTrains) * 100).toFixed(1) : 0;

      const totalOccupiedMinutes = trainsOnPlat.reduce((sum, t) => sum + t.duration_minutes, 0);
      const hours = (totalOccupiedMinutes / 60).toFixed(1);

      let statusBadge = '<span class="status-badge status-allocated">Normal Traffic</span>';
      if (share > 35) {
        statusBadge = '<span class="status-badge status-docked">High Frequency</span>';
      } else if (share < 15) {
        statusBadge = '<span class="status-badge status-scheduled">Light Load</span>';
      }

      rowsHtml += `
        <tr>
          <td><span class="platform-pill">Platform ${p}</span></td>
          <td style="font-weight: 600; color: #fff;">${count} Trains</td>
          <td>
            <div style="display: flex; align-items: center; gap: 0.5rem;">
              <div style="flex: 1; height: 6px; background: rgba(255,255,255,0.08); border-radius: 3px; overflow: hidden; min-width: 60px;">
                <div style="width: ${share}%; height: 100%; background: var(--primary);"></div>
              </div>
              <span style="font-size: 0.78rem; font-family: 'JetBrains Mono', monospace;">${share}%</span>
            </div>
          </td>
          <td><span style="font-family: 'JetBrains Mono', monospace;">${totalOccupiedMinutes} mins (${hours} hrs)</span></td>
          <td>${statusBadge}</td>
        </tr>
      `;
    }

    utilizationTableBody.innerHTML = rowsHtml;
  }

  function renderScheduleTable(allocations) {
    if (!allocations || allocations.length === 0) {
      reportScheduleTableBody.innerHTML = `
        <tr><td colspan="7" style="text-align: center; color: var(--text-dim); padding: 1.5rem;">No train records.</td></tr>
      `;
      return;
    }

    reportScheduleTableBody.innerHTML = allocations.map(t => `
      <tr>
        <td style="font-family: 'JetBrains Mono', monospace; font-weight: 700; color: var(--primary);">
          ${t.train_number}
        </td>
        <td style="font-weight: 600;">${t.train_name}</td>
        <td><i class="fa-regular fa-clock" style="color: var(--accent-emerald);"></i> ${t.arrival_time}</td>
        <td><i class="fa-regular fa-clock" style="color: var(--accent-rose);"></i> ${t.departure_time}</td>
        <td>${t.duration_minutes} mins</td>
        <td><span class="platform-pill">Platform ${t.allocated_platform}</span></td>
        <td><span class="status-badge status-allocated"><i class="fa-solid fa-check"></i> Non-Overlapping</span></td>
      </tr>
    `).join('');
  }

  btnPrintReport.addEventListener('click', () => {
    window.print();
  });

  // Initial load
  loadReportData();
});
