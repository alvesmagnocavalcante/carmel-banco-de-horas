let hoursChart = null;

function setTheme(theme, persist = false) {
  document.documentElement.dataset.theme = theme;
  document.querySelector('meta[name="theme-color"]').content = theme === 'dark' ? '#1D1D1B' : '#E8E7E1';
  document.querySelectorAll('[data-theme-toggle]').forEach((button) => {
    button.setAttribute('aria-label', theme === 'dark' ? 'Ativar modo claro' : 'Ativar modo escuro');
    button.title = theme === 'dark' ? 'Ativar modo claro' : 'Ativar modo escuro';
  });
  if (persist) {
    try { localStorage.setItem('carmel-theme', theme); } catch (_) { /* modo privado */ }
  }
  renderChart();
}

function renderIcons() {
  if (window.lucide) window.lucide.createIcons();
}

function closeMobileNav() {
  document.documentElement.dataset.mobileNav = 'closed';
  updateSidebarButton();
}

function updateSidebarButton() {
  const mobile = window.matchMedia('(max-width: 850px)').matches;
  const expanded = mobile ? document.documentElement.dataset.mobileNav === 'open' : document.documentElement.dataset.sidebar !== 'collapsed';
  document.querySelectorAll('[data-sidebar-toggle]').forEach((button) => {
    const label = mobile ? (button.hasAttribute('data-toggle-desktop') || expanded ? 'Fechar menu' : 'Abrir menu') : (expanded ? 'Recolher menu' : 'Expandir menu');
    button.setAttribute('aria-expanded', String(expanded));
    button.setAttribute('aria-label', label);
    button.title = label;
  });
}

function renderChart() {
  const canvas = document.getElementById('hours-chart');
  if (!canvas || !window.Chart) return;
  if (hoursChart) hoursChart.destroy();
  let labels = [];
  let values = [];
  try {
    labels = JSON.parse(canvas.dataset.labels);
    values = JSON.parse(canvas.dataset.values);
  } catch (_) { return; }
  const context = canvas.getContext('2d');
  const dark = document.documentElement.dataset.theme === 'dark';
  const fill = context.createLinearGradient(0, 0, 0, 230);
  fill.addColorStop(0, dark ? 'rgba(231, 208, 167, .24)' : 'rgba(177, 77, 29, .15)');
  fill.addColorStop(1, dark ? 'rgba(231, 208, 167, 0)' : 'rgba(177, 77, 29, 0)');
  hoursChart = new Chart(canvas, {
    type: 'line',
    data: { labels, datasets: [{ data: values, borderColor: dark ? '#E7D0A7' : '#B14D1D', backgroundColor: fill, fill: true, borderWidth: 2, pointRadius: values.length > 14 ? 0 : 3, pointHoverRadius: 5, pointBackgroundColor: dark ? '#E7D0A7' : '#B14D1D', tension: .35 }] },
    options: {
      responsive: true, maintainAspectRatio: false, animation: { duration: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 850, easing: 'easeOutCubic' },
      plugins: { legend: { display: false }, tooltip: { backgroundColor: dark ? '#1D1D1B' : '#4C3427', padding: 10, displayColors: false, callbacks: { label: (item) => `Saldo: ${item.parsed.y.toLocaleString('pt-BR', { maximumFractionDigits: 2 })} h` } } },
      scales: {
        x: { grid: { display: false }, border: { display: false }, ticks: { color: dark ? '#DBD4CA' : '#9F9385', font: { family: 'Roboto', size: 9 }, maxTicksLimit: 7 } },
        y: { grid: { color: dark ? '#5A483B' : '#DBD4CA', drawTicks: false }, border: { display: false, dash: [4, 4] }, ticks: { color: dark ? '#DBD4CA' : '#9F9385', padding: 10, font: { family: 'Roboto', size: 9 }, callback: (v) => `${v}h` } }
      }
    }
  });
}

document.addEventListener('DOMContentLoaded', () => {
  renderIcons();
  setTheme(document.documentElement.dataset.theme || 'light');
  document.querySelectorAll('[data-theme-toggle]').forEach((button) => button.addEventListener('click', () => {
    setTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark', true);
  }));
  const passwordToggle = document.querySelector('[data-password-toggle]');
  passwordToggle?.addEventListener('click', () => {
    const input = document.querySelector('#password');
    const visible = input.type === 'password';
    input.type = visible ? 'text' : 'password';
    passwordToggle.setAttribute('aria-label', visible ? 'Ocultar senha' : 'Mostrar senha');
    passwordToggle.title = passwordToggle.getAttribute('aria-label');
    passwordToggle.innerHTML = `<i data-lucide="${visible ? 'eye-off' : 'eye'}" aria-hidden="true"></i>`;
    renderIcons();
  });
  document.querySelectorAll('[data-demo-username]').forEach((button) => button.addEventListener('click', () => {
    document.querySelector('#username').value = button.dataset.demoUsername;
    document.querySelector('#password').value = button.dataset.demoPassword;
    document.querySelectorAll('.demo-profile').forEach((item) => item.classList.toggle('selected', item === button));
    document.querySelector('#username').focus();
  }));
  document.querySelectorAll('[data-sidebar-toggle]').forEach((sidebarToggle) => sidebarToggle.addEventListener('click', () => {
    if (window.matchMedia('(max-width: 850px)').matches) {
      document.documentElement.dataset.mobileNav = document.documentElement.dataset.mobileNav === 'open' ? 'closed' : 'open';
    } else {
      const next = document.documentElement.dataset.sidebar === 'collapsed' ? 'expanded' : 'collapsed';
      document.documentElement.dataset.sidebar = next;
      try { localStorage.setItem('carmel-sidebar', next); } catch (_) { /* modo privado */ }
    }
    updateSidebarButton();
  }));
  document.querySelector('[data-sidebar-dismiss]')?.addEventListener('click', closeMobileNav);
  document.querySelectorAll('.nav-link').forEach((link) => link.addEventListener('click', () => {
    document.querySelectorAll('.nav-link').forEach((item) => item.classList.toggle('is-active', item === link));
    closeMobileNav();
  }));
  document.addEventListener('keydown', (event) => { if (event.key === 'Escape') closeMobileNav(); });
  window.addEventListener('resize', () => { closeMobileNav(); updateSidebarButton(); });
  updateSidebarButton();
});
document.body.addEventListener('htmx:afterSwap', (event) => {
  if (event.detail.target.id === 'dashboard-content') { renderIcons(); renderChart(); }
});
