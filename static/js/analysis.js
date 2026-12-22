/**
 * ==============================================================================
 * DAA ALGORITHM ANALYSIS JAVASCRIPT CONTROLLER
 * Loads theoretical analysis and controls the interactive two-pointer step simulator.
 * ==============================================================================
 */

document.addEventListener('DOMContentLoaded', () => {
  const workedMinPlatResult = document.getElementById('workedMinPlatResult');
  const workedExampleTableBody = document.getElementById('workedExampleTableBody');

  // Simulator Elements
  const simStepIndex = document.getElementById('simStepIndex');
  const simTotalSteps = document.getElementById('simTotalSteps');
  const simActionBadge = document.getElementById('simActionBadge');
  const simEventTime = document.getElementById('simEventTime');
  const simDescription = document.getElementById('simDescription');
  const simOccupancyCount = document.getElementById('simOccupancyCount');
  const simPeakCount = document.getElementById('simPeakCount');
  const btnSimPrev = document.getElementById('btnSimPrev');
  const btnSimNext = document.getElementById('btnSimNext');
  const btnSimReset = document.getElementById('btnSimReset');

  let simulatorSteps = [];
  let currentStepIdx = 0;

  async function loadAnalysisData() {
    try {
      const res = await fetch('/api/analysis');
      const data = await res.json();

      if (data.success) {
        const worked = data.worked_example;
        workedMinPlatResult.textContent = worked.minimum_platforms;

        // Render worked example table
        renderWorkedTable(worked);

        // Setup simulator
        simulatorSteps = worked.step_log;
        simTotalSteps.textContent = simulatorSteps.length;
        currentStepIdx = 0;
        updateSimulatorUI();
      }
    } catch (err) {
      console.error('Error fetching analysis data:', err);
    }
  }

  function renderWorkedTable(worked) {
    const allocationsMap = {};
    worked.allocations.forEach(a => {
      allocationsMap[a.train_name] = a.allocated_platform;
    });

    workedExampleTableBody.innerHTML = worked.trains.map(t => {
      const plat = allocationsMap[t.train_name] || 1;
      let notes = 'Allocated new platform.';
      if (t.train_name.includes('Train D')) {
        notes = '<strong style="color: var(--accent-emerald);">Reuses Platform 1:</strong> Vacated by Train A at 09:30.';
      } else if (t.train_name.includes('Train A')) {
        notes = 'First train to arrive; occupies Platform 1.';
      } else if (t.train_name.includes('Train B')) {
        notes = 'Arrives while Platform 1 is busy; commissions Platform 2.';
      } else if (t.train_name.includes('Train C')) {
        notes = 'Arrives while Platforms 1 & 2 are busy; commissions Platform 3.';
      }

      return `
        <tr>
          <td style="font-weight: 700; color: #fff;">${t.train_name}</td>
          <td><i class="fa-regular fa-clock" style="color: var(--accent-emerald);"></i> ${t.arrival_time}</td>
          <td><i class="fa-regular fa-clock" style="color: var(--accent-rose);"></i> ${t.departure_time}</td>
          <td>
            <span class="platform-pill">
              <i class="fa-solid fa-layer-group"></i> Platform ${plat}
            </span>
          </td>
          <td style="font-size: 0.82rem; color: var(--text-muted);">${notes}</td>
        </tr>
      `;
    }).join('');
  }

  function updateSimulatorUI() {
    if (!simulatorSteps || simulatorSteps.length === 0) return;

    const step = simulatorSteps[currentStepIdx];
    simStepIndex.textContent = currentStepIdx + 1;
    simEventTime.textContent = step.event_time;
    simDescription.textContent = step.description;
    simOccupancyCount.textContent = step.current_platforms;
    simPeakCount.textContent = step.max_platforms;

    if (step.action === 'ARRIVAL') {
      simActionBadge.className = 'step-badge step-arrival';
      simActionBadge.textContent = 'ARRIVAL EVENT (+1)';
    } else {
      simActionBadge.className = 'step-badge step-departure';
      simActionBadge.textContent = 'DEPARTURE EVENT (-1)';
    }

    btnSimPrev.disabled = (currentStepIdx === 0);
    btnSimNext.disabled = (currentStepIdx === simulatorSteps.length - 1);
  }

  btnSimNext.addEventListener('click', () => {
    if (currentStepIdx < simulatorSteps.length - 1) {
      currentStepIdx++;
      updateSimulatorUI();
    }
  });

  btnSimPrev.addEventListener('click', () => {
    if (currentStepIdx > 0) {
      currentStepIdx--;
      updateSimulatorUI();
    }
  });

  btnSimReset.addEventListener('click', () => {
    currentStepIdx = 0;
    updateSimulatorUI();
  });

  // Initial load
  loadAnalysisData();
});
