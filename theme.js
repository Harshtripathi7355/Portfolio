// Runs in <head>: a saved choice wins, otherwise the browser's own setting does.
document.documentElement.classList.add('js');
(() => {
  const root = document.documentElement, mq = matchMedia('(prefers-color-scheme: dark)');
  let saved = null;
  try { saved = localStorage.getItem('theme'); } catch {}
  if (saved === 'light' || saved === 'dark') root.dataset.theme = saved;
  const isDark = () => (root.dataset.theme ? root.dataset.theme === 'dark' : mq.matches);
  const sync = () => {
    document.querySelectorAll('.theme').forEach((b) => b.setAttribute('aria-checked', String(isDark())));
    dispatchEvent(new Event('themechange'));
  };
  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.theme').forEach((b) => {
      b.hidden = false;
      b.addEventListener('click', () => {
        root.dataset.theme = isDark() ? 'light' : 'dark';
        try { localStorage.setItem('theme', root.dataset.theme); } catch {}
        sync();
      });
    });
    sync();
  });
  mq.addEventListener('change', sync);
})();
