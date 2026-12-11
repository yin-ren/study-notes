(() => {
  const form = document.querySelector('#sw-search-page-form');
  if (!form) return;
  const input = form.elements.namedItem('q');
  const status = document.querySelector('#sw-search-status');
  const normal = (value) => value.normalize('NFKC').toLocaleLowerCase();
  const entries = [...document.querySelectorAll('[data-sw-entry]')].map(node => ({
    node, index: normal(node.textContent + ' ' + node.dataset.tags)
  }));
  const filter = () => {
    const terms = normal(input.value).trim().split(/\s+/u).filter(Boolean);
    let count = 0;
    for (const {node, index} of entries) {
      node.hidden = !terms.every(term => index.includes(term));
      if (!node.hidden) count++;
    }
    status.textContent = count ? `共 ${count} 篇` : '未找到匹配的文章。';
  };
  input.value = new URL(location.href).searchParams.get('q') || '';
  filter();
  input.addEventListener('input', filter);
  form.addEventListener('submit', event => {
    event.preventDefault();
    const url = new URL(location.href);
    if (input.value.trim()) url.searchParams.set('q', input.value.trim());
    else url.searchParams.delete('q');
    history.replaceState(null, '', url);
    filter();
  });
})();
