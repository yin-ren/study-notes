(() => {
  document.querySelectorAll('[data-sw-copy]').forEach(button => {
    button.addEventListener('click', async () => {
      const area = button.closest('.sw-actions');
      const status = area.querySelector('.sw-action-status');
      const fallback = area.querySelector('.sw-copy-fallback');
      try {
        await navigator.clipboard.writeText(button.dataset.swCopy);
        status.textContent = '已复制链接。';
      } catch {
        fallback.hidden = false;
        fallback.focus();
        fallback.select();
        status.textContent = '链接已选中，可手动复制。';
      }
    });
  });
  document.querySelectorAll('[data-sw-print]').forEach(button => {
    button.addEventListener('click', () => window.print());
  });
})();
