/**
 * ==============================================================================
 * DASHBOARD JAVASCRIPT CONTROLLER
 * Handles summary metrics, Gantt timeline rendering, and real-time station simulation.
 * ==============================================================================
 */

document.addEventListener('DOMContentLoaded', () => {
  const timeSlider = document.getElementById('timeSlider');
  const sliderTimeDisplay = document.getElementById('sliderTimeDisplay');
  const btnCurrentTime = document.getElementById('btnCurrentTime');

  let currentAllocationData = null;

  // Initialize slider with current time
  function setSliderToCurrentTime() {
    const now = new Date();
    const minutes = now.getHours() * 60 + now.getMinutes();
    timeSlider.value = minutes;
    updateSliderLabel(minutes);
    loadDashboardStats(formatMinutes(minutes));
  }

  function formatMinutes(minutes) {
    const h = Math.floor(minutes / 60);
    const m = minutes % 60;
    return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}`;
  }

  function updateSliderLabel(minutes) {
    sliderTimeDisplay.textContent = formatMinutes(minutes);
  }

  // Load summary statistics for a given reference time
  async function loadDashboardStats(refTimeStr) {
    try {
      const url = refTimeStr ? `/api/statistics?time=${encodeURIComponent(refTimeStr)}` : '/api/statistics';
      const res = await fetch(url);
      const data = await res.json();

      if (data.success) {
        document.getElementById('cardTotalTrains').textContent = data.total_trains;
        document.getElementById('cardTotalPlatforms').textContent = data.total_platforms;
        document.getElementById('cardOccupiedPlatforms').textContent = data.platforms_currently_occupied;
        document.getElementById('cardAvailablePlatforms').textContent = data.available_platforms;
        document.getElementById('cardMinPlatforms').textContent = data.minimum_platforms_required;

        const rateBadge = document.getElementById('cardOccupancyRate');
        if (rateBadge) {
          rateBadge.innerHTML = `<i class="fa-solid fa-gauge"></i> ${data.utilization_percentage}% Station Load`;
        }

        renderDockedTrains(data.currently_docked_trains);
      }
    } catch (err) {
      console.error('Failed to load dashboard statistics:', err);
    }
  }

  // Render docked trains in the right panel
  function renderDockedTrains(dockedList) {
    const container = document.getElementById('dockedTrainsList');
    const badge = document.getElementById('dockedCountBadge');
    if (!container) return;

    if (badge) badge.textContent = `${dockedList.length} Trains`;

    if (!dockedList || dockedList.length === 0) {
      container.innerHTML = `
        <div style="text-align: center; padding: 1.5rem; color: var(--text-dim); font-size: 0.85rem;">
          <i class="fa-solid fa-bed" style="margin-bottom: 0.5rem; display: block; font-size: 1.25rem;"></i>
          No trains docked at this timestamp.
        </div>`;
      return;
    }

    container.innerHTML = dockedList.map(train => `
      <div style="display: flex; align-items: center; justify-content: space-between; padding: 0.65rem 0.85rem; background: rgba(15, 23, 42, 0.4); border: 1px solid var(--border-color); border-radius: var(--radius-sm); margin-bottom: 0.5rem;">
        <div>
          <div style="font-weight: 700; font-size: 0.85rem; color: #fff;">${train.train_name}</div>
          <div style="font-size: 0.72rem; color: var(--text-dim);">#${train.train_number} • Dept: ${train.departure_time}</div>
        </div>
        <span class="platform-pill" style="font-size: 0.75rem;">
          <i class="fa-solid fa-layer-group"></i> Plat ${train.allocated_platform}
        </span>
      </div>
    `).join('');
  }

  // Fetch allocation data and render timeline
  async function loadAllocationData() {
    try {
      const res = await fetch('/api/allocations');
      const json = await res.json();

      if (json.success) {
        currentAllocationData = json.data;
        renderTimeline(json.data);
        renderScheduleTable(json.data.allocations);

        const conflictBadge = document.getElementById('conflictStatusBadge');
        if (conflictBadge) {
          if (json.data.conflicts_detected) {
            conflictBadge.className = 'status-badge status-docked';
            conflictBadge.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i> Platform Conflict Detected!';
          } else {
            conflictBadge.className = 'status-badge status-allocated';
            conflictBadge.innerHTML = '<i class="fa-solid fa-shield-check"></i> 0 Platform Conflicts Verified';
          }
        }
      }
    } catch (err) {
      console.error('Failed to load allocation data:', err);
    }
  }

  // Render Visual Timeline / Gantt Chart
  function renderTimeline(data) {
    const container = document.getElementById('dashboardTimeline');
    if (!container) return;

    const totalPlatforms = data.total_platforms_used;
    const platformSchedules = data.platform_schedules;

    if (totalPlatforms === 0) {
      container.innerHTML = `
        <div style="text-align: center; padding: 2rem; color: var(--text-dim);">
          No train schedule available. Add trains to view platform allocation.
        </div>`;
      return;
    }

    // Timeline spans full day or from 06:00 to 22:00
    // Standard 24 hours: 1440 minutes
    const startHour = 6;
    const endHour = 22;
    const startMin = startHour * 60; // 360
    const endMin = endHour * 60;     // 1320
    const totalVisibleMin = endMin - startMin;

    // Build hour headers
    let hourHeaders = '<div class="timeline-header-hours">';
    for (let h = startHour; h < endHour; h += 2) {
      hourHeaders += `<div class="timeline-hour">${String(h).padStart(2, '0')}:00</div>`;
    }
    hourHeaders += '</div>';

    // Build platform lanes
    let lanesHtml = '';
    for (let p = 1; p <= totalPlatforms; p++) {
      const trainsOnPlat = platformSchedules[p] || [];

      let blocksHtml = '';
      trainsOnPlat.forEach((t, idx) => {
        const arr = t.arrival_minutes;
        const dep = t.departure_minutes;

        // Skip if completely outside visible window
        if (dep <= startMin || arr >= endMin) return;

        const clampedArr = Math.max(arr, startMin);
        const clampedDep = Math.min(dep, endMin);

        const leftPercent = ((clampedArr - startMin) / totalVisibleMin) * 100;
        const widthPercent = Math.max(((clampedDep - clampedArr) / totalVisibleMin) * 100, 1.8);
        const colorClass = `color-${idx % 6}`;

        blocksHtml += `
          <div class="train-block ${colorClass}" 
               style="left: ${leftPercent.toFixed(2)}%; width: ${widthPercent.toFixed(2)}%;"
               title="Train ${t.train_number}: ${t.train_name}\nArrival: ${t.arrival_time}\nDeparture: ${t.departure_time}\nPlatform: ${t.allocated_platform}">
            <div class="tb-title">${t.train_name}</div>
            <div class="tb-time">${t.arrival_time} - ${t.departure_time}</div>
          </div>
        `;
      });

      lanesHtml += `
        <div class="timeline-lane">
          <div class="lane-label">
            <span class="platform-pill">Plat ${p}</span>
          </div>
          <div class="lane-track">
            ${blocksHtml}
          </div>
        </div>
      `;
    }

    container.innerHTML = hourHeaders + lanesHtml;
  }

  // Render Table of Allocations
  function renderScheduleTable(allocations) {
    const tbody = document.getElementById('dashboardTableBody');
    if (!tbody) return;

    if (!allocations || allocations.length === 0) {
      tbody.innerHTML = `
        <tr>
          <td colspan="7" style="text-align: center; padding: 2rem; color: var(--text-dim);">
            No train schedules found.
          </td>
        </tr>`;
      return;
    }

    tbody.innerHTML = allocations.map(t => `
      <tr>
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
          <span class="status-badge status-allocated">
            <i class="fa-solid fa-circle-check"></i> ${t.allocation_status}
          </span>
        </td>
      </tr>
    `).join('');
  }

  // Event Listeners for Slider
  timeSlider.addEventListener('input', (e) => {
    const val = parseInt(e.target.value, 10);
    updateSliderLabel(val);
    loadDashboardStats(formatMinutes(val));
  });

  btnCurrentTime.addEventListener('click', () => {
    setSliderToCurrentTime();
  });

  // Initial Boot
  setSliderToCurrentTime();
  loadAllocationData();
});
