(() => {
  const form = document.querySelector('#sw-search-page-form');
  if (!form) return;
  const input = form.elements.namedItem('q');
  const status = document.querySelector('#sw-search-status');
  const normal = value => value.normalize('NFKC').toLocaleLowerCase();
  const entries = [...document.querySelectorAll('[data-sw-entry]')].map(node => ({
    node,
    url: node.querySelector('a').pathname,
    index: normal(node.textContent + ' ' + node.dataset.tags),
    body: ''
  }));
  let bodyState = 'idle', loading;
  const query = () => normal(input.value).trim().split(/\s+/u).filter(Boolean);
  const filter = () => {
    const terms = query();
    let count = 0;
    for (const e of entries) {
      e.node.hidden = !terms.every(term => (e.index + ' ' + e.body).includes(term));
      if (!e.node.hidden) count++;
    }
    if (terms.length && bodyState === 'loading') {
      status.textContent = '正在读取正文索引…';
    } else if (terms.length && bodyState === 'failed') {
      status.textContent = `正文索引暂不可用。标题、分类和标签中找到 ${count} 篇。`;
    } else {
      status.textContent = count ? `共 ${count} 篇` : '未找到匹配的文章。';
    }
  };
  const load = () => {
    if (loading || bodyState === 'ready' || !query().length) return;
    bodyState = 'loading';
    loading = fetch(form.dataset.index, {credentials: 'same-origin'})
      .then(response => {
        if (!response.ok) throw new Error('index_unavailable');
        return response.json();
      })
      .then(index => {
        if (!Array.isArray(index)) throw new Error('invalid_index');
        const byUrl = new Map(index.map(post => [new URL(post.url, location.href).pathname, normal(post.content || '')]));
        for (const entry of entries) entry.body = byUrl.get(entry.url) || '';
        bodyState = 'ready';
      })
      .catch(() => { bodyState = 'failed'; })
      .finally(() => { loading = null; filter(); });
  };
  const update = () => { load(); filter(); };
  input.value = new URL(location.href).searchParams.get('q') || '';
  update();
  input.addEventListener('input', update);
  form.addEventListener('submit', event => {
    event.preventDefault();
    const url = new URL(location.href);
    if (input.value.trim()) url.searchParams.set('q', input.value.trim());
    else url.searchParams.delete('q');
    history.replaceState(null, '', url);
    update();
  });
})();
