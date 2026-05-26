// ─── DATA ───
let tasks = [
  {
    id: 1,
    project: 'Metro Expansion',
    task: 'Prepare GST Working',
    assigned: 'Kafeel Ahmed',
    start: '2026-05-20',
    due: '2026-05-30',
    status: 'In Progress',
    completedDate: '2026-05-28',
    followUpDate: '2026-05-27',
    remarks: 'Pending vendor confirmations'
  },
  {
    id: 2,
    project: 'SEZ Compliance',
    task: 'File LUT Application',
    assigned: 'Accounts Team',
    start: '2026-05-22',
    due: '2026-06-02',
    status: 'Pending',
    completedDate: '',
    followUpDate: '2026-05-29',
    remarks: 'Documents under review'
  }
];

let nextId = 3;

// ─── AGEING ───
function calculateAgeing(dueDate) {
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const due = new Date(dueDate);
  const diffTime = today - due;
  const diffDays = Math.floor(diffTime / (1000 * 60 * 60 * 24));

  if (diffDays < 0) return { label: `${Math.abs(diffDays)} days left`, cls: 'ageing-ok' };
  if (diffDays === 0) return { label: 'Due Today', cls: 'ageing-today' };
  return { label: `${diffDays} days delayed`, cls: 'ageing-delayed' };
}

// ─── BADGE ───
function statusBadge(status) {
  const map = {
    'In Progress': 'badge-progress',
    'Completed': 'badge-completed',
    'Pending': 'badge-pending'
  };
  const cls = map[status] || 'badge-pending';
  return `<span class="badge ${cls}">${status}</span>`;
}

// ─── FORMAT DATE ───
function fmt(dateStr) {
  if (!dateStr) return '—';
  const d = new Date(dateStr + 'T00:00:00');
  return d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
}

// ─── RENDER TABLE ───
function renderTable() {
  const tbody = document.getElementById('taskBody');

  if (tasks.length === 0) {
    tbody.innerHTML = `<tr class="empty-row"><td colspan="11">No tasks yet. Click <strong>+ Add Task</strong> to get started.</td></tr>`;
    updateStats();
    return;
  }

  tbody.innerHTML = tasks.map(item => {
    const ageing = calculateAgeing(item.due);
    return `
      <tr>
        <td class="td-project">${item.project}</td>
        <td class="td-muted">${item.task}</td>
        <td class="td-muted">${item.assigned}</td>
        <td class="td-muted">${fmt(item.start)}</td>
        <td class="td-muted">${fmt(item.due)}</td>
        <td>${statusBadge(item.status)}</td>
        <td class="td-muted">${fmt(item.completedDate)}</td>
        <td class="td-muted">${fmt(item.followUpDate)}</td>
        <td class="${ageing.cls}">${ageing.label}</td>
        <td class="td-muted">${item.remarks || '—'}</td>
        <td><button class="btn-delete" data-id="${item.id}">Delete</button></td>
      </tr>
    `;
  }).join('');

  // Delete handlers
  tbody.querySelectorAll('.btn-delete').forEach(btn => {
    btn.addEventListener('click', () => {
      const id = parseInt(btn.dataset.id);
      tasks = tasks.filter(t => t.id !== id);
      renderTable();
    });
  });

  updateStats();
}

// ─── STATS ───
function updateStats() {
  const projects = new Set(tasks.map(t => t.project)).size;
  const inProgress = tasks.filter(t => t.status === 'In Progress').length;

  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const sevenDays = new Date(today);
  sevenDays.setDate(sevenDays.getDate() + 7);
  const upcoming = tasks.filter(t => {
    const due = new Date(t.due);
    return due >= today && due <= sevenDays && t.status !== 'Completed';
  }).length;

  document.getElementById('statProjects').textContent = projects;
  document.getElementById('statInProgress').textContent = inProgress;
  document.getElementById('statUpcoming').textContent = upcoming;
}

// ─── MODAL ───
const overlay = document.getElementById('modalOverlay');
const form = document.getElementById('addTaskForm');

function openModal() { overlay.classList.add('open'); }
function closeModal() {
  overlay.classList.remove('open');
  form.reset();
}

document.getElementById('openModal').addEventListener('click', openModal);
document.getElementById('closeModal').addEventListener('click', closeModal);
document.getElementById('cancelModal').addEventListener('click', closeModal);
overlay.addEventListener('click', e => { if (e.target === overlay) closeModal(); });

document.addEventListener('keydown', e => { if (e.key === 'Escape') closeModal(); });

// ─── ADD TASK ───
form.addEventListener('submit', e => {
  e.preventDefault();

  const newTask = {
    id: nextId++,
    project: document.getElementById('fProject').value.trim(),
    task: document.getElementById('fTask').value.trim(),
    assigned: document.getElementById('fAssigned').value.trim(),
    start: document.getElementById('fStart').value,
    due: document.getElementById('fDue').value,
    status: document.getElementById('fStatus').value,
    completedDate: document.getElementById('fCompleted').value,
    followUpDate: document.getElementById('fFollowUp').value,
    remarks: document.getElementById('fRemarks').value.trim()
  };

  tasks.push(newTask);
  renderTable();
  closeModal();
});

// ─── INIT ───
renderTable();
