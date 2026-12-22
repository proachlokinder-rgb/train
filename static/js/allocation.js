/**
 * ==============================================================================
 * PLATFORM ALLOCATION & TIMETABLE VISUALIZATION CONTROLLER
 * Renders conflict-free platform lanes, interactive blocks, and inspection modal.
 * ==============================================================================
 */

document.addEventListener('DOMContentLoaded', () => {
  const visualTimetable = document.getElementById('visualTimetable');
  const allocationTableBody = document.getElementById('allocationTableBody');
  const allocTotalPlatformsLabel = document.getElementById('allocTotalPlatformsLabel');
  const allocLatencyLabel = document.getElementById('allocLatencyLabel');
  const allocationConflictBadge = document.getElementById('allocationConflictBadge');
  const timelineWindowSelect = document.getElementById('timelineWindowSelect');
  const btnRefreshAllocation = document.getElementById('btnRefreshAllocation');

  // Inspection modal
  const trainInspectModal = document.getElementById('trainInspectModal');
  const inspectModalBody = document.getElementById('inspectModalBody');
  const btnCloseInspectModal = document.getElementById('btnCloseInspectModal');
  const btnDismissInspect = document.getElementById('btnDismissInspect');

  let cachedAllocData = null;

  async function loadAllocationData() {
    try {
      const res = await fetch('/api/allocations');
      const json = await res.json();

      if (json.success && json.data) {
        cachedAllocData = json.data;

        allocTotalPlatformsLabel.textContent = json.data.total_platforms_used;
        allocLatencyLabel.textContent = `${json.data.execution_time_ms.toFixed(2)} ms`;

        // Conflict status badge
        if (json.data.conflicts_detected) {
          allocationConflictBadge.className = 'status-badge status-docked';
          allocationConflictBadge.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i> Conflict Detected!';
        } else {
          allocationConflictBadge.className = 'status-badge status-allocated';
          allocationConflictBadge.innerHTML = '<i class="fa-solid fa-circle-check"></i> 0 Platform Conflicts (Verified Safe)';
        }

        renderGanttChart();
        renderAllocTable();
      }
    } catch (err) {
      console.error('Error fetching platform allocation:', err);
      visualTimetable.innerHTML = `
        <div style="text-align: center; color: var(--accent-rose); padding: 2rem;">
          Failed to load platform allocations from server.
        </div>`;
    }
  }

  // Determine active timeline window
  function getTimelineWindow() {
    const mode = timelineWindowSelect.value;
    if (mode === 'full') return { startHour: 0, endHour: 24, step: 2 };
    if (mode === 'morning') return { startHour: 6, endHour: 13, step: 1 };
    if (mode === 'evening') return { startHour: 12, endHour: 21, step: 1 };
    // default daytime
    return { startHour: 6, endHour: 22, step: 2 };
  }

  // Render Visual Gantt Timetable
  function renderGanttChart() {
    if (!cachedAllocData) return;

    const totalPlatforms = cachedAllocData.total_platforms_used;
    const platformSchedules = cachedAllocData.platform_schedules;

    if (totalPlatforms === 0) {
      visualTimetable.innerHTML = `
        <div style="text-align: center; padding: 3rem; color: var(--text-dim);">
          <i class="fa-solid fa-train" style="font-size: 2rem; margin-bottom: 0.5rem; display: block;"></i>
          No trains scheduled yet. Add trains in the Schedule module.
        </div>`;
      return;
    }

    const { startHour, endHour, step } = getTimelineWindow();
    const startMin = startHour * 60;
    const endMin = endHour * 60;
    const windowMin = endMin - startMin;

    // Build timeline hour header
    let headerHtml = '<div class="timeline-header-hours">';
    for (let h = startHour; h < endHour; h += step) {
      headerHtml += `<div class="timeline-hour">${String(h).padStart(2, '0')}:00</div>`;
    }
    headerHtml += '</div>';

    // Build platform lanes
    let lanesHtml = '';
    for (let p = 1; p <= totalPlatforms; p++) {
      const trains = platformSchedules[p] || [];

      let blocksHtml = '';
      trains.forEach((t, idx) => {
        const arr = t.arrival_minutes;
        const dep = t.departure_minutes;

        // Skip if outside active viewing window
        if (dep <= startMin || arr >= endMin) return;

        const clampedArr = Math.max(arr, startMin);
        const clampedDep = Math.min(dep, endMin);

        const leftPct = ((clampedArr - startMin) / windowMin) * 100;
        const widthPct = Math.max(((clampedDep - clampedArr) / windowMin) * 100, 2.5);
        const colorClass = `color-${idx % 6}`;

        blocksHtml += `
          <div class="train-block ${colorClass}" 
               style="left: ${leftPct.toFixed(2)}%; width: ${widthPct.toFixed(2)}%;"
               data-train-number="${t.train_number}"
               title="Click to view details: ${t.train_name} (${t.arrival_time} - ${t.departure_time})">
            <div class="tb-title">${t.train_name}</div>
            <div class="tb-time">${t.arrival_time} - ${t.departure_time}</div>
          </div>
        `;
      });

      lanesHtml += `
        <div class="timeline-lane">
          <div class="lane-label">
            <span class="platform-pill" style="font-size: 0.8rem; padding: 0.3rem 0.75rem;">
              <i class="fa-solid fa-layer-group"></i> Plat ${p}
            </span>
          </div>
          <div class="lane-track">
            ${blocksHtml}
          </div>
        </div>
      `;
    }

    visualTimetable.innerHTML = headerHtml + lanesHtml;

    // Attach click events on train blocks for detail modal
    visualTimetable.querySelectorAll('.train-block').forEach(block => {
      block.addEventListener('click', () => {
        const tNum = block.dataset.trainNumber;
        inspectTrain(tNum);
      });
    });
  }

  // Open Train Detail Inspector Modal
  function inspectTrain(trainNum) {
    if (!cachedAllocData) return;
    const train = cachedAllocData.allocations.find(t => String(t.train_number) === String(trainNum));
    if (!train) return;

    inspectModalBody.innerHTML = `
      <div style="background: rgba(15, 23, 42, 0.6); border: 1px solid var(--border-color); border-radius: var(--radius-sm); padding: 1.25rem; margin-bottom: 1rem;">
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.75rem;">
          <h4 style="color: #fff; font-size: 1.15rem; font-family: var(--font-heading);">${train.train_name}</h4>
          <span style="font-family: 'JetBrains Mono', monospace; font-size: 0.9rem; color: var(--primary); font-weight: 700;">
            #${train.train_number}
          </span>
        </div>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem; font-size: 0.85rem;">
          <div>
            <span style="color: var(--text-dim); display: block; font-size: 0.75rem;">Arrival</span>
            <strong style="color: var(--accent-emerald);"><i class="fa-regular fa-clock"></i> ${train.arrival_time} (${train.arrival_day})</strong>
          </div>
          <div>
            <span style="color: var(--text-dim); display: block; font-size: 0.75rem;">Departure</span>
            <strong style="color: var(--accent-rose);"><i class="fa-regular fa-clock"></i> ${train.departure_time} (${train.departure_day})</strong>
          </div>
          <div>
            <span style="color: var(--text-dim); display: block; font-size: 0.75rem;">Assigned Platform</span>
            <span class="platform-pill"><i class="fa-solid fa-layer-group"></i> Platform ${train.allocated_platform}</span>
          </div>
          <div>
            <span style="color: var(--text-dim); display: block; font-size: 0.75rem;">Station Dwell Time</span>
            <strong style="color: #fff;">${train.duration_minutes} minutes</strong>
          </div>
        </div>
      </div>
      <div style="font-size: 0.8rem; color: var(--text-muted); line-height: 1.5;">
        <i class="fa-solid fa-shield-check" style="color: var(--accent-emerald);"></i> 
        Allocated deterministically via Min-Heap. Platform ${train.allocated_platform} is guaranteed free of conflicting overlapping trains during this window.
      </div>
    `;

    trainInspectModal.classList.add('open');
  }

  function closeInspectModal() {
    trainInspectModal.classList.remove('open');
  }

  // Render Table of Allocations
  function renderAllocTable() {
    if (!cachedAllocData) return;
    const allocations = cachedAllocData.allocations;

    if (!allocations || allocations.length === 0) {
      allocationTableBody.innerHTML = `
        <tr>
          <td colspan="9" style="text-align: center; padding: 2rem; color: var(--text-dim);">
            No platform allocations recorded.
          </td>
        </tr>`;
      return;
    }

    allocationTableBody.innerHTML = allocations.map((t, idx) => `
      <tr>
        <td style="color: var(--text-dim); font-size: 0.8rem;">${idx + 1}</td>
        <td style="font-family: 'JetBrains Mono', monospace; font-weight: 700; color: var(--primary);">
          ${t.train_number}
        </td>
        <td style="font-weight: 600;">${t.train_name}</td>
        <td><i class="fa-regular fa-clock" style="color: var(--accent-emerald);"></i> ${t.arrival_time}</td>
        <td><i class="fa-regular fa-clock" style="color: var(--accent-rose);"></i> ${t.departure_time}</td>
        <td><span style="font-size: 0.8rem; color: var(--text-dim);">${t.duration_minutes} mins</span></td>
        <td>
          <span class="platform-pill">
            <i class="fa-solid fa-layer-group"></i> Platform ${t.allocated_platform}
          </span>
        </td>
        <td>
          <span style="font-size: 0.75rem; color: var(--text-muted);"><i class="fa-solid fa-code-fork"></i> Greedily Reused</span>
        </td>
        <td>
          <span class="status-badge status-allocated">
            <i class="fa-solid fa-circle-check"></i> ${t.allocation_status}
          </span>
        </td>
      </tr>
    `).join('');
  }

  // Event Listeners
  timelineWindowSelect.addEventListener('change', renderGanttChart);
  btnRefreshAllocation.addEventListener('click', loadAllocationData);
  btnCloseInspectModal.addEventListener('click', closeInspectModal);
  btnDismissInspect.addEventListener('click', closeInspectModal);

  // Initial Boot
  loadAllocationData();
});
