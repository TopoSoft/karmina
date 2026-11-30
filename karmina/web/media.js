// Local media editing only. No provider credentials or generation calls.
export function createMediaStudio(t, reportError) {
  const $ = id => document.getElementById(id);
  let projectId = null, state = { assets: [], cuts: [], exports: [] }, entries = [];
  let baseline = '[]', working = false, token = 0, timer = null;
  const dirty = () => JSON.stringify(entries) !== baseline;
  const base = () => `/api/projects/${projectId}`;
  function element(tag, value, className) {
    const node = document.createElement(tag);
    if (value !== undefined) node.textContent = value;
    if (className) node.className = className;
    return node;
  }
  function button(key, action) {
    const node = element('button', t(key), 'button secondary');
    node.type = 'button'; node.onclick = action; return node;
  }
  async function request(url, data, headers) {
    const response = await fetch(url, data === undefined ? {} : {
      method: 'POST', headers: headers || { 'Content-Type': 'application/json' },
      body: headers ? data : JSON.stringify(data),
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || 'internal_error');
    return result;
  }
  async function execute(action) {
    if (working) return;
    working = true; updateControls();
    try { await action(); }
    catch (e) { reportError(e.message === 'Failed to fetch' ? 'network_error' : e.message); }
    finally { working = false; updateControls(); }
  }
  async function refresh(reset = false) {
    if (!projectId) return;
    const current = token, url = base();
    const next = await request(url + '/media');
    if (current !== token) return;
    state = next;
    if (reset) {
      entries = structuredClone(state.cuts[0]?.entries || []);
      baseline = JSON.stringify(entries);
    }
    render(!reset);
    clearTimeout(timer);
    if (state.exports.some(job => ['queued', 'running'].includes(job.status))) {
      timer = setTimeout(() => refresh().catch(e => reportError(e.message)), 1000);
    }
  }
  function updateControls() {
    $('cut-save').disabled = working || !entries.length;
    $('cut-render').disabled = working || dirty() || !state.cuts.length || state.exports.some(j => ['queued', 'running'].includes(j.status));
    $('media-upload').querySelector('button').disabled = working;
    $('media-refresh').disabled = working;
    $('cut-history').disabled = working;
    document.querySelectorAll('#cut-entries input, #cut-entries button, #media-assets button, #media-upload input').forEach(node => {
      node.disabled = working || node.dataset.locked === 'true';
    });
    $('cut-revision').textContent = dirty() ? t('cut_unsaved') : `${t('cut_revision')}: ${state.cuts[0]?.revision || 0}`;
    $('cut-total').textContent = `${entries.reduce((sum, e) => sum + e.duration, 0).toFixed(2)} ${t('media_seconds')} / 120`;
  }
  function preview(asset, collection = 'assets') {
    const node = element(asset.kind === 'image' ? 'img' : 'video');
    node.src = `${base()}/${collection}/${asset.id}/file`;
    if (node.tagName === 'VIDEO') { node.controls = true; node.preload = 'metadata'; }
    else node.alt = asset.name;
    return node;
  }
  function renderEntries() {
    $('cut-entries').replaceChildren();
    entries.forEach((entry, index) => {
      const asset = state.assets.find(a => a.id === entry.asset_id);
      const row = element('article', undefined, 'cut-entry');
      row.append(element('strong', `${index + 1}. ${asset?.name || entry.asset_id}`));
      for (const [field, key] of [['start', 'media_start'], ['duration', 'media_duration']]) {
        const label = element('label', t(key));
        const input = element('input'); input.type = 'number'; input.step = '.01';
        input.min = field === 'start' ? '0' : '.25';
        input.max = field === 'start' ? String(asset?.duration || 0) : '30';
        input.className = field === 'start' ? 'cut-start' : 'cut-duration';
        input.value = entry[field];
        input.dataset.locked = String(field === 'start' && asset?.kind === 'image');
        input.disabled = working || input.dataset.locked === 'true';
        input.oninput = () => { if (!working) { entry[field] = Number(input.value); updateControls(); } };
        label.append(input); row.append(label);
      }
      const actions = element('div', undefined, 'media-actions');
      const move = direction => {
        if (working) return;
        const target = index + direction;
        if (target < 0 || target >= entries.length) return;
        [entries[index], entries[target]] = [entries[target], entries[index]];
        renderEntries(); updateControls();
      };
      const up = button('media_up', () => move(-1)); up.disabled = index === 0 || working;
      const down = button('media_down', () => move(1)); down.disabled = index === entries.length - 1 || working;
      up.dataset.locked = String(index === 0); down.dataset.locked = String(index === entries.length - 1);
      const remove = button('media_remove', () => { if (!working) { entries.splice(index, 1); renderEntries(); updateControls(); } });
      actions.append(up, down, remove); row.append(actions); $('cut-entries').append(row);
    });
  }
  let assetsSnapshot = '';
  function render(preserve = false) {
    const assetsChanged = assetsSnapshot !== JSON.stringify(state.assets);
    assetsSnapshot = JSON.stringify(state.assets);
    if (!preserve || assetsChanged) {
      $('media-assets').replaceChildren();
      if (!state.assets.length) $('media-assets').append(element('p', t('media_empty')));
      state.assets.forEach(asset => {
        const card = element('article', undefined, 'media-asset');
        const add = button('media_add', () => {
          if (working || entries.length >= 20) return;
          entries.push({ asset_id: asset.id, start: 0, duration: Math.min(asset.duration || 3, 5) });
          renderEntries(); updateControls();
        });
        card.append(preview(asset), element('strong', asset.name),
          element('small', `${asset.width} × ${asset.height} · ${(asset.size / 1048576).toFixed(2)} MiB`), add);
        $('media-assets').append(card);
      });
    }
    if (!preserve) renderEntries();
    const history = $('cut-history'); history.replaceChildren(element('option', t('cut_history')));
    state.cuts.forEach(cut => {
      const option = element('option', `${t('cut_revision')} ${cut.revision} · ${cut.duration.toFixed(2)} ${t('media_seconds')}`);
      option.value = cut.id; history.append(option);
    });
    if (!preserve) $('media-exports').replaceChildren();
    state.exports.forEach(job => {
      const existing = Array.from($('media-exports').children).find(node => node.dataset.jobId === job.id);
      if (existing?.dataset.snapshot === JSON.stringify(job)) return;
      const card = element('article', undefined, 'media-export');
      card.dataset.jobId = job.id; card.dataset.snapshot = JSON.stringify(job);
      card.append(element('strong', `${t('cut_revision')} ${job.cut_revision} · ${t(job.status)}`));
      if (job.status === 'succeeded') {
        card.append(preview({ id: job.id, kind: 'video' }, 'exports'));
        const link = element('a', t('media_download'), 'button secondary');
        link.href = `${base()}/exports/${job.id}/file`; link.download = `karmina-cut-${job.cut_revision}.mp4`;
        card.append(link);
      } else if (job.error) card.append(element('p', t(job.error)));
      if (existing) existing.replaceWith(card);
      else $('media-exports').append(card);
    });
    updateControls();
  }
  $('media-upload').onsubmit = event => {
    event.preventDefault();
    execute(async () => {
      const file = $('media-file').files[0];
      if (!file || file.size > 100 * 1048576) throw new Error('invalid_media');
      if (!$('media-rights').checked) throw new Error('rights_required');
      await request(base() + '/assets', file, {
        'Content-Type': 'application/octet-stream', 'X-File-Name': encodeURIComponent(file.name), 'X-Rights-Confirmed': 'yes',
      });
      $('media-upload').reset(); await refresh();
    });
  };
  $('cut-save').onclick = () => execute(async () => {
    await request(base() + '/cuts', { version: state.cuts[0]?.revision || 0, entries });
    await refresh(true);
  });
  $('cut-render').onclick = () => execute(async () => {
    if (dirty() || !state.cuts[0]) return;
    if (!window.confirm(t('render_confirm'))) return;
    await request(base() + '/renders', { cut_id: state.cuts[0].id });
    await refresh();
  });
  $('media-refresh').onclick = () => {
    if (!dirty() || window.confirm(t('unsaved'))) execute(() => refresh(true));
  };
  $('cut-history').onchange = () => {
    const cut = state.cuts.find(c => c.id === $('cut-history').value);
    if (!cut || working || (dirty() && !window.confirm(t('unsaved')))) return;
    entries = structuredClone(cut.entries); renderEntries(); updateControls();
  };
  return {
    dirty, working: () => working,
    open(id) {
      clearTimeout(timer); token++; projectId = id;
      state = { assets: [], cuts: [], exports: [] }; entries = []; baseline = '[]';
      $('media-upload').reset(); render();
      if (id) refresh(true).catch(e => reportError(e.message));
    },
    localize: () => render(),
  };
}
