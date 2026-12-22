/**
 * ==============================================================================
 * TRAIN MANAGEMENT JAVASCRIPT CONTROLLER
 * Full CRUD operations, search, filters, validation, and platform cross-reference.
 * ==============================================================================
 */

document.addEventListener('DOMContentLoaded', () => {
  // DOM Elements
  const searchInput = document.getElementById('trainSearchInput');
  const sortSelect = document.getElementById('trainSortSelect');
  const platformFilter = document.getElementById('trainPlatformFilter');
  const btnRefreshSchedule = document.getElementById('btnRefreshSchedule');
  const trainsTableBody = document.getElementById('trainsTableBody');
  const trainsCountLabel = document.getElementById('trainsCountLabel');

  // Modal Elements
  const trainModalBackdrop = document.getElementById('trainModalBackdrop');
  const btnOpenAddModal = document.getElementById('btnOpenAddModal');
  const btnCloseModal = document.getElementById('btnCloseModal');
  const btnCancelModal = document.getElementById('btnCancelModal');
  const trainForm = document.getElementById('trainForm');
  const modalTitle = document.getElementById('modalTitle');
  const modalErrorAlert = document.getElementById('modalErrorAlert');
  const modalErrorMessage = document.getElementById('modalErrorMessage');

  // Form Fields
  const formMode = document.getElementById('formMode');
  const originalTrainNumber = document.getElementById('originalTrainNumber');
  const formTrainNumber = document.getElementById('formTrainNumber');
  const formTrainName = document.getElementById('formTrainName');
  const formArrivalTime = document.getElementById('formArrivalTime');
  const formDepartureTime = document.getElementById('formDepartureTime');
  const formArrivalDay = document.getElementById('formArrivalDay');
  const formDepartureDay = document.getElementById('formDepartureDay');

  // Delete Modal Elements
  const deleteModalBackdrop = document.getElementById('deleteModalBackdrop');
  const btnCloseDeleteModal = document.getElementById('btnCloseDeleteModal');
  const btnCancelDelete = document.getElementById('btnCancelDelete');
  const btnConfirmDelete = document.getElementById('btnConfirmDelete');
  const deleteTrainLabel = document.getElementById('deleteTrainLabel');
  let trainToDelete = null;

  // Global local state
  let cachedTrains = [];
  let cachedPlatformAllocations = {};

  // Fetch trains and allocation metadata
  async function fetchTrains() {
    try {
      const [trainsRes, allocRes] = await Promise.all([
        fetch('/api/trains'),
        fetch('/api/allocations')
      ]);

      const trainsData = await trainsRes.json();
      const allocData = await allocRes.json();

      if (trainsData.success) {
        cachedTrains = trainsData.trains;
      }

      if (allocData.success && allocData.data) {
        cachedPlatformAllocations = {};
        allocData.data.allocations.forEach(a => {
          cachedPlatformAllocations[String(a.train_number)] = a.allocated_platform;
        });

        populatePlatformFilter(allocData.data.total_platforms_used);
      }

      applyFiltersAndRender();
    } catch (err) {
      console.error('Error fetching trains:', err);
      trainsTableBody.innerHTML = `
        <tr>
          <td colspan="10" style="text-align: center; color: var(--accent-rose); padding: 2rem;">
            Failed to connect to backend server.
          </td>
        </tr>`;
    }
  }

  // Populate platform dropdown
  function populatePlatformFilter(totalPlatforms) {
    const currentVal = platformFilter.value;
    platformFilter.innerHTML = '<option value="">All Platforms</option>';
    for (let p = 1; p <= totalPlatforms; p++) {
      const opt = document.createElement('option');
      opt.value = p;
      opt.textContent = `Platform ${p}`;
      if (String(p) === currentVal) opt.selected = true;
      platformFilter.appendChild(opt);
    }
  }

  // Filter and sort cached trains
  function applyFiltersAndRender() {
    let result = [...cachedTrains];

    // Search query
    const query = searchInput.value.trim().toLowerCase();
    if (query) {
      result = result.filter(t => 
        String(t.train_number).toLowerCase().includes(query) ||
        String(t.train_name).toLowerCase().includes(query)
      );
    }

    // Platform filter
    const platVal = platformFilter.value;
    if (platVal) {
      result = result.filter(t => 
        String(cachedPlatformAllocations[String(t.train_number)]) === platVal
      );
    }

    // Sort
    const sortVal = sortSelect.value;
    result.sort((a, b) => {
      if (sortVal === 'arrival_asc') return a.arrival_time.localeCompare(b.arrival_time);
      if (sortVal === 'arrival_desc') return b.arrival_time.localeCompare(a.arrival_time);
      if (sortVal === 'departure_asc') return a.departure_time.localeCompare(b.departure_time);
      if (sortVal === 'number_asc') {
        const numA = parseInt(a.train_number, 10) || 0;
        const numB = parseInt(b.train_number, 10) || 0;
        return numA - numB;
      }
      if (sortVal === 'name_asc') return a.train_name.localeCompare(b.train_name);
      return 0;
    });

    renderTable(result);
  }

  function calculateDwellMinutes(arr, dep) {
    const [ah, am] = arr.split(':').map(Number);
    const [dh, dm] = dep.split(':').map(Number);
    const arrMin = ah * 60 + am;
    const depMin = dh * 60 + dm;
    return depMin - arrMin;
  }

  // Render Table Rows
  function renderTable(trains) {
    trainsCountLabel.textContent = trains.length;

    if (trains.length === 0) {
      trainsTableBody.innerHTML = `
        <tr>
          <td colspan="10" style="text-align: center; padding: 2.5rem; color: var(--text-dim);">
            <i class="fa-solid fa-magnifying-glass fa-2x" style="margin-bottom: 0.5rem; display: block;"></i>
            No train schedules found matching your criteria.
          </td>
        </tr>`;
      return;
    }

    trainsTableBody.innerHTML = trains.map((t, idx) => {
      const platformNum = cachedPlatformAllocations[String(t.train_number)] || '-';
      const dwell = calculateDwellMinutes(t.arrival_time, t.departure_time);

      return `
        <tr>
          <td style="color: var(--text-dim); font-size: 0.8rem;">${idx + 1}</td>
          <td style="font-family: 'JetBrains Mono', monospace; font-weight: 700; color: var(--primary);">
            ${t.train_number}
          </td>
          <td style="font-weight: 600;">${t.train_name}</td>
          <td><i class="fa-regular fa-clock" style="color: var(--accent-emerald);"></i> ${t.arrival_time}</td>
          <td><i class="fa-regular fa-clock" style="color: var(--accent-rose);"></i> ${t.departure_time}</td>
          <td><span style="font-size: 0.8rem; color: var(--text-dim);">${dwell} mins</span></td>
          <td><span style="font-size: 0.8rem; color: var(--text-dim);">${t.arrival_day || 'Day 1'}</span></td>
          <td><span style="font-size: 0.8rem; color: var(--text-dim);">${t.departure_day || 'Day 1'}</span></td>
          <td>
            <span class="platform-pill">
              <i class="fa-solid fa-layer-group"></i> Platform ${platformNum}
            </span>
          </td>
          <td style="text-align: right; white-space: nowrap;">
            <button class="btn btn-secondary btn-icon-only btn-edit" data-id="${t.train_number}" title="Edit Train Details">
              <i class="fa-solid fa-pen-to-square"></i>
            </button>
            <button class="btn btn-danger btn-icon-only btn-delete" data-id="${t.train_number}" data-name="${t.train_name}" title="Delete Train">
              <i class="fa-solid fa-trash-can"></i>
            </button>
          </td>
        </tr>
      `;
    }).join('');

    // Attach row button events
    document.querySelectorAll('.btn-edit').forEach(btn => {
      btn.addEventListener('click', () => openEditModal(btn.dataset.id));
    });

    document.querySelectorAll('.btn-delete').forEach(btn => {
      btn.addEventListener('click', () => openDeleteModal(btn.dataset.id, btn.dataset.name));
    });
  }

  // Open Modal in Add Mode
  function openAddModal() {
    formMode.value = 'add';
    originalTrainNumber.value = '';
    modalTitle.innerHTML = '<i class="fa-solid fa-plus-circle"></i> Add New Train Schedule';
    modalErrorAlert.style.display = 'none';

    trainForm.reset();
    formArrivalDay.value = 'Day 1';
    formDepartureDay.value = 'Day 1';
    formTrainNumber.disabled = false;

    trainModalBackdrop.classList.add('open');
    formTrainNumber.focus();
  }

  // Open Modal in Edit Mode
  function openEditModal(trainNum) {
    const train = cachedTrains.find(t => String(t.train_number) === String(trainNum));
    if (!train) return;

    formMode.value = 'edit';
    originalTrainNumber.value = train.train_number;
    modalTitle.innerHTML = `<i class="fa-solid fa-pen-to-square"></i> Edit Train ${train.train_number}`;
    modalErrorAlert.style.display = 'none';

    formTrainNumber.value = train.train_number;
    formTrainName.value = train.train_name;
    formArrivalTime.value = train.arrival_time;
    formDepartureTime.value = train.departure_time;
    formArrivalDay.value = train.arrival_day || 'Day 1';
    formDepartureDay.value = train.departure_day || 'Day 1';

    trainModalBackdrop.classList.add('open');
  }

  function closeModal() {
    trainModalBackdrop.classList.remove('open');
  }

  // Open Delete Modal
  function openDeleteModal(num, name) {
    trainToDelete = num;
    deleteTrainLabel.textContent = `${name} (#${num})`;
    deleteModalBackdrop.classList.add('open');
  }

  function closeDeleteModal() {
    deleteModalBackdrop.classList.remove('open');
    trainToDelete = null;
  }

  // Form Submission (Add or Update)
  trainForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    modalErrorAlert.style.display = 'none';

    const num = formTrainNumber.value.trim();
    const name = formTrainName.value.trim();
    const arr = formArrivalTime.value;
    const dep = formDepartureTime.value;
    const arrDay = formArrivalDay.value;
    const depDay = formDepartureDay.value;

    // Client-side quick check
    if (arr >= dep) {
      modalErrorMessage.textContent = `Arrival time (${arr}) must be earlier than Departure time (${dep}).`;
      modalErrorAlert.style.display = 'block';
      return;
    }

    const payload = {
      train_number: num,
      train_name: name,
      arrival_time: arr,
      departure_time: dep,
      arrival_day: arrDay,
      departure_day: depDay
    };

    const isEdit = (formMode.value === 'edit');
    const url = isEdit ? `/api/trains/${encodeURIComponent(originalTrainNumber.value)}` : '/api/trains';
    const method = isEdit ? 'PUT' : 'POST';

    try {
      const res = await fetch(url, {
        method: method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const data = await res.json();

      if (data.success) {
        window.showToast(data.message, 'success');
        closeModal();
        await fetchTrains();
      } else {
        modalErrorMessage.textContent = data.error || 'Validation failed.';
        modalErrorAlert.style.display = 'block';
      }
    } catch (err) {
      modalErrorMessage.textContent = 'Network communication failure.';
      modalErrorAlert.style.display = 'block';
    }
  });

  // Confirm Delete
  btnConfirmDelete.addEventListener('click', async () => {
    if (!trainToDelete) return;
    try {
      const res = await fetch(`/api/trains/${encodeURIComponent(trainToDelete)}`, {
        method: 'DELETE'
      });
      const data = await res.json();
      if (data.success) {
        window.showToast(data.message, 'success');
        closeDeleteModal();
        await fetchTrains();
      } else {
        window.showToast(data.error || 'Failed to delete train.', 'error');
      }
    } catch (err) {
      window.showToast('Network error during deletion.', 'error');
    }
  });

  // Modal Control Handlers
  btnOpenAddModal.addEventListener('click', openAddModal);
  btnCloseModal.addEventListener('click', closeModal);
  btnCancelModal.addEventListener('click', closeModal);

  btnCloseDeleteModal.addEventListener('click', closeDeleteModal);
  btnCancelDelete.addEventListener('click', closeDeleteModal);

  // Search & Filter Listeners
  searchInput.addEventListener('input', applyFiltersAndRender);
  sortSelect.addEventListener('change', applyFiltersAndRender);
  platformFilter.addEventListener('change', applyFiltersAndRender);
  btnRefreshSchedule.addEventListener('click', fetchTrains);

  // Initial Data Fetch
  fetchTrains();
});
