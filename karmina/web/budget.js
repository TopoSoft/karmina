// Local planning controls only. Never submits provider work or payment requests.
export function createBudgetPanel(t, api, reportError, clearError = () => {}) {
  const $ = id => document.getElementById(id);
  let projectId = null, state = null, pending = false, token = 0, baseline = '0.00';
  const money = value => new Intl.NumberFormat(document.documentElement.lang, {
    style: 'currency', currency: 'USD', minimumFractionDigits: 2, maximumFractionDigits: 6,
  }).format(value / 1_000_000);
  const dirty = () => Boolean(projectId) && $('budget-limit').value !== baseline;
  const controls = () => {
    for (const node of $('budget-form').elements) node.disabled = pending || !state;
    $('budget-reload').disabled = pending || !projectId;
  };
  function render() {
    $('budget-status').textContent = state ? `${t('budget_version')}: ${state.version}` : '';
    $('budget-available').textContent = money(state?.available_microusd || 0);
    $('budget-reserved').textContent = money(state?.reserved_microusd || 0);
    $('budget-spent').textContent = money(state?.spent_microusd || 0);
    $('budget-overrun').hidden = !state?.over_budget;
    const history = $('budget-history'); history.replaceChildren();
    if (!state?.events?.length) {
      const p = document.createElement('p'); p.textContent = t('budget_no_events'); history.append(p);
    }
    for (const event of [...(state?.events || [])].reverse()) {
      const p = document.createElement('p');
      p.textContent = `${t('budget_event_' + event.kind)} · ${money(event.limit_microusd ?? event.amount_microusd ?? 0)} · ${event.created_at}`;
      history.append(p);
    }
    controls();
  }
  function accept(next) {
    clearError();
    state = next;
    baseline = (state.limit_microusd / 1_000_000).toFixed(6).replace(/0{1,4}$/, '');
    $('budget-limit').value = baseline;
    $('budget-confirm').checked = false;
    render();
  }
  async function execute(action) {
    if (pending || !projectId) return;
    const current = token;
    pending = true; controls();
    try { await action(); }
    catch (error) { if (current === token) reportError(error.message); }
    finally { if (current === token) { pending = false; controls(); } }
  }
  $('budget-form').onsubmit = event => {
    event.preventDefault();
    execute(async () => {
      if (!$('budget-confirm').checked) throw new Error('confirmation_required');
      const value = $('budget-limit').value;
      if (!/^\d{1,4}(\.\d{1,6})?$/.test(value)) throw new Error('invalid_input');
      const [whole, fraction = ''] = value.split('.');
      const micros = Number(whole) * 1_000_000 + Number(fraction.padEnd(6, '0'));
      if (micros > 1_000_000_000) throw new Error('invalid_input');
      accept(await api(`/api/projects/${projectId}/budget`, {
        version: state.version, limit_microusd: micros, confirmed: true,
      }));
      $('budget-status').textContent += ` · ${t('budget_saved')}`;
    });
  };
  $('budget-reload').onclick = () => {
    if (dirty() && !window.confirm(t('unsaved'))) return;
    execute(async () => accept(await api(`/api/projects/${projectId}/budget`)));
  };
  return {
    dirty, working: () => pending, localize: render,
    open(id) {
      const current = ++token;
      projectId = id; state = null; pending = Boolean(id); baseline = '0.00';
      $('budget-form').reset(); $('budget-limit').value = baseline; render();
      if (id) api(`/api/projects/${id}/budget`).then(next => {
        if (current === token) accept(next);
      }).catch(error => { if (current === token) reportError(error.message); })
        .finally(() => { if (current === token) { pending = false; controls(); } });
    },
  };
}
