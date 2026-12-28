(() => {
  const root = document.documentElement;
  const saved = localStorage.getItem('techstore-theme');
  if (saved) root.dataset.theme = saved;
  const themeBtn = document.getElementById('themeToggle');
  const updateIcon = () => { if(themeBtn) themeBtn.innerHTML = root.dataset.theme === 'dark' ? '<i class="bi bi-sun"></i>' : '<i class="bi bi-moon-stars"></i>'; };
  updateIcon();
  themeBtn?.addEventListener('click', () => { root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark'; localStorage.setItem('techstore-theme', root.dataset.theme); updateIcon(); });
  document.getElementById('menuToggle')?.addEventListener('click', () => document.getElementById('navBottom')?.classList.toggle('open'));
  document.getElementById('dashMenu')?.addEventListener('click', () => document.querySelector('.dash-sidebar')?.classList.toggle('open'));
  setTimeout(() => document.querySelectorAll('.toast-msg').forEach(x => x.remove()), 5000);
})();
