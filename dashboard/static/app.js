'use strict';
const $ = (s, el = document) => el.querySelector(s);
const content = $('#content');
const prefs = window.pipelinePreferences;
let state = { videos: [], channels: [], pipelines: [], options: {} };
let query = '';
let pollTimer = null;
let renderToken = 0;
let redraw = null;          // re-renders the current page from memory (used by search)

const esc = (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const enc = encodeURIComponent;
const fileUrl = (id, file, download) => `/files/${enc(id)}/${file.split('/').map(enc).join('/')}${download ? '?download' : ''}`;
const idChannel = (id) => id.split('--')[0];
const videoHref = (v) => `#/channel/${enc(v.channel || idChannel(v.id))}/v/${enc(v.id)}`;
const channelHref = (slug, tab) => `#/channel/${enc(slug)}${tab && tab !== 'ringkasan' ? `/${tab}` : ''}`;
const pipelineHref = (nama) => `#/pipeline/${enc(nama)}`;
const when = (t) => new Intl.DateTimeFormat('id-ID', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' }).format(new Date(t * 1000));
const size = (n) => n > 1e6 ? `${(n / 1e6).toFixed(1).replace('.', ',')} MB` : `${Math.max(1, Math.round(n / 1e3))} KB`;
const seconds = (s) => s == null ? '—' : `${s.toFixed(1).replace('.', ',')} dtk`;
const badge = (text, tone) => `<span class="badge"${tone ? ` data-tone="${tone}"` : ''}>${esc(text)}</span>`;
const empty = (text) => `<p class="empty">${esc(text)}</p>`;
const note = (label, html, cls = 'note') => `<div class="${cls}"><span class="note-label">${esc(label)}</span>${html}</div>`;
const panel = (title, body, { action = '', cls = '', flush = false } = {}) =>
  `<section class="panel ${cls}"><div class="panel-head"><h2>${esc(title)}</h2>${action}</div><div class="panel-body${flush ? ' flush' : ''}">${body}</div></section>`;
const videoHead = (title, text, { side = '' } = {}) =>
  `<header class="page-head video-head"><div><h2>${esc(title)}</h2>${text ? `<p>${text}</p>` : ''}</div>${side}</header>`;
const pageHead = (title, text, { side = '' } = {}) =>
  `<header class="page-head"><div><h1>${esc(title)}</h1>${text ? `<p>${text}</p>` : ''}</div>${side}</header>`;
const td = (label, html, cls = '') => `<td data-label="${esc(label)}"${cls ? ` class="${cls}"` : ''}><div>${html}</div></td>`;
const table = (heads, rows) => `<div class="table-wrap"><table class="cards"><thead><tr>${heads.map((h) => `<th${h.startsWith('>') ? ' class="right"' : ''}>${esc(h.replace(/^>/, ''))}</th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div>`;
const stat = (label, value, tone = '') => `<div><span class="stat-label">${esc(label)}</span><span class="stat-number ${tone}">${value}</span></div>`;
const optionLabel = (kind, id) => ((state.options[kind] || []).find(([k]) => k === id) || [id, id])[1];
const GATE_BADGE = { open: ['Belum diperiksa'], approved: ['Disetujui', 'success'], rejected: ['Ditolak', 'error'], stale: ['Periksa ulang', 'warn'] };
const gateTitle = (v, n) => `Gerbang ${(v.gateList.find((g) => g.id === String(n)) || { name: n }).name}`;
const jobName = (job) => (state.options.jobs || {})[job.kind] || job.kind;
const isPaid = (tool) => (state.options.paid || []).includes(tool);

function toast(message, tone) {
  const item = document.createElement('div');
  item.className = 'toast';
  if (tone) item.dataset.tone = tone;
  item.setAttribute('role', tone === 'error' ? 'alert' : 'status');
  item.innerHTML = `<div><span class="note-label">${tone === 'error' ? 'GAGAL' : 'INFO'}</span>${esc(message)}</div><button type="button" class="toast-close" aria-label="Tutup notifikasi">×</button>`;
  $('.toast-close', item).onclick = () => item.remove();
  $('#toasts').append(item);
  setTimeout(() => item.remove(), 15000);
}

async function api(url, options = {}) {
  let res;
  try {
    res = await fetch(url, { ...options, headers: { 'X-Pipeline': '1', ...options.headers } });
  } catch {
    throw new Error('Server dashboard tidak menjawab. Jalankan python3 dashboard/server.py.');
  }
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.error || `Gagal (${res.status})`);
  return data;
}
const post = (url, body) => api(url, { method: 'POST', body: JSON.stringify(body || {}), headers: { 'Content-Type': 'application/json' } });
const act = async (fn, done) => {
  try { const r = await fn(); if (done) toast(done); return r; } catch (e) { toast(e.message, 'error'); return null; } finally { route(); }
};

// ---------- sidebar ----------
const MENU = [['#/', 'Dashboard'], ['#/channel', 'Workspace'], ['#/pipeline', 'Pipeline'], ['#/konfigurasi', 'Konfigurasi']];
const tab = (href, label, current, extra = '') =>
  `<a class="side-tab" href="${href}"${current ? ' aria-current="page"' : ''} title="${esc(label)}"><span class="tab-label">${esc(label)}</span>${extra}</a>`;
const waiting = (list = state.videos) => list.filter((v) => v.awaiting);

function renderNav() {
  const hash = location.hash || '#/';
  const section = (href) => href === '#/' ? hash === '#/' : hash === href || hash.startsWith(`${href}/`);
  const nWait = waiting().length;
  document.title = nWait ? `(${nWait}) ai.nimate` : 'ai.nimate';
  const menu = MENU.map(([href, label]) => tab(href, label, href === '#/channel' ? hash === href : section(href),
    href === '#/' && nWait ? `<span class="tab-state wait">${nWait}</span>` : '')).join('');
  const channels = state.channels.map((c) => tab(channelHref(c.slug), c.nama, hash.startsWith(channelHref(c.slug)) || hash.startsWith(`#/video/${enc(c.slug)}--`),
    `<span class="tab-state${c.awaiting ? ' wait' : ''}">${c.awaiting ? `${c.awaiting} ●` : c.videos}</span>`)).join('');
  $('#side-nav').innerHTML = `<div class="side-group"><div class="side-group-title">Menu</div>${menu}</div>`
    + `<div class="side-group"><div class="side-group-title">Workspace</div>${channels || '<p class="side-empty">Belum ada workspace.</p>'}</div>`;
  const label = MENU.find(([href]) => section(href));
  $('#mobile-current').textContent = label ? label[1] : '';
}

function closeMenu() {
  $('#sidebar').classList.remove('is-open');
  $('#menu').setAttribute('aria-expanded', 'false');
}

// ---------- shared pieces ----------
const matches = (v) => `${v.name} ${v.series || ''} ${v.channelName}`.toLowerCase().includes(query);
const waitingGate = (v) => v.awaiting || v.gateList.map((g) => g.id).find((n) => v.gates[n] !== 'approved');
const meter = (ratio) => `<div class="meter" aria-hidden="true"><span style="width:${Math.min(1, ratio) * 100}%"></span></div>`;
const series = (v) => v.series ? v.series.replace(/_/g, ' ') : 'Video lepas';
const ratio = (v) => v.done / v.stages.length;
const channelOf = (slug) => state.channels.find((c) => c.slug === slug);

function gateState(v) {
  const g = waitingGate(v) || '3';
  const [text, tone] = GATE_BADGE[v.gates[g]];
  return badge(`${v.gateList.find((x) => x.id === g).name}: ${text}`, tone);
}

function queueTable(list, emptyText, { workspace = true } = {}) {
  if (!list.length) return empty(emptyText);
  return table(['Video', ...(workspace ? ['Workspace'] : []), 'Gerbang', 'Status', '>Aksi'], list.map((v) => {
    const n = waitingGate(v);
    return `<tr data-href="${videoHref(v)}">${td('Video', `<a class="row-title" href="${videoHref(v)}">${esc(v.name)}</a><small>${esc(series(v))}</small>`)}
      ${workspace ? td('Workspace', esc(v.channelName)) : ''}${td('Gerbang', esc(gateTitle(v, n)))}${td('Status', badge(...GATE_BADGE[v.gates[n]]))}
      ${td('Aksi', `<div class="actions"><a class="btn" data-size="small" href="${videoHref(v)}">Periksa</a>${deleteButton(v)}</div>`, 'right')}</tr>`;
  }).join(''));
}

// Any video that is not being processed can be archived: moved to archives/, never erased.
const deleteButton = (v) => v.canDelete ? `<button type="button" class="btn" data-size="small" data-variant="danger" data-delete="${esc(v.id)}" data-name="${esc(v.name)}">Arsipkan</button>` : '';

async function deleteDraft(id, name, goHome) {
  if (!confirm(`Arsipkan "${name}"?\n\nFolder videonya dipindah ke archives/, tidak dihapus, dan bisa dikembalikan.`)) return;
  const r = await act(() => post(`/api/videos/${enc(id)}/delete`), null);
  if (r) { toast(`Dipindah ke ${r.arsip}`); if (goHome) location.hash = goHome; }
}

function bindRows() {
  content.querySelectorAll('[data-delete]').forEach((b) => { b.onclick = (event) => { event.stopPropagation(); deleteDraft(b.dataset.delete, b.dataset.name); }; });
  content.querySelectorAll('tr[data-href]').forEach((row) => {
    row.onclick = (event) => { if (!event.target.closest('a, button, input, select')) location.hash = row.dataset.href; };
  });
}

// ---------- dashboard ----------
function pageDashboard() {
  const vids = state.videos;
  const wait = waiting().filter(matches);
  const failed = vids.filter((v) => v.job && v.job.status === 'failed').filter(matches);
  const running = vids.filter((v) => v.job && v.job.status === 'running').filter(matches);
  const jobList = (list, tone) => `<ul class="line-list">${list.map((v) => `<li><div><a href="${videoHref(v)}">${esc(v.name)}</a><small>${esc(v.channelName)} · ${esc(jobName(v.job))} · mulai ${when(v.job.started)}</small></div>${badge(tone === 'error' ? 'Gagal' : 'Berjalan', tone)}</li>`).join('')}</ul>`;
  content.innerHTML = `<div class="content">
    <h1 class="sr-only">Dashboard</h1>
    ${panel(`Menunggu keputusan · ${wait.length}`, queueTable(wait, query ? 'Tidak ada yang cocok dengan pencarian.' : 'Tidak ada yang menunggu keputusan.'),
      { flush: true, action: '<button type="button" class="btn" data-size="small" id="reload">Muat ulang</button>' })}
    ${failed.length ? panel(`Gagal · ${failed.length}`, jobList(failed, 'error'), { flush: true }) : ''}
    ${running.length ? panel(`Sedang berjalan · ${running.length}`, jobList(running, 'info'), { flush: true }) : ''}
    ${panel('Workspace', state.channels.length ? table(['Workspace', 'Pipeline', 'Menunggu', 'Draf naskah', 'Siap diunggah', 'Video'], state.channels.map((c) => `<tr data-href="${channelHref(c.slug)}">
      ${td('Workspace', `<a class="row-title" href="${channelHref(c.slug)}">${esc(c.nama)}</a><small>${esc(c.tema || '—')}</small>`)}
      ${td('Pipeline', `${esc(c.pipeline)}${c.template.baru ? ` ${badge('Versi baru', 'warn')}` : ''}`)}
      ${td('Menunggu', c.awaiting ? badge(c.awaiting, 'warn') : '<span class="muted">0</span>')}
      ${td('Draf naskah', `<span class="num">${c.drafts}/${c.draftLimit}</span>${c.drafts >= c.draftLimit ? ` ${badge('Penuh', 'warn')}` : ''}`)}
      ${td('Siap diunggah', `<span class="num">${c.readyToPublish}</span>`)}${td('Video', `<span class="num">${c.videos}</span>`)}</tr>`).join(''))
      : empty('Belum ada workspace.'), { flush: true, action: '<a class="btn" data-size="small" href="#/channel">Kelola workspace</a>' })}
  </div>`;
  $('#reload').onclick = () => route();
  bindRows();
  clearTimeout(pollTimer);
  if (running.length) pollTimer = setTimeout(() => route(), 5000);    // keep the running list honest
}

// ---------- popup ----------
const modal = (id, title, body) => `<dialog class="modal" id="${id}" aria-labelledby="${id}-title">
  <div class="modal-head"><h2 id="${id}-title">${esc(title)}</h2><button type="button" class="modal-close" aria-label="Tutup">×</button></div>
  <div class="modal-body">${body}</div></dialog>`;

// Opens the dialog from a button; on submit the form is sent and the dialog stays open if the server refuses.
function bindCreate(dialogId, openId, url, onDone) {
  const dialog = $(`#${dialogId}`);
  const form = $('form', dialog);
  $(`#${openId}`).onclick = () => { dialog.showModal(); $('input', form).focus(); };
  dialog.querySelectorAll('.modal-close, [data-close]').forEach((b) => { b.onclick = () => dialog.close(); });
  dialog.addEventListener('click', (event) => { if (event.target === dialog) dialog.close(); });
  form.onsubmit = async (event) => {
    event.preventDefault();
    const submit = $('[type="submit"]', form);
    submit.disabled = true;
    try {
      const r = await post(url, Object.fromEntries(new FormData(form)));
      dialog.close();
      onDone(r);
    } catch (e) {
      toast(e.message, 'error');
    } finally {
      submit.disabled = false;
    }
  };
}

// ---------- pipeline ----------
function pagePipelines() {
  content.innerHTML = `<div class="content">${pageHead('Pipeline', '', { side: '<button type="button" class="btn" data-variant="primary" id="add-pipeline">+ Tambah pipeline</button>' })}
    ${panel('Template', state.pipelines.length ? table(['Pipeline', 'Proses', 'Gerbang', 'Versi', 'Dipakai'], state.pipelines.map((p) => `<tr data-href="${pipelineHref(p.nama)}">
      ${td('Pipeline', `<a class="row-title" href="${pipelineHref(p.nama)}">${esc(p.judul)}</a><small>${esc(p.deskripsi)}</small>`)}
      ${td('Proses', `${esc(optionLabel('suara', p.proses.suara))} · ${esc(optionLabel('visual', p.proses.visual))} · ${esc(optionLabel('render_di', p.proses.render_di))}${p.paid.length ? `<small>Berbayar: ${p.paid.map((x) => esc(optionLabel(x === 'vastai' ? 'render_di' : ['higgsfield', 'google_ai_studio'].includes(x) ? 'visual' : 'suara', x))).join(', ')}</small>` : ''}`)}
      ${td('Gerbang', p.gerbang.map((g) => badge(g)).join(''))}
      ${td('Versi', `<span class="num">v${p.versi}</span>`)}
      ${td('Dipakai', p.channels.length ? `${p.channels.length} workspace` : '<span class="muted">—</span>')}</tr>`).join('')) : empty('Belum ada pipeline.'), { flush: true })}
    ${modal('new-pipeline-dialog', 'Tambah pipeline', `<form class="form-grid" id="new-pipeline">
      <div><label class="field-label" for="np-judul">Judul</label><input id="np-judul" name="judul" required maxlength="60" placeholder="Fauna & Flora versi Inggris"></div>
      <div><label class="field-label" for="np-nama">Nama folder</label><input id="np-nama" name="nama" required pattern="[a-z0-9][a-z0-9\\-]{1,39}" placeholder="fauna-flora-en"><small class="hint">Huruf kecil, angka, tanda minus. Tidak bisa diganti.</small></div>
      <div class="span-2"><label class="field-label" for="np-dari">Mulai dari</label><select id="np-dari" name="dari"><option value="">Kosong (Remotion + ElevenLabs)</option>${state.pipelines.map((p) => `<option value="${esc(p.nama)}">Salin ${esc(p.judul)}</option>`).join('')}</select></div>
      <div class="span-2"><label class="field-label" for="np-desk">Deskripsi</label><input id="np-desk" name="deskripsi" maxlength="400"></div>
      <div class="span-2 actions"><button class="btn" data-variant="primary" type="submit">Buat pipeline</button><button class="btn" type="button" data-close>Batal</button></div></form>`)}
  </div>`;
  bindRows();
  slugFrom($('#np-judul'), $('#np-nama'));
  bindCreate('new-pipeline-dialog', 'add-pipeline', '/api/pipelines', (r) => { toast('Pipeline dibuat.'); location.hash = pipelineHref(r.nama); });
}

function slugFrom(source, target) {
  let touched = false;
  target.oninput = () => { touched = true; };
  source.oninput = () => {
    if (!touched) target.value = source.value.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 40);
  };
}

// The same form edits a template and a workspace's own copy.
function alurForm(d, { id, submit }) {
  const a = d.alur;
  const sel = (name, kind, value) => `<select id="${id}-${name.replace('.', '-')}" name="${name}">${state.options[kind].map(([k, label]) => `<option value="${k}"${k === value ? ' selected' : ''}>${esc(label)}</option>`).join('')}</select>`;
  const field = (label, name, html) => `<div><label class="field-label" for="${id}-${name.replace('.', '-')}">${label}</label>${html}</div>`;
  const num = (name, value, min, max) => `<input type="number" id="${id}-${name.replace('.', '-')}" name="${name}" value="${value}" min="${min}" max="${max}" required>`;
  const check = (name, label, on, disabled) => `<label class="check"><input type="checkbox" name="${name}"${on ? ' checked' : ''}${disabled ? ' disabled' : ''}>${esc(label)}</label>`;
  const gates = ['naskah', 'preview', 'video'].map((g) => check(`gerbang.${g}`, { naskah: 'Gerbang Naskah', preview: 'Gerbang Video Preview', video: 'Gerbang Akhir' }[g],
    a.gerbang.includes(g) || d.requiredGates.includes(g), d.requiredGates.includes(g))).join('');
  return `<form class="stack" id="${id}">
    <fieldset class="block"><legend>Identitas</legend><div class="form-grid">
      ${field('Judul', 'judul', `<input id="${id}-judul" name="judul" value="${esc(a.judul)}" maxlength="60" required>`)}
      ${field('Deskripsi', 'deskripsi', `<input id="${id}-deskripsi" name="deskripsi" value="${esc(a.deskripsi)}" maxlength="400">`)}</div></fieldset>
    <fieldset class="block"><legend>1 · Naskah</legend><p class="block-help">Model bawaan untuk + Naskah (AI). Naskah selalu berhenti di Gerbang Naskah.</p><div class="form-grid">
      ${field('Model naskah', 'starter.llm', sel('starter.llm', 'llm', a.starter.llm))}</div></fieldset>
    <fieldset class="block"><legend>2 · Produksi</legend><p class="block-help">Alat yang dipakai pipeline ini, sebagai catatan untuk agen dan untuk Anda.</p><div class="form-grid three">
      ${field('Suara', 'proses.suara', sel('proses.suara', 'suara', a.proses.suara))}
      ${field('Visual', 'proses.visual', sel('proses.visual', 'visual', a.proses.visual))}
      ${field('Tempat render', 'proses.render_di', sel('proses.render_di', 'render_di', a.proses.render_di))}
      ${field('Agen Blender', 'proses.agen', sel('proses.agen', 'agen', a.proses.agen || 'claude_cli'))}</div>
      <small class="hint">Agen Blender jalan otomatis setelah Gerbang Naskah disetujui (pipeline Blender), memakai login CLI di komputer ini.</small>
      <div class="paid-note"></div></fieldset>
    <fieldset class="block"><legend>3 · Pemeriksaan</legend><p class="block-help">Durasi di luar batas ditandai di halaman video.</p><div class="form-grid three">
      ${field('Durasi minimum (dtk)', 'pemeriksaan.durasi_min', num('pemeriksaan.durasi_min', a.pemeriksaan.durasi_min, 5, 180))}
      ${field('Durasi maksimum (dtk)', 'pemeriksaan.durasi_max', num('pemeriksaan.durasi_max', a.pemeriksaan.durasi_max, 5, 180))}
      <div class="span-3">${check('pemeriksaan.qa_gerak', d.canQa ? 'QA gerak (qa_motion.py)' : 'QA gerak (hanya untuk pipeline rickstyle)', a.pemeriksaan.qa_gerak, !d.canQa)}</div></div></fieldset>
    <fieldset class="block"><legend>Gerbang manusia</legend><p class="block-help">Gerbang yang terkunci wajib untuk pipeline ini.</p><div class="check-row">${gates}</div></fieldset>
    <fieldset class="block"><legend>Gaya · <code>${esc(d.file)}</code></legend><p class="block-help">Instruksi untuk agent: tema ide, persona, gaya naskah, animasi, suara, larangan.</p>
      <textarea class="code-area" name="gaya" rows="18" spellcheck="false" aria-label="Isi ${esc(d.file)}">${esc(d.gaya)}</textarea></fieldset>
    <div class="actions"><button class="btn" data-variant="primary" type="submit">${esc(submit)}</button></div></form>`;
}

function readAlurForm(form) {
  const f = new FormData(form);
  const get = (k) => f.get(k);
  const on = (k) => form.elements[k].checked;
  return {
    alur: {
      judul: get('judul'), deskripsi: get('deskripsi'),
      starter: { llm: get('starter.llm') },
      proses: { suara: get('proses.suara'), visual: get('proses.visual'), render_di: get('proses.render_di'), agen: get('proses.agen') },
      pemeriksaan: { durasi_min: get('pemeriksaan.durasi_min'), durasi_max: get('pemeriksaan.durasi_max'), qa_gerak: on('pemeriksaan.qa_gerak') },
      gerbang: ['naskah', 'preview', 'video'].filter((g) => on(`gerbang.${g}`)),
    },
    gaya: get('gaya'),
  };
}

function bindAlurForm(form, url, done) {
  const paid = () => {
    const picked = ['proses.suara', 'proses.visual', 'proses.render_di'].map((k) => form.elements[k].value).filter(isPaid);
    $('.paid-note', form).innerHTML = picked.length ? note('Berbayar', `${picked.map((x) => esc(optionLabel(x === 'vastai' ? 'render_di' : ['higgsfield', 'google_ai_studio'].includes(x) ? 'visual' : 'suara', x))).join(', ')} berbayar per pemakaian.`) : '';
  };
  form.addEventListener('change', paid);
  paid();
  form.onsubmit = (event) => {
    event.preventDefault();
    act(() => post(url, readAlurForm(form)), done);
  };
}

async function pagePipeline(nama, token) {
  const d = await api(`/api/pipelines/${enc(nama)}`);
  if (token !== renderToken) return;
  content.innerHTML = `<div class="content">${pageHead(d.alur.judul, `${esc(d.alur.deskripsi)}`, {
    crumbs: '<a href="#/pipeline">Pipeline</a> / template', side: `<span class="badge" data-tone="info">v${d.alur.versi}</span>` })}
    <div class="detail-layout">
      <div class="detail-main">${panel('Alur dan gaya', alurForm(d, { id: 'tpl', submit: 'Simpan sebagai versi baru' }))}</div>
      <aside class="detail-side">
        ${note('Template', 'Menyimpan membuat versi baru. Workspace yang memakai template ini tidak berubah; mereka hanya mendapat tanda "versi baru".', 'info')}
        ${panel('Dipakai workspace', d.channels.length ? `<ul class="line-list">${d.channels.map((c) => `<li><div><a href="${channelHref(c.slug, 'pipeline')}">${esc(c.nama)}</a><small>salinan v${c.versi}${c.dikustom ? ' · dikustom' : ''}</small></div>${c.versi < d.alur.versi ? badge('Tertinggal', 'warn') : badge('Terbaru', 'success')}</li>`).join('')}</ul>` : empty('Belum dipakai.'), { flush: true })}
        ${panel('Riwayat versi', `<ul class="line-list"><li><div><strong>v${d.alur.versi}</strong><small>sekarang</small></div></li>${d.versions.map((v) => `<li><div><strong>v${v.versi}</strong><small>${when(v.time)}</small></div></li>`).join('')}</ul>`, { flush: true })}
      </aside>
    </div></div>`;
  bindAlurForm($('#tpl'), `/api/pipelines/${enc(nama)}`, 'Template disimpan.');
}

// ---------- workspace ----------
function pageChannels() {
  content.innerHTML = `<div class="content">${pageHead('Workspace', '', { side: '<button type="button" class="btn" data-variant="primary" id="add-channel">+ Tambah workspace</button>' })}
    ${panel('Daftar workspace', state.channels.length ? table(['Workspace', 'Pipeline', 'Bahasa', 'Video'], state.channels.map((c) => `<tr data-href="${channelHref(c.slug)}">
      ${td('Workspace', `<a class="row-title" href="${channelHref(c.slug)}">${esc(c.nama)}</a><small>${esc(c.tema || '—')}</small>`)}
      ${td('Pipeline', `${esc(c.pipeline)}${c.dikustom ? `<small>dikustom</small>` : ''}`)}
      ${td('Bahasa', esc(c.bahasa))}
      ${td('Video', `<span class="num">${c.videos}</span>`)}</tr>`).join('')) : empty('Belum ada workspace.'), { flush: true })}
    ${modal('new-channel-dialog', 'Tambah workspace', state.pipelines.length ? `<form class="form-grid" id="new-channel">
      <div><label class="field-label" for="nc-nama">Nama</label><input id="nc-nama" name="nama" required maxlength="60" placeholder="Fauna & Flora"></div>
      <div><label class="field-label" for="nc-slug">Slug</label><input id="nc-slug" name="slug" required pattern="[a-z0-9][a-z0-9\\-]{1,39}" placeholder="fauna-flora"><small class="hint">Nama folder di channels/. Tidak bisa diganti.</small></div>
      <div><label class="field-label" for="nc-pipeline">Pipeline</label><select id="nc-pipeline" name="pipeline">${state.pipelines.map((p) => `<option value="${esc(p.nama)}">${esc(p.judul)} (v${p.versi})</option>`).join('')}</select></div>
      <div><label class="field-label" for="nc-bahasa">Bahasa</label><input id="nc-bahasa" name="bahasa" value="id" required pattern="[a-z]{2,3}(-[a-z]{2})?"></div>
      <div class="span-2"><label class="field-label" for="nc-tema">Tema</label><input id="nc-tema" name="tema" maxlength="200" placeholder="Penjelasan animasi tentang hewan dan tumbuhan"></div>
      <div class="span-2 actions"><button class="btn" data-variant="primary" type="submit">Buat workspace</button><button class="btn" type="button" data-close>Batal</button></div></form>`
      : `<form>${empty('Buat pipeline dulu.')}<div class="actions"><button class="btn" type="button" data-close>Tutup</button></div></form>`)}
  </div>`;
  bindRows();
  if (!state.pipelines.length) { bindCreate('new-channel-dialog', 'add-channel', '', () => {}); return; }
  slugFrom($('#nc-nama'), $('#nc-slug'));
  bindCreate('new-channel-dialog', 'add-channel', '/api/channels', (r) => { toast('Channel dibuat.'); location.hash = channelHref(r.slug); });
}

// Remembers the last drawn workspace tab bar, so the underline can slide from the old tab and new tabs can slide in.
let tabMemo = {};
const motionOk = () => !matchMedia('(prefers-reduced-motion: reduce)').matches;

function settleTabs(memo, open, key) {
  const nav = $('.ws-tabs', content);
  const ink = $('.ws-ink', nav);
  const cur = $('[aria-current="page"]', nav);
  const target = cur && (cur.closest('.video-tabname') || cur);
  nav.scrollLeft = memo.scroll || 0;
  nav.querySelectorAll('.video-tabname').forEach((t) => {
    const id = $('[data-close-tab]', t).dataset.closeTab;
    if (memo.ids && !memo.ids.includes(id) && motionOk()) t.classList.add('tab-enter');
  });
  if (target) {
    if (memo.ink && memo.key !== key) {                          // start where the previous tab was, then slide
      ink.style.transition = 'none';
      ink.style.width = `${memo.ink.w}px`;
      ink.style.transform = `translateX(${memo.ink.x}px)`;
      void ink.offsetWidth;
      ink.style.transition = '';
    }
    const place = () => {
      ink.style.width = `${target.offsetWidth}px`;
      ink.style.transform = `translateX(${target.offsetLeft}px)`;
      tabMemo = { slug: memo.slug, ids: open, key, ink: { x: target.offsetLeft, w: target.offsetWidth }, scroll: nav.scrollLeft };
    };
    place();                       // the forced reflow above makes this a transition, no animation frame needed
    const left = target.offsetLeft, right = left + target.offsetWidth;   // keep the current tab visible without moving the page
    if (left < nav.scrollLeft) nav.scrollLeft = left - 8;
    else if (right > nav.scrollLeft + nav.clientWidth) nav.scrollLeft = right - nav.clientWidth + 8;
  }
  nav.onscroll = () => { tabMemo.scroll = nav.scrollLeft; };
}

// Plays the closing animation of a tab before the page changes.
const leave = (el) => new Promise((resolve) => {
  if (!el || !motionOk()) { resolve(); return; }
  el.style.maxWidth = `${el.offsetWidth}px`;
  el.classList.add('tab-leave');
  el.addEventListener('animationend', resolve, { once: true });
  setTimeout(resolve, 250);
});

const CH_TABS = [['ringkasan', 'Ringkasan'], ['pipeline', 'Pipeline'], ['pengaturan', 'Pengaturan']];
// Videos opened in a workspace stay as tabs right of Pengaturan until closed (×); kept per workspace in this browser.
const openTabs = {
  key: (slug) => `ai.nimate.tabs.${slug}`,
  get(slug) { try { return JSON.parse(localStorage.getItem(this.key(slug))) || []; } catch { return []; } },
  set(slug, ids) { localStorage.setItem(this.key(slug), JSON.stringify(ids)); },
  add(slug, id) { const ids = this.get(slug); if (!ids.includes(id)) this.set(slug, [...ids, id]); },
  remove(slug, id) { this.set(slug, this.get(slug).filter((x) => x !== id)); },
};

async function pageChannel(slug, tabId, token, vid) {
  const c = channelOf(slug);
  if (!c) throw new Error(`Workspace "${slug}" tidak ditemukan.`);
  const vids = state.videos.filter((v) => v.channel === slug);
  if (tabId === 'v' && vid && vids.some((v) => v.id === vid)) openTabs.add(slug, vid);
  else if (!CH_TABS.some(([k]) => k === tabId)) tabId = 'ringkasan';
  const open = openTabs.get(slug).filter((id) => vids.some((v) => v.id === id));
  openTabs.set(slug, open);
  const [d, v] = await Promise.all([api(`/api/channels/${enc(slug)}`), tabId === 'v' ? api(`/api/videos/${enc(vid)}`) : null]);
  if (token !== renderToken) return;
  const tabs = `<nav class="ws-tabs" aria-label="Bagian workspace">${CH_TABS.map(([k, label]) =>
    `<a href="${channelHref(slug, k)}"${k === tabId ? ' aria-current="page"' : ''}>${esc(label)}</a>`).join('')}
    ${open.map((id) => { const x = vids.find((y) => y.id === id); const cur = tabId === 'v' && id === vid;
      return `<span class="video-tabname"${cur ? ' data-current' : ''}><a href="${videoHref(x)}"${cur ? ' aria-current="page"' : ''}>${x.awaiting ? '<i class="dot" aria-label="menunggu keputusan"></i>' : ''}${esc(x.name)}</a>
        <button type="button" class="tab-close" data-close-tab="${esc(id)}" aria-label="Tutup ${esc(x.name)}" title="Tutup">×</button></span>`; }).join('')}<span class="ws-ink" aria-hidden="true"></span></nav>`;
  const head = pageHead(c.nama, `${esc(c.tema || 'Tanpa tema')} · bahasa <b>${esc(c.bahasa)}</b> · pipeline <b>${esc(c.pipeline)}</b>`, {
    side: '<button type="button" class="btn" data-variant="primary" id="add-script">+ Naskah</button>' });
  const body = {
    ringkasan: () => channelSummary(c, d, vids),
    pipeline: () => channelPipeline(c, d),
    pengaturan: () => channelSettings(d),
    v: () => videoBody(v),
  }[tabId]();
  const tabKey = tabId === 'v' ? vid : tabId;
  const memo = tabMemo.slug === slug ? tabMemo : { slug, ids: open, key: tabKey };
  content.innerHTML = `<div class="content">${head}${tabs}<div class="ws-body${memo.key !== tabKey ? ' ws-body-enter' : ''}">${body}</div>${scriptDialog(c)}</div>`;
  settleTabs(memo, open, tabKey);
  bindRows();
  bindScriptDialog(slug);
  content.querySelectorAll('[data-close-tab]').forEach((b) => {
    b.onclick = async () => {
      const id = b.dataset.closeTab;
      await leave(b.closest('.video-tabname'));
      const rest = open.filter((x) => x !== id);
      openTabs.remove(slug, id);
      if (tabId === 'v' && id === vid) {
        const i = open.indexOf(id);
        const next = rest[Math.min(i, rest.length - 1)];
        location.hash = next ? videoHref({ id: next, channel: slug }) : channelHref(slug, 'ringkasan');
      } else route();
    };
  });
  redraw = () => pageChannel(slug, tabId, renderToken, vid);
  if (tabId === 'v') { bindVideo(v); pollVideo(v, token); return; }
  if (tabId === 'ringkasan') bindSummary(c, vids, token);
  if (tabId === 'pipeline') {
    bindAlurForm($('#ch-alur'), `/api/channels/${enc(slug)}/pipeline`, 'Pipeline workspace disimpan.');
    const sync = $('#sync');
    if (sync) sync.onclick = () => {
      if (confirm('Ganti salinan pipeline workspace ini dengan template terbaru? Salinan sekarang diarsipkan di folder workspace.')) {
        act(async () => { const r = await post(`/api/channels/${enc(slug)}/sync`); toast(`Salinan lama diarsipkan: ${r.arsip}`); });
      }
    };
  }
  if (tabId === 'pengaturan') {
    const form = $('#ch-settings');
    form.onsubmit = (event) => {
      event.preventDefault();
      const data = Object.fromEntries(new FormData(form));
      act(() => post(`/api/channels/${enc(slug)}/settings`, data), 'Pengaturan disimpan.');
    };
    content.querySelectorAll('[data-restore]').forEach((b) => {
      b.onclick = () => act(async () => { const r = await post(`/api/channels/${enc(slug)}/restore`, { folder: b.dataset.restore }); toast(`Dipulihkan ke ${r.path}.`); });
    });
  }
}

// "+ Naskah": a new video with a script typed by hand or written by Claude.
function scriptDialog(c) {
  const ai = (mode) => `data-mode="${mode}"`;
  return modal('new-script-dialog', 'Naskah baru', `<form class="stack" id="new-script">
    <div class="filter-tabs" role="group" aria-label="Cara membuat naskah">
      <button type="button" data-pick="manual" aria-pressed="true">Tulis manual</button><button type="button" data-pick="ai" aria-pressed="false">Buat dengan AI</button></div>
    <input type="hidden" name="mode" value="manual">
    <div><label class="field-label" for="ns-judul">Judul video</label><input id="ns-judul" name="judul" required maxlength="80" placeholder="Pria yang menjual Menara Eiffel"><small class="hint">Jadi nama folder video.</small></div>
    <div ${ai('manual')}><label class="field-label" for="ns-naskah">Naskah</label><textarea id="ns-naskah" name="naskah" rows="10" maxlength="20000" placeholder="Teks yang akan dibacakan…"></textarea></div>
    <div ${ai('ai')} hidden><label class="field-label" for="ns-llm">Model AI</label><select id="ns-llm" name="llm">${(state.options.llm || []).map(([k, n]) => `<option value="${esc(k)}"${k === c.llm ? ' selected' : ''}>${esc(n)}</option>`).join('')}</select>
      <div style="margin-top:12px"><label class="field-label" for="ns-topik">Topik dan catatan (opsional)</label><textarea id="ns-topik" name="topik" rows="4" maxlength="1000" placeholder="Apa yang harus dibahas, sudut pandang, fakta yang wajib masuk…"></textarea>
      <p class="small-muted">Naskah ditulis mengikuti gaya pipeline workspace ini. Claude API dan Gemini API dibayar per pemakaian (kunci di Konfigurasi); Claude CLI, Codex CLI, dan Gemini CLI memakai login di komputer ini. Draf: ${c.drafts}/${c.draftLimit}.</p></div></div>
    <div class="actions"><button class="btn" data-variant="primary" type="submit">Buat naskah</button><button class="btn" type="button" data-close>Batal</button></div></form>`);
}

function bindScriptDialog(slug) {
  const dialog = $('#new-script-dialog');
  const form = $('#new-script');
  const pick = (mode) => {
    form.elements.mode.value = mode;
    form.querySelectorAll('[data-pick]').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.pick === mode)));
    form.querySelectorAll('[data-mode]').forEach((el) => { el.hidden = el.dataset.mode !== mode; });
    form.elements.naskah.required = mode === 'manual';
  };
  form.querySelectorAll('[data-pick]').forEach((b) => { b.onclick = () => pick(b.dataset.pick); });
  pick('manual');
  bindCreate('new-script-dialog', 'add-script', `/api/channels/${enc(slug)}/videos`, (r) => {
    toast(form.elements.mode.value === 'ai' ? 'Claude sedang menulis naskah…' : 'Naskah disimpan.');
    location.hash = videoHref({ id: r.id, channel: slug });
  });
  dialog.addEventListener('close', () => { form.reset(); pick('manual'); });
}

function channelSummary(c, d, vids) {
  const full = c.drafts >= c.draftLimit;
  return `<div class="detail-layout">
    <div class="detail-main">
      ${c.template.baru ? note('Template', `${esc(c.template.judul)} punya versi baru (v${c.template.versi}). <a href="${channelHref(c.slug, 'pipeline')}">Lihat perbedaannya</a>.`) : ''}
      ${full ? note('Batas draf', `${c.drafts} naskah belum diputuskan (batas ${c.draftLimit}). Naskah AI baru ditolak sampai sebagian diputuskan.`) : ''}
      <div id="videos"></div>
    </div>
    <aside class="detail-side">
      <div id="queue"></div>
      ${panel('Alur workspace', `<ol class="flow">
        <li><b>Naskah</b><span>${esc(optionLabel('llm', d.alur.starter.llm))}</span></li>
        <li><b>Produksi</b><span>${esc(optionLabel('suara', d.alur.proses.suara))} · ${esc(optionLabel('visual', d.alur.proses.visual))} · ${esc(optionLabel('render_di', d.alur.proses.render_di))}${d.alur.proses.visual === 'blender' ? ` · agen ${esc(optionLabel('agen', d.alur.proses.agen || 'claude_cli'))}` : ''}</span></li>
        <li><b>Pemeriksaan</b><span>${d.alur.pemeriksaan.durasi_min}–${d.alur.pemeriksaan.durasi_max} dtk${d.alur.pemeriksaan.qa_gerak ? ' + QA gerak' : ''}</span></li>
        <li><b>Gerbang</b><span>${vids[0] ? vids[0].gateList.map((g) => esc(g.name)).join(' → ') : esc(d.alur.gerbang.join(', '))}</span></li></ol>`,
        { action: `<a class="btn" data-size="small" href="${channelHref(c.slug, 'pipeline')}">Edit</a>` })}
    </aside></div>`;
}

// ---------- paged lists on the workspace summary ----------
const PER_PAGE = 5;
const pages = {};            // "<channel>:<list>" -> current page, kept while the app is open

const rowHeights = {};        // "<channel>:<list>" -> tallest row seen, used to keep fixed panels 5 rows high

// Draws one panel with 5 rows at a time; only this panel is redrawn when paging.
// fixed: the panel is always 5 rows high (empty rows fill the rest), so the page does not jump while paging.
function pagedPanel(box, key, title, items, render, emptyText, { fixed = false } = {}) {
  const last = Math.max(0, Math.ceil(items.length / PER_PAGE) - 1);
  const page = Math.min(pages[key] || 0, last);
  pages[key] = page;
  const from = page * PER_PAGE;
  const pager = items.length > PER_PAGE || fixed ? `<nav class="pager" aria-label="Halaman ${esc(title)}">
      <span>${items.length ? `${from + 1}–${Math.min(from + PER_PAGE, items.length)} dari ${items.length}` : '0 dari 0'}</span>
      <button type="button" class="btn" data-size="small" data-step="-1"${page === 0 ? ' disabled' : ''}>← Sebelumnya</button>
      <button type="button" class="btn" data-size="small" data-step="1"${page === last ? ' disabled' : ''}>Berikutnya →</button></nav>` : '';
  const part = items.slice(from, from + PER_PAGE);
  box.innerHTML = panel(`${title} · ${items.length}`, (items.length ? render(part) : empty(emptyText)) + pager, { flush: true, cls: fixed ? 'fixed-rows' : '' });
  if (fixed) fillRows(box, key, part.length);
  box.querySelectorAll('[data-step]').forEach((button) => {
    button.onclick = () => {
      const step = Number(button.dataset.step);
      pages[key] = page + step;
      pagedPanel(box, key, title, items, render, emptyText, { fixed });
      const next = $(`[data-step="${step}"]:not(:disabled)`, box) || $('[data-step]:not(:disabled)', box);
      if (next) next.focus();
    };
  });
  bindRows();
}

// Pads a table to 5 rows with empty rows as tall as its tallest real row; an empty list gets the same height.
function fillRows(box, key, count) {
  const rows = [...box.querySelectorAll('tbody tr')];
  const tallest = Math.max(0, ...rows.map((r) => r.getBoundingClientRect().height));
  const h = rowHeights[key] = Math.max(tallest, rowHeights[key] || 0, 56);
  const tbody = $('tbody', box);
  if (tbody) {
    const cols = $('thead tr', box).children.length;
    for (let i = count; i < PER_PAGE; i++) tbody.insertAdjacentHTML('beforeend', `<tr class="filler" aria-hidden="true" style="height:${h}px"><td colspan="${cols}"></td></tr>`);
  } else {
    const msg = $('.empty', box);
    const head = 36;          // the table header the empty list does not have
    if (msg) msg.style.minHeight = `${head + PER_PAGE * h}px`;
  }
}

// Narrower than the full video table, so it fits beside the right sidebar.
const compactVideos = (list) => table(['Video', 'Progres', 'Gerbang', 'Berikutnya'], list.map((v) => `<tr data-href="${videoHref(v)}">
  ${td('Video', `<a class="row-title" href="${videoHref(v)}">${esc(v.name)}</a><small>${esc(series(v))}${v.duration ? ` · ${seconds(v.duration)}` : ''}</small>`)}
  ${td('Progres', `<span class="num">${v.done}/${v.stages.length}</span>${meter(ratio(v))}`)}
  ${td('Gerbang', `${gateState(v)}${v.can.qa && v.qa ? `<small>QA ${v.qa.current ? (v.qa.passed ? 'pass' : 'fail') : 'usang'}</small>` : ''}`)}
  ${td('Berikutnya', esc(v.next))}</tr>`).join(''));

function bindSummary(c, vids, token) {
  const none = 'Tidak ada yang cocok dengan pencarian.';
  pagedPanel($('#queue'), `${c.slug}:queue`, 'Menunggu keputusan', waiting(vids).filter(matches),
    (part) => `<ul class="line-list">${part.map((v) => { const n = waitingGate(v); return `<li data-href="${videoHref(v)}"><div><a href="${videoHref(v)}">${esc(v.name)}</a>
      <small>${esc(gateTitle(v, n))}</small></div>${badge(...GATE_BADGE[v.gates[n]])}</li>`; }).join('')}</ul>`, query ? none : 'Tidak ada yang menunggu keputusan.');
  pagedPanel($('#videos'), `${c.slug}:videos`, 'Video', vids.filter(matches), compactVideos, query ? none : `Belum ada video di ${c.folder}/.`, { fixed: true });
}

function channelPipeline(c, d) {
  const t = d.template;
  const diffTable = d.diff.length ? table(['Bagian', 'Workspace', 'Template'], d.diff.map((x) => `<tr>${td('Bagian', `<code>${esc(x.key)}</code>`)}${td('Workspace', esc(JSON.stringify(x.old)))}${td('Template', esc(JSON.stringify(x.new)))}</tr>`).join('')) : empty('Sama dengan template.');
  return `<div class="detail-layout">
    <div class="detail-main">${panel('Alur dan gaya workspace', alurForm(d, { id: 'ch-alur', submit: 'Simpan untuk workspace ini' }))}</div>
    <aside class="detail-side">
      ${note('Salinan', `Perubahan di sini hanya untuk workspace ini. Template <a href="${pipelineHref(t.nama || '')}">${esc(t.judul || '—')}</a> tidak ikut berubah.`, 'info')}
      ${panel('Asal', `<ul class="kv"><li><span>Template</span><b>${esc(t.judul || 'hilang')}</b></li><li><span>Salinan dari</span><b>v${d.asal.versi}</b></li>
        <li><span>Template sekarang</span><b>${t.ada ? `v${t.versi}` : '—'}</b></li><li><span>Dikustom</span><b>${d.asal.dikustom ? 'ya' : 'tidak'}</b></li></ul>
        ${t.baru ? `<div style="margin-top:12px">${note('Versi baru', 'Template sudah berubah sejak disalin.')}</div>` : ''}`,
        { action: t.ada ? `<button type="button" class="btn" data-size="small" id="sync">${t.baru ? 'Perbarui dari template' : 'Samakan dengan template'}</button>` : '' })}
      ${panel('Beda dengan template', diffTable, { flush: true })}
    </aside></div>`;
}

function channelSettings(d) {
  const c = d.cfg;
  const field = (label, name, html, cls = '') => `<div class="${cls}"><label class="field-label" for="cs-${name}">${label}</label>${html}</div>`;
  const num = (name, min, max) => `<input type="number" id="cs-${name}" name="${name}" value="${esc(c[name])}" min="${min}" max="${max}" required>`;
  return panel('Pengaturan workspace', `<form class="stack" id="ch-settings"><div class="form-grid">
    ${field('Nama', 'nama', `<input id="cs-nama" name="nama" value="${esc(c.nama)}" maxlength="60" required>`)}
    ${field('Bahasa', 'bahasa', `<input id="cs-bahasa" name="bahasa" value="${esc(c.bahasa)}" required pattern="[a-z]{2,3}(-[a-z]{2})?">`)}
    ${field('Tema', 'tema', `<input id="cs-tema" name="tema" value="${esc(c.tema)}" maxlength="200">`, 'span-2')}
    ${field('Batas draf naskah', 'batas_draf', `${num('batas_draf', 1, 50)}<small class="hint">+ Naskah (AI) ditolak selama sebanyak ini naskah belum diputuskan.</small>`)}
    ${field('Folder video', 'folder', `<input id="cs-folder" value="${esc(c.folder_video || `channels/${c.slug}/videos`)}" disabled>`)}
    </div><div class="actions"><button class="btn" data-variant="primary" type="submit">Simpan</button></div></form>`)
    + panel(`Arsip video · ${d.archived.length}`, d.archived.length ? `<ul class="line-list">${d.archived.map((a) => `<li><div><b>${esc(a.path)}</b>
        <small>diarsipkan ${when(a.time)} · <code>archives/dashboard-dihapus/${esc(c.slug)}/${esc(a.folder)}</code></small></div>
        <button type="button" class="btn" data-size="small" data-restore="${esc(a.folder)}" ${a.free ? '' : 'disabled title="Sudah ada video di path ini"'}>Pulihkan</button></li>`).join('')}</ul>`
      : empty('Belum ada video yang diarsipkan.'), { flush: Boolean(d.archived.length) });
}

// ---------- konfigurasi ----------
const HEALTH_BADGE = (ok) => ok === true ? badge('Siap', 'success') : ok === false ? badge('Bermasalah', 'error') : badge('Perlu dicek', 'warn');
function healthPanel(checks) {
  const bad = checks.filter((c) => c.ok === false).length;
  const warn = checks.filter((c) => c.ok == null).length;
  const groups = [...new Set(checks.map((c) => c.group))];
  return panel(`Cek sistem · ${bad ? `${bad} bermasalah` : warn ? `${warn} perlu dicek` : 'semua siap'}`, groups.map((g) => `<p class="palette-group-title">${esc(g)}</p>
    <ul class="line-list">${checks.filter((c) => c.group === g).map((c) => `<li><div><b>${esc(c.name)}</b><small>${esc(c.detail)}</small></div>${HEALTH_BADGE(c.ok)}</li>`).join('')}</ul>`).join(''),
  { action: '<button type="button" class="btn" data-size="small" id="health-recheck">Cek ulang</button>', cls: 'health', flush: true });
}

async function pageConfig(token) {
  const [cfg, checks] = await Promise.all([api('/api/config'), api('/api/health')]);
  if (token !== renderToken) return;
  const { state: p, themes, fonts, sizes } = prefs;
  const check = (on) => `<span class="state" aria-hidden="true">${on ? '✓' : ''}</span>`;
  const themeButton = (t) => `<button type="button" class="choice" data-set="theme" data-value="${t.id}" aria-pressed="${p.theme === t.id}">
    <span class="swatches" aria-hidden="true"><i style="background:${t.colors[6]}"></i><i style="background:${t.colors[7]}"></i><i style="background:${t.colors[8]}"></i></span>${esc(t.name)}<span class="sample"></span>${check(p.theme === t.id)}</button>`;
  content.innerHTML = `<div class="content">${pageHead('Konfigurasi', '')}
    ${note('Tanpa login', `Dashboard hanya terbuka dari komputer ini. Kunci disimpan di <code>${esc(cfg.keysFile)}</code> (hanya akunmu yang bisa membaca), di luar folder proyek, dan tidak pernah dikirim balik ke browser atau ditulis ke log.`)}
    ${healthPanel(checks)}
    ${panel('Render GPU teman', `<form class="stack" id="gpu-form" autocomplete="off">
        <p class="muted">Render <code>.blend</code> di laptop teman lewat Tailscale. Teman menyetujui tiap kiriman; hasilnya diunduh ke folder video.</p>
        <div class="two-col">
          <div><label class="field-label" for="gpu-url">Alamat layanan</label><input id="gpu-url" name="url" type="url" required value="${esc(cfg.gpu.url)}" placeholder="http://100.x.y.z:8765"></div>
          <div><label class="field-label" for="gpu-key">Kunci akses ${cfg.gpu.keySet ? badge('Terisi', 'success') : badge('Belum')}</label>
            <input id="gpu-key" name="key" type="password" autocomplete="new-password" spellcheck="false" placeholder="${cfg.gpu.keySet ? 'Kosongkan untuk memakai kunci yang sudah terisi' : 'Tempel kunci dari teman'}"></div>
        </div>
        <div class="actions"><button type="submit" class="btn" data-size="small" data-variant="primary">Simpan</button>
          <button type="button" class="btn" data-size="small" id="gpu-check" ${cfg.gpu.keySet ? '' : 'disabled'}>Cek koneksi</button>
          <button type="button" class="btn" data-size="small" data-variant="danger" id="gpu-clear" ${cfg.gpu.keySet ? '' : 'disabled'}>Hapus kunci</button></div>
        <div id="gpu-result"></div>
</form>`)}
      ${panel('Kunci API', `<div class="stack">${cfg.keys.map((k) => `<form class="key-row" data-key="${esc(k.env)}" autocomplete="off">
          <div class="key-head"><b>${esc(k.name)}</b><small><code>${esc(k.env)}</code></small>${k.set ? badge(k.source === 'web' ? 'Tersimpan' : 'Dari environment', 'success') : badge('Belum')}</div>
          <div class="actions"><input type="password" name="value" autocomplete="new-password" spellcheck="false" aria-label="Kunci ${esc(k.name)}" placeholder="${k.set ? 'Isi untuk mengganti' : 'Tempel kunci'}">
            <button type="submit" class="btn" data-size="small" data-variant="primary">Simpan</button>
            ${k.source === 'web' ? '<button type="button" class="btn" data-size="small" data-variant="danger" data-clear>Hapus</button>' : ''}</div></form>`).join('')}
        <p class="small-muted">Dipakai untuk + Naskah (AI). Kunci di sini menang atas environment variable bernama sama.</p></div>`)}
    <section class="panel configuration-panel"><h2>Palet warna</h2><p>Tersimpan di browser ini.</p>
      <p class="palette-group-title">Gelap</p><div class="choice-grid">${themes.filter((t) => t.mode === 'dark').map(themeButton).join('')}</div>
      <p class="palette-group-title light-group">Terang</p><div class="choice-grid">${themes.filter((t) => t.mode === 'light').map(themeButton).join('')}</div></section>
    <section class="panel configuration-panel"><h2>Jenis huruf</h2><div class="choice-grid">${fonts.map(([id, name]) =>
      `<button type="button" class="choice" data-set="font" data-font="${id}" data-value="${id}" aria-pressed="${p.font === id}">${check(p.font === id)}${esc(name)}<span class="sample">Aa 0123</span></button>`).join('')}</div></section>
    <section class="panel configuration-panel"><h2>Ukuran huruf</h2><div class="choice-grid">${sizes.map((s) =>
      `<button type="button" class="choice" data-set="size" data-value="${s}" aria-pressed="${p.size === s}">${check(p.size === s)}${s}%<span class="sample">${s === '100' ? 'bawaan' : ''}</span></button>`).join('')}</div></section>
  </div>`;
  $('#health-recheck').onclick = () => route();
  content.querySelectorAll('form.key-row').forEach((form) => {
    const env = form.dataset.key;
    form.onsubmit = (event) => {
      event.preventDefault();
      const value = form.elements.value.value.trim();
      form.elements.value.value = '';
      if (!value) { toast('Tempel kuncinya dulu.', 'error'); return; }
      act(() => post('/api/keys', { env, value }), 'Kunci disimpan.');
    };
    const clear = $('[data-clear]', form);
    if (clear) clear.onclick = () => {
      if (confirm(`Hapus kunci ${env} yang tersimpan di komputer ini?`)) act(() => post('/api/keys', { env, clear: true }), 'Kunci dihapus.');
    };
  });
  const gpuForm = $('#gpu-form');
  gpuForm.onsubmit = (event) => {
    event.preventDefault();
    const body = { url: gpuForm.elements.url.value };
    if (gpuForm.elements.key.value.trim()) body.key = gpuForm.elements.key.value;
    gpuForm.elements.key.value = '';
    act(() => post('/api/gpu/config', body), 'Pengaturan GPU teman disimpan.');
  };
  $('#gpu-clear').onclick = () => act(() => post('/api/gpu/config', { clearKey: true }), 'Kunci GPU teman dihapus dari memori.');
  $('#gpu-check').onclick = async () => {
    const box = $('#gpu-result');
    box.innerHTML = '<p class="small-muted">Menghubungi layanan…</p>';
    try {
      const { status } = await post('/api/gpu/status');
      box.innerHTML = note('Tersambung', `Kunci diterima. ${gpuJobText(status.job)} · batas VRAM ${esc(status.vram_limit_mib ?? '—')} MiB.`, 'info');
    } catch (e) { box.innerHTML = note('Gagal', esc(e.message), 'alert'); }
  };
  content.querySelectorAll('[data-set]').forEach((button) => {
    button.onclick = async () => {
      prefs.set(button.dataset.set, button.dataset.value);
      await pageConfig(renderToken);
      $(`[data-set="${button.dataset.set}"][data-value="${button.dataset.value}"]`, content).focus();
    };
  });
}

// ---------- video detail ----------
// Gerbang Video Preview of a Blender pipeline: what the automatic chain (agent → .blend → GPU teman → preview) is doing.
function previewChain(v) {
  const job = v.job && v.job.kind === 'blend' ? v.job : null;
  const retry = (label) => `<div class="actions"><button type="button" class="btn" data-size="small" data-variant="primary" data-blend-retry>${label}</button></div>`;
  if (job && job.status === 'running') return '<p class="gate-meta">Preview otomatis berjalan: agen membuat .blend, lalu GPU teman merender. Progres di Log proses.</p>';
  if (v.job && v.job.status === 'running') return '<p class="gate-meta">Menunggu proses lain selesai.</p>';
  if (job && job.status === 'failed') return `<p class="gate-meta">Gagal: ${esc(job.log.trim().split('\n').pop())}</p>${retry('Ulangi')}`;
  const scene = (v.blends || []).some((b) => b.file === 'blender/scene.blend');
  return `<p class="gate-meta">${scene ? '.blend sudah ada, preview belum dirender.' : 'Preview otomatis belum berjalan.'}</p>${retry(scene ? 'Kirim ke GPU teman' : 'Mulai')}`;
}

function gateBlock(v, n, i) {
  const g = v.gateDetail[n];
  const [text, tone] = GATE_BADGE[g.status];
  const needs = { 1: 'script.txt belum ada.', 2: 'Preview seluruh video belum ada.', 3: 'Belum ada mp4 di folder rendered/.' };
  const record = g.record ? `<p class="gate-meta">${g.record.decision === 'approved' ? 'Disetujui' : 'Ditolak'} ${when(g.record.time)}${g.record.note ? ` · “${esc(g.record.note)}”` : ''}</p>` : '';
  const stale = g.status === 'stale' ? note('Berubah', 'Berkas atau gerbang sebelumnya berubah setelah keputusan ini. Periksa lagi.') : '';
  const diff = n === '1' && v.scriptDiff ? `<details class="more" data-key="diff" open><summary>Perubahan sejak disetujui</summary><pre class="diff">${v.scriptDiff.split('\n').filter((l) => !/^(---|\+\+\+|@@)/.test(l)).map((l) => `<span class="${l[0] === '+' ? 'add' : l[0] === '-' ? 'del' : ''}">${esc(l)}</span>`).join('\n')}</pre></details>` : '';
  const past = v.history.filter((h) => h.gate === n).reverse();
  const history = past.length > 1 ? `<details class="more" data-key="h${n}"><summary>Riwayat · ${past.length}</summary><ul class="plain history">${past.map((h) =>
    `<li>${{ approved: 'Disetujui', rejected: 'Ditolak', edited: 'Naskah diedit' }[h.decision] || esc(h.decision)} <span class="small-muted">${when(h.time)}</span>${h.decision === 'rejected' && h.note ? ` · “${esc(h.note)}”` : ''}</li>`).join('')}</ul></details>` : '';
  const missing = v.gateList.slice(0, i).find((x) => v.gates[x.id] !== 'approved');
  if (missing) {
    return `<div class="gate locked"><div class="gate-title">${esc(gateTitle(v, n))} ${badge('Terkunci')}</div>
      <p class="gate-meta">Terbuka setelah ${esc(gateTitle(v, missing.id))} disetujui.</p></div>`;
  }
  if (!g.ready && g.status !== 'approved') {
    return `<div class="gate locked"><div class="gate-title">${esc(gateTitle(v, n))} ${badge('Terkunci')}</div>
      <p class="gate-meta">${n === '2' ? 'Terbuka setelah video preview ada.' : needs[n]}</p>${n === '2' && v.can.agent ? previewChain(v) : ''}</div>`;
  }
  const open = g.ready && g.status !== 'approved';
  const blockers = g.blockers;
  const [lo, hi] = v.limits;
  const outside = v.readSeconds && hi && (v.readSeconds > hi || v.readSeconds < lo);
  const sim = v.similar;
  const checks = n !== '1' || !g.ready ? '' : `${outside ? note('Panjang', `Perkiraan ${v.readSeconds} dtk dibaca (${v.words} kata), di luar batas pipeline ${lo}–${hi} dtk.`)
      : v.readSeconds ? `<p class="gate-meta">Perkiraan ${v.readSeconds} dtk dibaca${hi ? ` · batas ${lo}–${hi} dtk` : ''}.</p>` : ''}
    ${!sim ? '' : sim.warn ? note('Mirip video lain', `<a href="${videoHref(sim)}">${esc(sim.name)}</a>: ${Math.round(sim.score * 100)}% frasa sama${sim.hook >= 0.8 ? ', kalimat pembuka hampir sama' : ''}. Pastikan ini bukan pengulangan.`)
      : `<p class="gate-meta">Naskah paling mirip: <a href="${videoHref(sim)}">${esc(sim.name)}</a> · ${Math.round(sim.score * 100)}% frasa sama.</p>`}`;
  const body = !g.ready ? `<p class="gate-meta">${needs[n]}</p>` : `${checks}<form class="stack" data-gate="${n}">
      <fieldset class="checklist">${v.checklists[n].map((c, j) => `<label><input type="checkbox" value="${j}" ${g.status === 'approved' ? 'checked disabled' : ''}>${esc(c)}</label>`).join('')}</fieldset>
      ${blockers.length ? note('Belum bisa disetujui', `${esc(blockers.join(', '))}.`) : ''}
      <div class="actions"><button type="submit" class="btn" data-variant="primary" data-decision="approved" disabled data-blocked="${blockers.length || g.status === 'approved' ? 1 : ''}">Setujui</button>
      <button type="button" class="btn" data-variant="danger" data-reject="${n}">Tolak</button></div></form>`;
  return `<details class="gate" data-key="g${n}" ${open ? 'open' : ''}><summary>${esc(gateTitle(v, n))} ${badge(text, tone)}</summary><div class="stack">${stale}${diff}${record}${body}${history}</div></details>`;
}

const GPU_STATE = { uploading: 'sedang diunggah', waiting: 'menunggu teman menekan Setujui render', rendering: 'sedang dirender', done: 'selesai, siap diunduh', failed: 'gagal' };
const gpuJobText = (job) => job ? `Pekerjaan terakhir: ${esc(GPU_STATE[job.state] || job.state)}${job.state === 'rendering' && job.frame_count ? ` · ${esc(job.phase || 'rendering')} ${esc(job.completed_frames ?? 0)}/${esc(job.frame_count)} frame` : ''}${job.message ? ` (${esc(job.message)})` : ''}` : 'Tidak ada pekerjaan';

function gpuPanel(v) {
  const sent = v.gpuJob;
  const options = v.blends.map((b) => `<option value="${esc(b.file)}"${sent && sent.file === b.file ? ' selected' : ''}>${esc(b.file)} · ${size(b.size)}</option>`).join('');
  const list = v.gpuRenders.length ? `<ul class="line-list">${v.gpuRenders.map((p) => `<li><div><a href="${fileUrl(v.id, p.file)}" target="_blank" rel="noopener">${esc(p.name)}</a><small>${size(p.size)} · ${when(p.time)}</small></div><a class="btn" data-size="small" href="${fileUrl(v.id, p.file, true)}" aria-label="Unduh ${esc(p.name)}">Unduh</a></li>`).join('')}</ul>` : '';
  return panel('Render GPU teman', `<div class="stack">
    ${v.blends.length ? `<form class="stack" id="gpu-send">
      <div><label class="field-label" for="gpu-file">File .blend (Pack Resources, Compress mati, ≤256 MiB)</label><select id="gpu-file" name="file">${options}</select></div>
      <div><label class="field-label" for="gpu-mode">Hasil</label><select id="gpu-mode" name="mode"><option value="animation"${sent && sent.mode !== 'animation' ? '' : ' selected'}>MP4 — animasi</option><option value="png"${sent && sent.mode !== 'animation' ? ' selected' : ''}>PNG — satu frame</option></select></div>
      <div><label class="field-label" for="gpu-frame">Frame awal</label><input id="gpu-frame" name="frame" type="number" min="0" max="1048574" value="${sent ? sent.frame : 1}" required></div>
      <div data-anim><label class="field-label" for="gpu-end">Frame akhir (maks. 1000 frame)</label><input id="gpu-end" name="end" type="number" min="0" max="1048574" value="${sent && sent.mode === 'animation' ? sent.end : 24}"></div>
      <div data-anim><label class="field-label" for="gpu-fps">FPS</label><input id="gpu-fps" name="fps" type="number" min="1" max="60" value="${sent && sent.fps || 24}"></div>
      <div class="actions"><button type="submit" class="btn" data-size="small" data-variant="primary">Kirim ke GPU teman</button>
        <button type="button" class="btn" data-size="small" id="gpu-status">Cek status</button>
        <button type="button" class="btn" data-size="small" id="gpu-get" ${sent ? '' : 'disabled'}>Unduh hasil</button></div></form>`
      : `<p class="muted">Belum ada file <code>.blend</code> di folder video ini. Simpan salinan scene (Pack Resources, Compress mati) di sini, lalu muat ulang.</p>`}
    ${sent ? `<p class="small-muted">Terakhir dikirim: ${esc(sent.file)} · frame ${sent.frame}${sent.mode === 'animation' ? `–${sent.end} @ ${sent.fps} FPS` : ''} · ${when(sent.time)}${sent.downloaded ? ' · sudah diunduh' : ''}</p>` : ''}
    <div id="gpu-live"></div>
    <p class="small-muted">Dirender Cycles/OptiX di laptop teman setelah ia menyetujui: PNG satu frame, atau MP4 tanpa audio. Animasi harus tersimpan sebagai keyframe di file .blend. Kunci diatur di <a href="#/konfigurasi">Konfigurasi</a>.</p></div>${list}`);
}

function bindGpu(v, base) {
  const form = $('#gpu-send');
  if (!form) return;
  form.onsubmit = (event) => {
    event.preventDefault();
    const file = form.elements.file.value;
    if (!confirm(`Kirim ${file} ke laptop teman?\n\nIsi project dan aset di file ini akan tersimpan di laptop teman dan tidak dihapus otomatis.`)) return;
    toast(`Mengunggah ${file}…`);
    const f = form.elements;
    act(() => post(`${base}/gpu-upload`, { file, mode: f.mode.value, frame: Number(f.frame.value), end: Number(f.end.value), fps: Number(f.fps.value) }), 'Terkirim. Minta teman menekan Setujui render, lalu klik Cek status.');
  };
  const showAnim = () => form.querySelectorAll('[data-anim]').forEach((el) => { el.hidden = form.elements.mode.value !== 'animation'; });
  form.elements.mode.onchange = showAnim;
  showAnim();
  $('#gpu-status').onclick = async () => {
    const box = $('#gpu-live');
    box.innerHTML = '<p class="small-muted">Mengecek…</p>';
    try {
      const { status } = await post('/api/gpu/status');
      box.innerHTML = note('Status', gpuJobText(status.job), status.job && status.job.state === 'failed' ? 'alert' : 'info');
    } catch (e) { box.innerHTML = note('Gagal', esc(e.message), 'alert'); }
  };
  $('#gpu-get').onclick = () => act(() => post(`${base}/gpu-download`), 'Hasil tersimpan di gpu_renders/.');
}

function jobNote(v) {
  if (!v.job) return '';
  const name = jobName(v.job);
  if (v.job.status === 'running') return `<div class="info" role="status"><span class="note-label">Berjalan</span>${name} sedang berjalan · log di bawah Gerbang.
    <div class="actions" style="margin-top:10px"><button type="button" class="btn" data-size="small" data-variant="danger" id="cancel-job"${v.job.cancel ? ' disabled' : ''}>${v.job.cancel ? 'Membatalkan…' : 'Batalkan'}</button></div></div>`;
  if (v.job.status === 'failed') return `<div class="alert" role="alert"><span class="note-label">${name} gagal</span>${esc(v.job.log.trim().split('\n').pop())} Rincian di Log proses.
    ${v.job.kind === 'blend' ? '<div class="actions" style="margin-top:10px"><button type="button" class="btn" data-size="small" data-blend-retry>Ulangi</button></div>' : ''}</div>`;
  return '';
}

function stagePanel(v) {
  return panel('Tahap produksi', `<ol class="stage-list">${v.stages.map((s, i) => {
    const st = s.done ? 'done' : i === v.stage ? (v.awaiting ? 'wait' : 'current') : 'todo';
    const mark = { done: '✓', current: '▸', wait: '!', todo: '·' }[st];
    return `<li data-state="${st}"${i === v.stage ? ' aria-current="step"' : ''}><span class="mark" aria-hidden="true">${mark}</span><span>${esc(s.label)}</span><span class="idx">${String(i + 1).padStart(2, '0')}</span></li>`;
  }).join('')}</ol>`, { flush: true, action: `<span class="small-muted">${v.done}/${v.stages.length}</span>` });
}

let textTab = 'naskah';     // which text is shown beside the video, kept across redraws

// The Preview panel follows the gate being worked on: script only, then video with the script beside it.
function previewPanel(v) {
  const gate = (v.gateList.find((g) => v.gates[g.id] !== 'approved') || v.gateList[v.gateList.length - 1]).id;
  const tabs = [['naskah', 'Naskah'], ['fakta', 'Sumber fakta']];
  const busy = v.job && v.job.status === 'running';
  const edited = v.edited ? ` <span class="edited" title="Diedit manual ${when(v.edited)}">(edited)</span>` : '';
  const script = `<div class="preview-script">
    <div class="preview-bar"><div class="filter-tabs preview-tabs" role="group" aria-label="Isi teks">${tabs.map(([k, label]) => `<button type="button" data-text="${k}" aria-pressed="${k === textTab}">${label}${k === 'naskah' ? edited : ''}</button>`).join('')}</div>
      ${v.script && !busy ? `<button type="button" class="btn" data-size="small" id="edit-script"${textTab === 'naskah' ? '' : ' hidden'}>Edit</button>` : ''}</div>
    <div class="preview-text" data-pane="naskah"${textTab === 'naskah' ? '' : ' hidden'}>${v.script ? `<div class="script">${esc(v.script.trim())}</div>` : v.aiRequest && !busy ? `<form class="stack retry-form" id="retry-script">
      ${empty('Naskah AI belum jadi. Lihat Log proses untuk penyebabnya.')}
      <div class="actions"><select name="llm" aria-label="Model AI">${(state.options.llm || []).map(([k, n]) => `<option value="${esc(k)}"${k === v.aiRequest.llm ? ' selected' : ''}>${esc(n)}</option>`).join('')}</select>
      <button type="submit" class="btn" data-variant="primary">Coba lagi</button></div></form>` : empty(busy ? 'Naskah sedang ditulis…' : 'Belum ada naskah.')}</div>
    <div class="preview-text" data-pane="fakta"${textTab === 'fakta' ? '' : ' hidden'}>${v.facts ? `<div class="script">${esc(v.facts.trim())}</div>` : empty('Belum ada sumber fakta (facts.md).')}</div></div>`;
  let file = null;
  let missing = '';
  if (gate === '2') { file = v.preview; missing = 'Belum ada preview video.'; }
  if (gate === '3') { file = v.final; missing = 'Belum ada mp4 di folder rendered/.'; }
  const label = file ? `${gate === '2' && !v.previewFull ? 'Sebagian · ' : ''}${file}` : '';
  const body = gate === '1' ? `<div class="preview-body preview-solo">${script}</div>`
    : `<div class="preview-body preview-split"><div class="video-frame">${file ? `<video controls preload="metadata" src="${fileUrl(v.id, file)}"></video>` : empty(missing)}</div>${script}</div>`;
  return `<section class="panel"><div class="panel-head"><h2>Preview</h2><span class="small-muted">${esc(label)}</span></div>${body}</section>`;
}

// The body of a video tab inside its workspace.
function videoBody(v) {
  const busy = v.job && v.job.status === 'running';
  return `<div class="video-tab">
    ${videoHead(v.name, `${esc(series(v))} · ${v.duration ? `${seconds(v.duration)} · ` : v.readSeconds ? `≈${v.readSeconds} dtk dibaca · ` : ''}${v.words} kata · berikutnya: <b>${esc(v.next)}</b>`, {
      side: `<div class="actions"><button type="button" class="btn" id="open-folder" title="${esc(v.path)}">Buka folder</button><button type="button" class="btn" id="copy-path" title="${esc(v.path)}">Salin path</button>
        <button type="button" class="btn" id="reload">Muat ulang</button>${v.canDelete ? '<button type="button" class="btn" data-variant="danger" id="delete-draft">Arsipkan</button>' : ''}</div>` })}
    ${v.duration && v.limits[1] && (v.duration > v.limits[1] || v.duration < v.limits[0]) ? note('Durasi', `${seconds(v.duration)}, di luar batas pipeline ${v.limits[0]}–${v.limits[1]} dtk.`) : ''}
    <div class="detail-layout">
      <div class="detail-main">
        ${previewPanel(v)}
        ${panel('Gerbang', v.gateList.map((g, i) => gateBlock(v, g.id, i)).join(''), { flush: true })}
        ${logPanel(v)}
      </div>
      <aside class="detail-side">
        ${jobNote(v)}
        ${stagePanel(v)}
        ${!v.can.qa ? '' : panel('QA gerak', v.qa ? `<div class="stack"><p>${v.qa.current ? badge(v.qa.passed ? 'Lolos' : 'Gagal', v.qa.passed ? 'success' : 'error') : badge('Usang: preview berubah', 'warn')} <span class="small-muted">${when(v.qa.time)}</span></p>
            <details class="more" data-key="qa"><summary>Rincian</summary><pre>${esc(v.qa.report)}</pre></details></div>` : `<p class="muted">${v.previewFull ? 'Belum dijalankan.' : 'Butuh preview seluruh video.'}</p>`,
          { action: `<button type="button" class="btn" data-size="small" id="qa" ${busy || !v.previewFull ? 'disabled' : ''}>Jalankan QA</button>` })}
        ${v.can.gpu ? gpuPanel(v) : ''}
      </aside>
    </div>
    ${modal('reject-dialog', 'Tolak', `<form class="stack" id="reject-form"><div><label class="field-label" for="reject-note">Alasan penolakan</label><textarea id="reject-note" rows="4" required maxlength="2000"></textarea></div>
      <div class="actions"><button type="submit" class="btn" data-variant="danger">Tolak</button><button type="button" class="btn" data-close>Batal</button></div></form>`)}
  </div>`;
}

function bindVideo(v) {
  const base = `/api/videos/${enc(v.id)}`;
  $('#reload').onclick = () => route();
  $('#open-folder').onclick = () => act(() => post(`${base}/open-folder`), 'Folder dibuka di pengelola berkas.');
  $('#copy-path').onclick = () => navigator.clipboard.writeText(v.path).then(() => toast('Path disalin.'), () => toast(v.path));
  const del = $('#delete-draft');
  if (del) del.onclick = () => deleteDraft(v.id, v.name, channelHref(v.channel));
  if (v.can.qa) $('#qa').onclick = () => act(() => post(`${base}/qa`));
  content.querySelectorAll('form[data-gate]').forEach((form) => {
    const approve = $('[data-decision="approved"]', form);
    const boxes = [...form.querySelectorAll('input[type="checkbox"]')];
    form.onchange = () => { approve.disabled = Boolean(approve.dataset.blocked) || !boxes.every((b) => b.checked); };
    form.onsubmit = (event) => {
      event.preventDefault();
      if ($('#script-form')) { toast('Simpan atau batalkan edit naskah dulu.', 'error'); return; }
      const n = form.dataset.gate;
      act(() => post(`${base}/gate`, { gate: n, decision: 'approved', mark: v.gateDetail[n].mark, checked: boxes.filter((b) => b.checked).map((b) => Number(b.value)) }),
        `${gateTitle(v, n)}: disetujui.`);
    };
  });
  bindReject(v, base);
  if (v.can.gpu) bindGpu(v, base);
  content.querySelectorAll('[data-blend-retry]').forEach((b) => {
    b.onclick = () => act(() => post(`${base}/blend-agent`, {}), 'Preview otomatis dimulai lagi.');
  });
  content.querySelectorAll('[data-text]').forEach((button) => {
    button.onclick = () => {
      textTab = button.dataset.text;
      content.querySelectorAll('[data-text]').forEach((b) => b.setAttribute('aria-pressed', String(b === button)));
      content.querySelectorAll('[data-pane]').forEach((pane) => { pane.hidden = pane.dataset.pane !== textTab; });
      if ($('#edit-script')) $('#edit-script').hidden = textTab !== 'naskah';
    };
  });
  bindEditor(v, base);
  const cancel = $('#cancel-job');
  if (cancel) cancel.onclick = () => {
    if (confirm(`Batalkan ${jobName(v.job)}? Prosesnya dihentikan; log tetap disimpan.`)) act(() => post(`${base}/cancel`), 'Proses dibatalkan.');
  };
  const retry = $('#retry-script');
  if (retry) retry.onsubmit = (event) => {
    event.preventDefault();
    act(() => post(`${base}/retry`, { llm: retry.elements.llm.value }), 'Naskah AI dimulai lagi.');
  };
  content.querySelectorAll('pre.log').forEach((pre) => { pre.scrollTop = pre.scrollHeight; });
  content.querySelectorAll('details[data-key^="log-"]').forEach((d) => {
    d.ontoggle = () => { const pre = $('pre', d); pre.scrollTop = pre.scrollHeight; };
  });
}

// "Edit" swaps the script for a text box inside the same panel; "Batal" puts the text back.
function bindEditor(v, base) {
  const button = $('#edit-script');
  if (!button) return;
  button.onclick = () => {
    const pane = $('[data-pane="naskah"]', content);
    const before = pane.innerHTML;
    button.disabled = true;
    pane.classList.add('editing');
    pane.innerHTML = `<form class="script-edit" id="script-form">
      <textarea aria-label="Naskah" maxlength="20000" required>${esc(v.script.trim())}</textarea>
      ${v.gates['1'] === 'approved' ? '<p class="small-muted">Menyimpan perubahan membatalkan persetujuan Gerbang Naskah; periksa dan setujui lagi.</p>' : ''}
      <div class="actions"><button type="submit" class="btn" data-size="small" data-variant="primary">Simpan</button><button type="button" class="btn" data-size="small" data-cancel>Batal</button></div></form>`;
    const form = $('#script-form');
    const text = $('textarea', form);
    text.focus();
    $('[data-cancel]', form).onclick = () => { pane.innerHTML = before; pane.classList.remove('editing'); button.disabled = false; };
    form.onsubmit = async (event) => {
      event.preventDefault();
      const submit = $('[type="submit"]', form);
      submit.disabled = true;
      try {                                  // on failure the typed text stays in the box
        await post(`${base}/script`, { script: text.value, mark: v.gateDetail['1'].mark });
        toast('Naskah disimpan.');
        route();
      } catch (e) {
        toast(e.message, 'error');
        submit.disabled = false;
      }
    };
  };
}

const LOG_BADGE = { running: ['Berjalan', 'info'], done: ['Selesai', 'success'], failed: ['Gagal', 'error'], cancelled: ['Dibatalkan', 'warn'], stopped: ['Terputus', 'warn'] };

function logPanel(v) {
  const body = v.logs.length ? v.logs.map((l, i) => `<details class="gate" data-key="log-${esc(l.file)}"${i === 0 && l.status !== 'done' ? ' open' : ''}>
      <summary>${esc(jobName(l))} · ${when(l.time)} ${badge(...LOG_BADGE[l.status])}</summary>
      <div><pre class="log" data-log="${esc(l.file)}">${esc(l.text.trim())}</pre></div></details>`).join('')
    : empty('Belum ada proses. Log muncul saat naskah AI, agen Blender, atau QA dijalankan dari dashboard ini.');
  return panel('Log proses', body, { flush: true });
}

// "Tolak" asks for the reason in a popup; the popup stays open if the server refuses.
function bindReject(v, base) {
  const dialog = $('#reject-dialog');
  const form = $('#reject-form');
  const text = $('#reject-note');
  let gate = null;
  content.querySelectorAll('[data-reject]').forEach((button) => {
    button.onclick = () => {
      if (gate !== button.dataset.reject) text.value = '';
      gate = button.dataset.reject;
      $('#reject-dialog-title').textContent = `Tolak · ${gateTitle(v, gate)}`;
      dialog.showModal();
      text.focus();
    };
  });
  dialog.querySelectorAll('.modal-close, [data-close]').forEach((b) => { b.onclick = () => dialog.close(); });
  form.onsubmit = async (event) => {
    event.preventDefault();
    const reason = text.value.trim();
    if (!reason) { toast('Tulis alasan penolakan.', 'error'); text.focus(); return; }
    const submit = $('[type="submit"]', form);
    submit.disabled = true;
    try {
      await post(`${base}/gate`, { gate, decision: 'rejected', note: reason, mark: v.gateDetail[gate].mark });
      dialog.close();
      toast(`${gateTitle(v, gate)}: ditolak.`);
      route();
    } catch (e) {
      toast(e.message, 'error');
    } finally {
      submit.disabled = false;
    }
  };
}

function pollVideo(v, token) {
  const id = v.id;
  if (v.job && v.job.status === 'running') {
    pollTimer = setTimeout(async function poll() {
      try {
        const next = await api(`/api/videos/${enc(id)}`);
        if (token !== renderToken) return;
        // While it runs only the log text is replaced, so typing and the video player are not reset.
        if (next.job && next.job.status === 'running') {
          next.logs.forEach((l) => {
            const pre = [...content.querySelectorAll('pre.log')].find((p) => p.dataset.log === l.file);
            if (!pre) return;
            const atEnd = pre.scrollHeight - pre.scrollTop - pre.clientHeight < 24;
            pre.textContent = l.text.trim();
            if (atEnd) pre.scrollTop = pre.scrollHeight;
          });
          pollTimer = setTimeout(poll, 2000);
        } else route();
      } catch (e) { toast(e.message, 'error'); }
    }, 2000);
  }
}

// ---------- router ----------
let loadbarTimer = 0;
async function route() {
  clearTimeout(pollTimer);
  const token = ++renderToken;
  const hash = location.hash || '#/';
  const parts = hash.slice(2).split('/').map(decodeURIComponent);
  const samePage = content.dataset.page === hash;
  const prevPage = content.dataset.page;
  const scroll = window.scrollY;
  const openState = samePage ? [...content.querySelectorAll('details[data-key]')].map((d) => [d.dataset.key, d.open]) : [];
  redraw = null;
  closeMenu();
  if (!content.children.length) content.innerHTML = '<p class="empty" role="status">Memuat…</p>';
  clearTimeout(loadbarTimer);
  loadbarTimer = setTimeout(() => $('#loadbar').classList.add('on'), 150);
  try {
    state = await api('/api/state');
    if (token !== renderToken) return;
    renderNav();
    const [page, key, sub, extra] = parts;
    if (page === 'video' && key) { location.replace(videoHref({ id: key })); return; }
    else if (page === 'pipeline' && key) await pagePipeline(key, token);
    else if (page === 'pipeline') { pagePipelines(); redraw = pagePipelines; }
    else if (page === 'channel' && key) await pageChannel(key, sub, token, extra);
    else if (page === 'channel') { pageChannels(); redraw = pageChannels; }
    else if (page === 'konfigurasi') await pageConfig(token);
    else { pageDashboard(); redraw = pageDashboard; }
    if (token !== renderToken) return;
    content.dataset.page = hash;
    clearTimeout(loadbarTimer);
    $('#loadbar').classList.remove('on');
    openState.forEach(([key2, open]) => { const d = $(`details[data-key="${key2}"]`, content); if (d && key2.length > 2) d.open = open; });
    // Switching tabs in the same workspace keeps the tab bar where it was instead of jumping to the top.
    const ws = (h) => (h || '').split('/').slice(0, 3).join('/');
    const nav = $('.ws-tabs', content);
    if (samePage) window.scrollTo(0, scroll);
    else if (nav && hash.startsWith('#/channel/') && ws(prevPage) === ws(hash)) window.scrollTo(0, Math.min(scroll, nav.getBoundingClientRect().top + window.scrollY - 12));
    else window.scrollTo(0, 0);
  } catch (e) {
    if (token !== renderToken) return;
    clearTimeout(loadbarTimer);
    $('#loadbar').classList.remove('on');
    delete content.dataset.page;
    content.innerHTML = `<div class="content">${panel('Gagal memuat', `<div class="stack">${note('Penyebab', esc(e.message), 'alert')}<div><button type="button" class="btn" id="retry">Coba lagi</button></div></div>`)}</div>`;
    $('#retry').onclick = () => route();
  }
}

$('#menu').onclick = () => {
  const open = $('#sidebar').classList.toggle('is-open');
  $('#menu').setAttribute('aria-expanded', String(open));
};
document.addEventListener('keydown', (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault();
    if (matchMedia('(max-width: 900px)').matches) { $('#sidebar').classList.add('is-open'); $('#menu').setAttribute('aria-expanded', 'true'); }
    $('#search').focus();
  }
  if (event.key === 'Escape') closeMenu();
});
$('#search').oninput = (event) => {
  query = event.target.value.trim().toLowerCase();
  if (redraw) redraw();
  else location.hash = '#/';
};
$('.side-foot').textContent = `${location.host} · lokal saja`;
window.addEventListener('hashchange', route);
route();
