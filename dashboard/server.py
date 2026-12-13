"""Web dashboard for the animation pipelines in this repo. Standard library only.

    python3 dashboard/server.py            -> http://127.0.0.1:8360
    python3 dashboard/server.py --reload   -> same, restarts itself when a .py file changes (for development)
Env: PORT (8360), ANIMATE_ROOT (the repo folder that holds pipelines/ and channels/).

Model (see docs/rencana/rancangan-web.md):
  pipelines/<nama>/alur.json + pip-<nama>.md      template: flow blocks + style instructions
  channels/<slug>/channel.json                    workspace: theme, language, quotas, platforms
  channels/<slug>/pipeline/                       the channel's own copy of a template (+ asal.json)
  channels/<slug>/videos/<video>/                 videos, unless channel.json points at "folder_video"

What is common to every channel lives here: the human gates, publish records, result uploads. Stage status is
read from the files in each video folder. Human decisions are stored in <video>/pipeline.json. An approval is
tied to a fingerprint of what was approved: if the script, scene or video changes afterwards, the approval shows
as outdated and no longer counts.
Listens on localhost only and has no login. API keys typed in Konfigurasi are saved in one private file outside the
repo (~/.config/animate-pipeline/keys.json, mode 600; override with ANIMATE_KEYS_FILE), are never written to a log, and are
never sent back to the browser: the page only learns whether a key is set and where it comes from. A saved key wins over
an environment variable of the same name.
"""
import difflib, glob, hashlib, importlib.util, ipaddress, json, mimetypes, os, re, shutil, signal, subprocess, sys, tempfile, threading, time, traceback
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, quote, unquote, urlparse
from urllib.request import ProxyHandler, Request, build_opener, urlopen

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.environ.get('ANIMATE_ROOT', os.path.dirname(HERE)))
STATIC = os.path.join(HERE, 'static')
PIPELINES = os.path.join(REPO, 'pipelines')
CHANNELS = os.path.join(REPO, 'channels')
ARCHIVE = os.path.join(REPO, 'archives')
RICKSTYLE = os.path.join(os.path.dirname(HERE), 'rickstyle')     # tools used by the rickstyle adapter
PORT = int(os.environ.get('PORT', '8360'))
GATE_ORDER = ('1', '2', '3')
GATE_KEYS = {'naskah': '1', 'preview': '2', 'video': '3'}
GATE_NAMES = {'1': 'Naskah', '2': 'Video Preview', '3': 'Akhir'}
OPTIONS = {
    'llm': [['claude', 'Claude API'], ['claude_cli', 'Claude CLI (langganan)'], ['codex', 'Codex CLI (langganan ChatGPT)'],
            ['gemini_cli', 'Gemini CLI'], ['gemini', 'Gemini API']],
    'agen': [['claude_cli', 'Claude CLI'], ['codex', 'Codex CLI'], ['gemini_cli', 'Gemini CLI']],
    'suara': [['elevenlabs', 'ElevenLabs'], ['azure', 'Azure TTS'], ['tanpa', 'Tanpa suara']],
    'visual': [['remotion', 'Remotion'], ['gambar_per_frame', 'Gambar per frame'], ['higgsfield', 'Higgsfield'], ['google_ai_studio', 'Google AI Studio'], ['blender', 'Blender']],
    'render_di': [['lokal', 'PC ini'], ['laptop', 'Laptop teman'], ['vastai', 'Vast.ai']],
}
PAID = {'elevenlabs', 'higgsfield', 'google_ai_studio', 'vastai'}
WORDS_PER_SECOND = 2.5       # Indonesian narration, about 150 words a minute: estimates length before any audio exists
SIMILAR_WARN = 0.3           # share of word 3-grams two scripts have in common before the script gate warns
KEYS_FILE = os.environ.get('ANIMATE_KEYS_FILE') or os.path.join(os.path.expanduser('~'), '.config', 'animate-pipeline', 'keys.json')
KEYS = {}                    # environment-variable name -> value saved from the web page
KEYS_LOCK = threading.Lock()
GPU_URL_KEY = 'GPU_RENDER_URL'
GPU_KEY = 'GPU_RENDER_KEY'   # the friend's render service key: managed in its own panel, stored in the same file
API_KEYS = [('Claude API', 'ANTHROPIC_API_KEY'), ('Gemini (Google AI Studio)', 'GEMINI_API_KEY')]   # the keys the server uses
KEY_NAMES = {e for _, e in API_KEYS} | {GPU_KEY, GPU_URL_KEY}
SLUG = re.compile(r'[a-z0-9][a-z0-9-]{1,39}$')
JOBS = {}                    # video id -> {'kind', 'status', 'log', 'started'}
LOCK = threading.Lock()      # jobs
WRITE = threading.Lock()     # creating and saving pipelines and channels
SEP = '--'                   # video id = <channel>--<path inside the video folder, "/" written as "--">
# Friend's GPU render service (one .blend frame -> PNG, Cycles/OptiX, approved by the host). Its address is set on the
# Konfigurasi page and saved next to the keys (GPU_RENDER_URL), so the private address never lives in the repo.
GPU = {'url': '', 'last': None}
GPU_LOCK = threading.Lock()
GPU_MAX = 256 * 1024 * 1024
AI_MODEL = 'claude-opus-5-5'   # Claude writes scripts for "+ Naskah" (AI); needs the anthropic package and credentials
# Gemini goes through the REST API with the standard library (key: GEMINI_API_KEY). Google renames models often, so no id
# is hard-coded: the dashboard asks the API which models the key can use (ListModels) and picks the newest stable Flash.
# Set GEMINI_MODEL to force one.
GEMINI_BASE = 'https://generativelanguage.googleapis.com/v1beta'
GEMINI_CACHE = {}            # key fingerprint -> (time, chosen model id, all usable ids)


class ApiError(Exception):
    def __init__(self, message, code=400):
        super().__init__(message)
        self.code = code


# ---------- helpers ----------
def read(path, default=''):
    try:
        with open(path, encoding='utf-8', errors='replace') as fh:
            return fh.read()
    except OSError:
        return default


def read_json(path, default=None):
    raw = read(path, None)
    if raw is None:
        return default
    try:
        return json.loads(raw)
    except ValueError:
        raise ApiError('Berkas JSON rusak, perbaiki dulu: ' + os.path.relpath(path, REPO), 500)


def write_json(path, data):
    write_text(path, json.dumps(data, indent=2, ensure_ascii=False) + '\n')


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as fh:
        fh.write(text)
    os.replace(tmp, path)


def load_state(d):
    return read_json(os.path.join(d, 'pipeline.json'), {})


def save_state(d, state):
    write_json(os.path.join(d, 'pipeline.json'), state)


def digest(*paths):
    """Fingerprint of file contents; large media is identified by size and modification time."""
    h = hashlib.sha1()
    for p in paths:
        if not p or not os.path.isfile(p):
            h.update(b'-')
            continue
        st = os.stat(p)
        h.update(os.path.basename(p).encode())
        if st.st_size > 2_000_000:
            h.update(f'{st.st_size}:{st.st_mtime_ns}'.encode())
        else:
            with open(p, 'rb') as fh:
                h.update(fh.read())
    return h.hexdigest()[:12]


def files_of(d, pattern):
    return sorted(glob.glob(os.path.join(d, pattern)), key=os.path.getmtime, reverse=True)


def rel(d, p):
    return os.path.relpath(p, d).replace(os.sep, '/') if p else None


def file_info(d, path):
    st = os.stat(path)
    return {'file': rel(d, path), 'name': os.path.basename(path), 'size': st.st_size, 'time': st.st_mtime}


def gaya_file(folder, nama):
    return os.path.join(folder, f'pip-{nama}.md')


# ---------- adapters: how a pipeline's files are read ----------
_PACK = None


def pack_render():
    """rickstyle/tools/pack_render.py, loaded on first use."""
    global _PACK
    if _PACK is None:
        spec = importlib.util.spec_from_file_location('rickstyle_pack_render', os.path.join(RICKSTYLE, 'tools', 'pack_render.py'))
        _PACK = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_PACK)
    return _PACK


class Style:
    """Default adapter. One folder per video: script.txt (+ facts.md), preview/*.mp4 for the preview gate,
    rendered/*.mp4 for the video gate."""
    legacy_patterns = ('projects/*',)       # used when channel.json points at an existing folder
    required_gates = ('1', '3')
    can_qa = False
    can_gpu = False
    checklists = {
        '1': ['Fakta dan angka punya sumber', 'Kalimat pertama memancing rasa ingin tahu',
              'Durasi baca 30–60 detik', 'Tidak mirip video lama dan tidak masuk daftar larangan'],
        '2': ['Preview sudah ditonton sampai habis', 'Gambar tidak kosong, terpotong, atau rusak',
              'Suara jelas dan caption terbaca', 'Musik dan aset punya lisensi yang dicatat'],
        '3': ['Video akhir sudah ditonton sampai habis', 'Resolusi 1080×1920 dan durasi sesuai',
              'Tidak ada frame rusak, hitam, atau lompat', 'Suara dan caption sinkron'],
    }

    def __init__(self, alur, root, legacy):
        self.alur = alur
        self.root = root
        self.patterns = self.legacy_patterns if legacy else ('*',)
        wanted = {GATE_KEYS[g] for g in alur.get('gerbang', []) if g in GATE_KEYS} | set(self.required_gates)
        self.gates = [g for g in GATE_ORDER if g in wanted]
        self.render_di = alur.get('proses', {}).get('render_di')

    def discover(self):
        found = {}
        for pat in self.patterns:
            for d in sorted(glob.glob(os.path.join(self.root, pat))):
                if os.path.isdir(d) and not os.path.basename(d).startswith(('_', '.')):
                    found[os.path.relpath(d, self.root).replace(os.sep, SEP)] = d
        return found

    def group(self, path_id):
        """Series name for a video, or None for a stand-alone video."""
        parts = path_id.split(SEP)
        return parts[1] if parts[0] == 'series' and len(parts) > 1 else None

    def can(self):
        return {'qa': self.can_qa and bool(self.alur.get('pemeriksaan', {}).get('qa_gerak')),
                'gpu': self.can_gpu, 'agent': self.can_gpu}

    def media(self, d):
        previews = files_of(d, 'preview/*.mp4')
        return {'preview': previews[0] if previews else None, 'full': previews[0] if previews else None,
                'duration': None, 'gate2_sources': [], 'detail': {}}

    def blockers(self, gate, info):
        """Reasons, other than earlier gates, why a gate cannot be approved yet."""
        return []

    def stages(self, ctx):
        g, m = ctx['gates'], ctx['media']
        out = [
            ('Ide & riset', bool(ctx['script']) or ctx['has_facts'], 'Tulis naskah di script.txt'),
            ('Naskah', g['1']['status'] == 'approved',
             fix(g, '1', 'naskah') or ('Baca naskah lalu setujui di Gerbang Naskah' if ctx['script'] else 'Tulis naskah di script.txt')),
        ]
        if '2' in g:
            out += [('Preview', bool(m['full']), 'Taruh preview di folder preview/'),
                    ('Preview disetujui', g['2']['status'] == 'approved', fix(g, '2', 'preview') or 'Periksa preview di Gerbang Video Preview')]
        out.append(('Video akhir', g['3']['status'] == 'approved',
                    fix(g, '3', 'video akhir') or ('Periksa video akhir di Gerbang Akhir' if ctx['final'] else 'Salin video akhir ke folder rendered/')))
        return out

    def run_qa(self, vid, d, info):
        raise ApiError('Pipeline ini belum punya QA gerak', 409)



class Rickstyle(Style):
    """2D character cards in a 3D Blender world; heavy renders go to the Windows laptop as a package."""
    legacy_patterns = ('projects/*', 'series/S*/episodes/E*', 'series/S*/episodes/F*/E*')
    required_gates = ('1', '2', '3')
    can_qa = True
    can_gpu = True      # single-frame renders on the friend's GPU service
    checklists = {
        '1': ['Fakta dan angka punya sumber', 'Ada orang, trik, dan twist (bukan sekadar penjelasan)',
              'Kalimat pertama memancing rasa ingin tahu', 'Setiap kalimat bisa diperagakan',
              'Tidak mirip video lama dan tidak masuk daftar larangan'],
        '2': ['Preview sudah ditonton sampai habis', 'Frame tengah tiap shot tidak kosong atau terpotong',
              'Wajah tokoh putih bersih, caption terbaca', 'Suara jelas, tidak ada kata terpotong',
              'Musik baru dan lisensinya dicatat'],
        '3': Style.checklists['3'],
    }
    frame_counts = {}

    def media(self, d):
        p = pack_render().locate(d)
        total = None
        if p['frames']:
            key = (p['frames'], os.path.getmtime(p['frames']))
            if key not in self.frame_counts:
                self.frame_counts[key] = len(json.loads(read(p['frames'], '[]')))
            total = self.frame_counts[key]
        previews = files_of(d, 'blender/preview*.mp4') + files_of(d, 'stills/*.mp4') + files_of(d, 'gpu_renders/*.mp4')
        full = next((x for x in previews if total and re.search(rf'preview_0-({total - 1})(_v\d+)?\.mp4$', x)), None)
        anim = read_json(os.path.join(d, 'blender', 'animation.json')) or {}
        if not full:                    # the automatic chain: a whole-animation render from the friend's GPU
            full = next((x for x in files_of(d, 'gpu_renders/*.mp4') if re.search(r'_f\d+-\d+(_\d+)?\.mp4$', x)), None)
        if not total and isinstance(anim, dict) and anim.get('end'):
            try:
                total = int(anim['end']) - int(anim.get('frame', 1)) + 1
            except (TypeError, ValueError):
                total = None
        return {
            'preview': full or (previews[0] if previews else None), 'full': full,
            'duration': total / 30 if total else None,
            'gate2_sources': [p['frames'], p['mix'], p['captions']] + sorted(glob.glob(os.path.join(d, 'blender', 'parts', '*.py'))),
            'locate': p,
            'detail': {'mix': rel(d, p['mix']), 'voice': rel(d, p['voice']), 'captions': rel(d, p['captions']), 'frames': total},
        }

    def blockers(self, gate, info):
        out = []
        if gate == '2':
            if self.can()['qa'] and not (info['qa'] and info['qa']['current'] and info['qa']['passed']):
                out.append('QA gerak belum PASS')
            if not info['media']['locate']['mix']:
                out.append('mix.wav belum ada')
        return out

    def stages(self, ctx):
        g, m, p = ctx['gates'], ctx['media'], ctx['media']['locate']
        qa = ctx['qa']
        qa_ok = not self.can()['qa'] or bool(qa and qa['current'] and qa['passed'])
        out = [
            ('Ide & riset', bool(ctx['script']) or ctx['has_facts'], 'Tulis naskah di script.txt'),
            ('Naskah', g['1']['status'] == 'approved',
             fix(g, '1', 'naskah') or ('Baca naskah lalu setujui di Gerbang Naskah' if ctx['script'] else 'Tulis naskah di script.txt')),
            ('Suara & caption', bool(p['voice'] and p['captions']), 'Buat suara dan caption'),
            ('Adegan 3D', bool(p['frames']), 'Minta Claude membuat adegan, lalu ekspor data'),
            ('Preview & QA', bool(m['full']) and qa_ok,
             'Jalankan QA pada preview penuh' if m['full'] else 'Render preview seluruh video'),
            ('Mix', bool(p['mix']), 'Buat mix.wav (suara + musik + SFX)'),
        ]
        out.append(('Video akhir', g['3']['status'] == 'approved',
                    fix(g, '3', 'video akhir') or ('Periksa video akhir di Gerbang Akhir' if ctx['final'] else 'Salin hasil render ke folder rendered/')))
        return out

    def run_qa(self, vid, d, info):
        if not self.can()['qa']:
            raise ApiError('QA gerak dimatikan di pipeline channel ini', 409)
        if not info['preview'] or not info['previewFull']:
            raise ApiError('QA butuh preview seluruh video (preview_0-<frame terakhir>.mp4)')
        preview = os.path.join(d, info['preview'])
        script = os.path.join(RICKSTYLE, 'tools', 'study', 'qa_motion.py')

        def work(job):
            mark = digest(preview)
            proc = track(subprocess.Popen([sys.executable, script, preview], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                          start_new_session=True))
            try:
                out, err = proc.communicate(timeout=1800)
            except subprocess.TimeoutExpired:
                stop(proc)
                raise RuntimeError('qa_motion.py lebih dari 30 menit')
            job['log'] = (out + err)[-4000:]
            check_cancel(job)
            if proc.returncode or 'RESULT:' not in out:
                raise RuntimeError('qa_motion.py gagal dijalankan')
            state = load_state(d)
            state['qa'] = {'passed': 'RESULT: PASS' in out, 'report': out.strip(), 'preview_mark': mark,
                           'preview': info['preview'], 'time': time.time()}
            save_state(d, state)

        start_job(vid, 'qa', work)



ADAPTERS = {'default': Style, 'rickstyle': Rickstyle}


def fix(gates, n, what):
    """The next step after a rejection: fix the material; any change re-opens the gate."""
    if n in gates and gates[n]['status'] == 'rejected':
        return f'Perbaiki {what} sesuai alasan penolakan'


# ---------- pipelines (templates) ----------
def pipeline_dir(nama):
    if not SLUG.match(nama or ''):
        raise ApiError('Pipeline tidak ditemukan', 404)
    d = os.path.join(PIPELINES, nama)
    if not os.path.isfile(os.path.join(d, 'alur.json')):
        raise ApiError('Pipeline tidak ditemukan', 404)
    return d


def load_pipelines():
    out = {}
    for path in sorted(glob.glob(os.path.join(PIPELINES, '*', 'alur.json'))):
        nama = os.path.basename(os.path.dirname(path))
        if SLUG.match(nama):
            out[nama] = read_json(path)
    return out


def pipeline_versions(nama):
    d = pipeline_dir(nama)
    out = []
    for path in glob.glob(os.path.join(d, 'versi', 'v*', 'alur.json')):
        alur = read_json(path, {})
        out.append({'versi': alur.get('versi'), 'time': os.path.getmtime(path)})
    return sorted(out, key=lambda v: -(v['versi'] or 0))


def flatten(alur):
    """alur.json as {'proses.visual': 'blender', ...}, for comparing two versions."""
    out = {}
    for key, value in alur.items():
        if key in ('versi', 'nama'):
            continue
        if isinstance(value, dict):
            for k, v in value.items():
                out[f'{key}.{k}'] = v
        else:
            out[key] = value
    return out


def diff(old, new):
    a, b = flatten(old), flatten(new)
    return [{'key': k, 'old': a.get(k), 'new': b.get(k)} for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]


def clean_alur(body, base):
    """Validate an alur.json sent from the browser. Name, version and adapter are never taken from the browser."""
    if not isinstance(body, dict):
        raise ApiError('Alur tidak valid')

    def pick(section, key, kind):
        value = (body.get(section) or {}).get(key)
        if value not in [o[0] for o in OPTIONS[kind]]:
            raise ApiError(f'Pilihan {section}.{key} tidak dikenal')
        return value

    def number(section, key, lo, hi):
        try:
            value = int((body.get(section) or {}).get(key))
        except (TypeError, ValueError):
            raise ApiError(f'{section}.{key} harus angka')
        if not lo <= value <= hi:
            raise ApiError(f'{section}.{key} harus {lo}–{hi}')
        return value

    adapter = ADAPTERS[base.get('adapter', 'default')]
    agen = (body.get('proses') or {}).get('agen') or (base.get('proses') or {}).get('agen') or 'claude_cli'
    if agen not in [o[0] for o in OPTIONS['agen']]:
        raise ApiError('Pilihan proses.agen tidak dikenal')
    gerbang = [g for g in ('naskah', 'preview', 'video') if g in (body.get('gerbang') or [])
               or GATE_KEYS[g] in adapter.required_gates]
    durasi_min, durasi_max = number('pemeriksaan', 'durasi_min', 5, 180), number('pemeriksaan', 'durasi_max', 5, 180)
    if durasi_min > durasi_max:
        raise ApiError('Durasi minimum lebih besar dari maksimum')
    return {
        'nama': base['nama'],
        'judul': str(body.get('judul') or base.get('judul') or base['nama']).strip()[:60],
        'versi': base.get('versi', 1),
        'deskripsi': str(body.get('deskripsi') or '').strip()[:400],
        'adapter': base.get('adapter', 'default'),
        'starter': {'llm': pick('starter', 'llm', 'llm')},
        'proses': {'suara': pick('proses', 'suara', 'suara'), 'visual': pick('proses', 'visual', 'visual'),
                   'render_di': pick('proses', 'render_di', 'render_di'), 'agen': agen},
        'pemeriksaan': {'durasi_min': durasi_min, 'durasi_max': durasi_max,
                        'qa_gerak': bool((body.get('pemeriksaan') or {}).get('qa_gerak')) and adapter.can_qa},
        'gerbang': gerbang,
    }


def clean_gaya(text):
    text = str(text or '')
    if len(text) > 100_000:
        raise ApiError('Teks gaya terlalu panjang (maks 100 KB)', 413)
    return text.replace('\r\n', '\n')


def save_pipeline(nama, body):
    with WRITE:
        d = pipeline_dir(nama)
        old = read_json(os.path.join(d, 'alur.json'))
        old_gaya = read(gaya_file(d, nama))
        alur, gaya = clean_alur(body.get('alur'), old), clean_gaya(body.get('gaya'))
        if not diff(old, alur) and gaya == old_gaya and alur['judul'] == old.get('judul'):
            return old['versi']
        # The previous version is kept so channels that still use it can see what changed.
        keep = os.path.join(d, 'versi', f"v{old.get('versi', 1)}")
        if not os.path.exists(keep):
            write_json(os.path.join(keep, 'alur.json'), old)
            write_text(gaya_file(keep, nama), old_gaya)
        alur['versi'] = old.get('versi', 1) + 1
        write_text(gaya_file(d, nama), gaya)
        write_json(os.path.join(d, 'alur.json'), alur)
        return alur['versi']


def create_pipeline(body):
    nama, dari = str(body.get('nama') or '').strip(), str(body.get('dari') or '').strip()
    judul = str(body.get('judul') or '').strip()[:60]
    if not SLUG.match(nama):
        raise ApiError('Nama pipeline: huruf kecil, angka, dan tanda minus, 2–40 karakter')
    if not judul:
        raise ApiError('Isi judul pipeline')
    with WRITE:
        d = os.path.join(PIPELINES, nama)
        if os.path.exists(d):
            raise ApiError('Nama pipeline sudah dipakai', 409)
        if dari:
            src = pipeline_dir(dari)
            alur = dict(read_json(os.path.join(src, 'alur.json')))
            gaya = read(gaya_file(src, dari)).replace(f"# Gaya: {alur.get('judul', dari)}", f'# Gaya: {judul}', 1)
        else:
            alur = {'adapter': 'default', 'starter': {'llm': 'claude'},
                    'proses': {'suara': 'elevenlabs', 'visual': 'remotion', 'render_di': 'lokal'},
                    'pemeriksaan': {'durasi_min': 30, 'durasi_max': 60, 'qa_gerak': False},
                    'gerbang': ['naskah', 'video']}
            gaya = (f'# Gaya: {judul}\n\n## Tema ide\n\n## Persona\n\n## Gaya naskah\n\n'
                    '## Gaya animasi\n\n## Gaya suara\n\n## Larangan\n')
        alur.update({'nama': nama, 'judul': judul, 'versi': 1, 'deskripsi': str(body.get('deskripsi') or alur.get('deskripsi') or '')[:400]})
        write_text(gaya_file(d, nama), gaya)
        write_json(os.path.join(d, 'alur.json'), alur)
    return nama


# ---------- channels ----------
class Channel:
    def __init__(self, folder):
        self.folder = folder
        self.cfg = read_json(os.path.join(folder, 'channel.json'))
        self.slug = os.path.basename(folder)
        self.pdir = os.path.join(folder, 'pipeline')
        self.alur = read_json(os.path.join(self.pdir, 'alur.json'))
        self.asal = read_json(os.path.join(self.pdir, 'asal.json'), {})
        legacy = self.cfg.get('folder_video')
        root = os.path.abspath(os.path.join(REPO, legacy)) if legacy else os.path.join(folder, 'videos')
        self.adapter = ADAPTERS[self.alur.get('adapter', 'default')](self.alur, root, bool(legacy))

    @property
    def name(self):
        return self.cfg.get('nama', self.slug)

    def gaya(self):
        return read(gaya_file(self.pdir, self.alur['nama']))

    def template_state(self, pipelines):
        tpl = pipelines.get(self.asal.get('template'))
        if not tpl:
            return {'ada': False}
        return {'ada': True, 'nama': tpl['nama'], 'judul': tpl.get('judul'), 'versi': tpl.get('versi'),
                'baru': tpl.get('versi', 0) > self.asal.get('versi', 0)}


def load_channels():
    out = {}
    for path in sorted(glob.glob(os.path.join(CHANNELS, '*', 'channel.json'))):
        folder = os.path.dirname(path)
        if SLUG.match(os.path.basename(folder)) and os.path.isfile(os.path.join(folder, 'pipeline', 'alur.json')):
            ch = Channel(folder)
            out[ch.slug] = ch
    return out


def channel(slug):
    ch = load_channels().get(slug)
    if not ch:
        raise ApiError('Channel tidak ditemukan', 404)
    return ch


def copy_template(nama, pdir):
    src = pipeline_dir(nama)
    alur = read_json(os.path.join(src, 'alur.json'))
    for old in glob.glob(os.path.join(pdir, 'pip-*.md')):
        os.remove(old)
    write_text(gaya_file(pdir, nama), read(gaya_file(src, nama)))
    write_json(os.path.join(pdir, 'alur.json'), alur)
    write_json(os.path.join(pdir, 'asal.json'), {'template': nama, 'versi': alur.get('versi', 1), 'dikustom': False})


def create_channel(body):
    slug, nama = str(body.get('slug') or '').strip(), str(body.get('nama') or '').strip()[:60]
    if not SLUG.match(slug):
        raise ApiError('Slug channel: huruf kecil, angka, dan tanda minus, 2–40 karakter')
    if not nama:
        raise ApiError('Isi nama channel')
    with WRITE:
        folder = os.path.join(CHANNELS, slug)
        if os.path.exists(folder):
            raise ApiError('Slug channel sudah dipakai', 409)
        pipeline_dir(str(body.get('pipeline') or ''))
        cfg = clean_settings(body, {'slug': slug})
        cfg['dibuat'] = time.strftime('%Y-%m-%d')
        os.makedirs(os.path.join(folder, 'videos'))
        copy_template(body['pipeline'], os.path.join(folder, 'pipeline'))
        write_json(os.path.join(folder, 'channel.json'), cfg)
    return slug


def clean_settings(body, base):
    def number(key, lo, hi, default):
        value = body.get(key, base.get(key, default))
        try:
            value = int(value)
        except (TypeError, ValueError):
            raise ApiError(f'{key} harus angka')
        if not lo <= value <= hi:
            raise ApiError(f'{key} harus {lo}–{hi}')
        return value

    nama = str(body.get('nama') or base.get('nama') or '').strip()[:60]
    bahasa = str(body.get('bahasa') or base.get('bahasa') or 'id').strip().lower()
    if not nama:
        raise ApiError('Isi nama channel')
    if not re.match(r'[a-z]{2,3}(-[a-z]{2})?$', bahasa):
        raise ApiError('Bahasa: kode seperti id atau en')
    out = {k: v for k, v in base.items() if k in ('slug', 'dibuat', 'folder_video')}
    out.update({
        'nama': nama, 'tema': str(body.get('tema', base.get('tema', '')) or '').strip()[:200], 'bahasa': bahasa,
        'batas_draf': number('batas_draf', 1, 50, 10),
    })
    return out


def save_settings(slug, body):
    with WRITE:
        ch = channel(slug)
        write_json(os.path.join(ch.folder, 'channel.json'), clean_settings(body, ch.cfg))


def save_channel_pipeline(slug, body):
    with WRITE:
        ch = channel(slug)
        alur = clean_alur(body.get('alur'), ch.alur)
        write_text(gaya_file(ch.pdir, ch.alur['nama']), clean_gaya(body.get('gaya')))
        write_json(os.path.join(ch.pdir, 'alur.json'), alur)
        write_json(os.path.join(ch.pdir, 'asal.json'), dict(ch.asal, dikustom=True))


def sync_channel(slug):
    """Replace the channel's copy with the template's latest version. The old copy is archived, never lost."""
    with WRITE:
        ch = channel(slug)
        nama = ch.asal.get('template')
        pipeline_dir(nama or '')
        archive = os.path.join(ch.folder, 'arsip-pipeline', time.strftime('%Y%m%d-%H%M%S'))
        shutil.copytree(ch.pdir, archive)
        copy_template(nama, ch.pdir)
        return os.path.relpath(archive, REPO)


# ---------- videos ----------
def video_dirs(channels=None):
    found = {}
    for slug, ch in (channels or load_channels()).items():
        if os.path.isdir(ch.adapter.root):
            for path_id, d in ch.adapter.discover().items():
                found[slug + SEP + path_id] = (ch, d)
    return found


def video_dir(vid):
    hit = video_dirs().get(vid)
    if not hit:
        raise ApiError('Video tidak ditemukan', 404)
    return hit


def shingles(text, n=3):
    """Word n-grams of the spoken text (stage directions in [brackets] removed)."""
    words = re.findall(r'\w+', re.sub(r'\[[^\]]*\]', '', text or '').lower())
    return {' '.join(words[i:i + n]) for i in range(len(words) - n + 1)}


def most_similar(vid, ch, script):
    """The channel's script closest to this one, so a repeat is caught at the script gate, before production costs money.
    Score = shared word 3-grams / all 3-grams of both scripts (Jaccard); the opening lines are compared on their own."""
    mine = shingles(script)
    if len(mine) < 5:
        return None
    hook = (script or '').strip().split('\n', 1)[0].lower()
    best = None
    for other, (_, od) in video_dirs({ch.slug: ch}).items():
        text = read(os.path.join(od, 'script.txt')) if other != vid else ''
        theirs = shingles(text)
        if not theirs:
            continue
        score = len(mine & theirs) / len(mine | theirs)
        opening = difflib.SequenceMatcher(None, hook, text.strip().split('\n', 1)[0].lower()).ratio()
        if not best or score > best['score']:
            best = {'id': other, 'name': os.path.basename(od), 'score': round(score, 2), 'hook': round(opening, 2)}
    if best:
        best['warn'] = best['score'] >= SIMILAR_WARN or best['hook'] >= 0.8
    return best


def inspect(vid, ch, d, detail=False):
    style = ch.adapter
    state = load_state(d)
    script_path = os.path.join(d, 'script.txt')
    script = read(script_path)
    spoken = re.sub(r'\[[^\]]*\]', '', script)
    media = style.media(d)
    rendered = files_of(d, 'rendered/*.mp4') + files_of(d, 'out/*.mp4')
    final = max(rendered, key=os.path.getmtime) if rendered else None     # a new render never replaces the old file

    marks = {'1': digest(script_path) if script else None,
             '2': digest(media['full'], *media['gate2_sources']) if media['full'] else None,
             '3': digest(final) if final else None}
    order = style.gates
    gates = {}
    for g in order:
        mark, rec = marks[g], state.get('gates', {}).get(g)
        if not rec:
            status = 'open'
        elif rec.get('mark') != mark:
            status = 'stale'
        else:
            status = rec['decision']
        gates[g] = {'status': status, 'ready': mark is not None, 'record': rec, 'mark': mark, 'name': GATE_NAMES[g]}
    # A later gate cannot stand on an earlier one that no longer holds.
    for before, g in zip(order, order[1:]):
        if gates[g]['status'] == 'approved' and gates[before]['status'] != 'approved':
            gates[g]['status'] = 'stale'

    qa = state.get('qa')
    if qa:
        preview = media['preview']
        qa = dict(qa, current=bool(preview) and qa.get('preview_mark') == digest(preview))
    ctx = {'dir': d, 'script': script, 'has_facts': os.path.isfile(os.path.join(d, 'facts.md')), 'gates': gates,
           'media': media, 'qa': qa, 'final': final}
    stages = style.stages(ctx)
    current = next((i for i, (_, done, _) in enumerate(stages) if not done), len(stages))

    check = {'qa': qa, 'media': media}
    for i, g in enumerate(order):
        before = [f'Gerbang {GATE_NAMES[n]} belum disetujui' for n in order[:i] if gates[n]['status'] != 'approved'][-1:]
        gates[g]['blockers'] = before + style.blockers(g, check)
    # The first gate whose material is ready, whose earlier gates hold, and that still needs a human decision.
    awaiting = next((g for g in order if gates[g]['ready'] and gates[g]['status'] in ('open', 'stale')
                     and not gates[g]['blockers']), None)
    can = style.can()
    check = ch.alur.get('pemeriksaan', {})

    path_id = vid.split(SEP, 1)[1]
    info = {
        'id': vid,
        'channel': ch.slug,
        'channelName': ch.name,
        'pipeline': ch.alur.get('judul', ch.alur['nama']),
        'name': os.path.basename(d),
        'series': style.group(path_id),
        'duration': media['duration'],
        'words': len(spoken.split()) if spoken.strip() else 0,
        'readSeconds': round(len(spoken.split()) / WORDS_PER_SECOND) if spoken.strip() else None,
        'stages': [{'label': s, 'done': done} for s, done, _ in stages],
        'stage': min(current, len(stages) - 1),
        'done': sum(done for _, done, _ in stages),
        'next': stages[current][2] if current < len(stages) else 'Selesai',
        'gateList': [{'id': g, 'name': GATE_NAMES[g]} for g in order],
        'gates': {g: v['status'] for g, v in gates.items()},
        'awaiting': awaiting,
        'draft': bool(script) and gates['1']['status'] in ('open', 'stale'),
        'readyToPublish': gates['3']['status'] == 'approved',
        'limits': [check.get('durasi_min'), check.get('durasi_max')],
        'canDelete': JOBS.get(vid, {}).get('status') != 'running',
        'qa': qa,
        'can': can,
        'job': JOBS.get(vid),
        'updated': max([os.path.getmtime(x) for x in (script_path, media['preview'], final) if x and os.path.exists(x)],
                       default=os.path.getmtime(d)),
    }
    if detail:
        info.update({
            'path': d,
            'similar': most_similar(vid, ch, script),
            'script': script,
            'facts': read(os.path.join(d, 'facts.md')),
            'edited': (state.get('naskah_diedit') or {}).get('time'),
            'logs': read_logs(vid, d),
            'history': state.get('history', [])[-40:],
            'aiRequest': state.get('naskah_ai') if not script else None,
            'scriptDiff': script_diff(d, state, script) if gates['1']['status'] == 'stale' else '',
            'checklists': {g: style.checklists[g] for g in order},
            'gateDetail': gates,
            'preview': rel(d, media['preview']),
            'previewFull': bool(media['full']),
            'final': rel(d, final),
            'blends': gpu_blends(d) if can['gpu'] else [],
            'gpuRenders': [file_info(d, x) for x in files_of(d, 'gpu_renders/*.png') + files_of(d, 'gpu_renders/*.mp4')] if can['gpu'] else [],
            'gpuJob': state.get('gpu'),
            **media['detail'],
        })
    return info


def script_diff(d, state, script):
    """What changed in the script since it was last approved: the first copy saved after that approval is the approved text."""
    approved = [h['time'] for h in state.get('history', []) if h.get('gate') == '1' and h.get('decision') == 'approved']
    if not approved:
        return ''
    edit = next((h for h in state.get('history', []) if h.get('decision') == 'edited' and h['time'] > approved[-1]), None)
    old = read(os.path.join(d, edit['note'])) if edit else ''
    if not old:
        return ''
    return ''.join(difflib.unified_diff(old.splitlines(True), script.splitlines(True), 'disetujui', 'sekarang', n=1))[:20000]


def pipeline_summary(nama, alur, channels):
    return {'nama': nama, 'judul': alur.get('judul', nama), 'versi': alur.get('versi', 1),
            'deskripsi': alur.get('deskripsi', ''), 'proses': alur.get('proses', {}), 'gerbang': alur.get('gerbang', []),
            'paid': sorted(PAID & set(alur.get('proses', {}).values())),
            'channels': [s for s, ch in channels.items() if ch.asal.get('template') == nama]}


def channel_summary(ch, videos, pipelines):
    mine = [v for v in videos if v['channel'] == ch.slug]
    drafts = sum(1 for v in mine if v['draft'])
    return {'slug': ch.slug, 'nama': ch.name, 'tema': ch.cfg.get('tema', ''), 'bahasa': ch.cfg.get('bahasa', 'id'),
            'pipeline': ch.alur.get('judul', ch.alur['nama']),
            'template': ch.template_state(pipelines), 'dikustom': bool(ch.asal.get('dikustom')),
            'videos': len(mine), 'awaiting': sum(1 for v in mine if v['awaiting']),
            'readyToPublish': sum(1 for v in mine if v['readyToPublish']),
            'failed': sum(1 for v in mine if v['job'] and v['job']['status'] == 'failed'),
            'running': sum(1 for v in mine if v['job'] and v['job']['status'] == 'running'),
            'drafts': drafts, 'draftLimit': ch.cfg.get('batas_draf', 10), 'llm': ch.alur.get('starter', {}).get('llm', 'claude'),
            'folder': os.path.relpath(ch.adapter.root, REPO), 'can': ch.adapter.can()}


def full_state():
    pipelines, channels = load_pipelines(), load_channels()
    videos = [inspect(v, ch, d) for v, (ch, d) in video_dirs(channels).items()]
    videos.sort(key=lambda v: (-(v['done'] / len(v['stages'])), -v['updated']))
    return {'videos': videos,
            'channels': [channel_summary(ch, videos, pipelines) for ch in channels.values()],
            'pipelines': [pipeline_summary(n, a, channels) for n, a in pipelines.items()],
            'options': {**OPTIONS, 'paid': sorted(PAID), 'jobs': JOB_NAMES}}


def pipeline_detail(nama):
    d = pipeline_dir(nama)
    alur = read_json(os.path.join(d, 'alur.json'))
    adapter = ADAPTERS[alur.get('adapter', 'default')]
    channels = load_channels()
    return {'alur': alur, 'gaya': read(gaya_file(d, nama)), 'file': os.path.relpath(gaya_file(d, nama), REPO),
            'versions': pipeline_versions(nama), 'requiredGates': [k for k, v in GATE_KEYS.items() if v in adapter.required_gates],
            'canQa': adapter.can_qa,
            'channels': [{'slug': s, 'nama': ch.name, 'versi': ch.asal.get('versi'), 'dikustom': bool(ch.asal.get('dikustom'))}
                         for s, ch in channels.items() if ch.asal.get('template') == nama]}


def channel_detail(slug):
    ch = channel(slug)
    tpl = ch.template_state(load_pipelines())
    changes = []
    if tpl['ada']:
        src = pipeline_dir(tpl['nama'])
        changes = diff(ch.alur, read_json(os.path.join(src, 'alur.json')))
        if read(gaya_file(src, tpl['nama'])) != ch.gaya():
            changes.append({'key': f"pip-{tpl['nama']}.md", 'old': 'teks berbeda', 'new': ''})
    adapter = type(ch.adapter)
    return {'cfg': ch.cfg, 'alur': ch.alur, 'gaya': ch.gaya(), 'asal': ch.asal, 'template': tpl, 'diff': changes, 'archived': list_archived(ch),
            'file': os.path.relpath(gaya_file(ch.pdir, ch.alur['nama']), REPO),
            'requiredGates': [k for k, v in GATE_KEYS.items() if v in adapter.required_gates], 'canQa': adapter.can_qa}


# ---------- API keys ----------
def load_keys():
    try:
        with open(KEYS_FILE, encoding='utf-8') as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return
    if isinstance(data, dict):
        KEYS.update({k: v for k, v in data.items() if re.match(r'[A-Z][A-Z0-9_]{1,63}$', str(k)) and isinstance(v, str) and v})


def getkey(env):
    """A key saved on the web page, else the environment variable of the same name."""
    return KEYS.get(env) or os.environ.get(env) or None


def key_source(env):
    return 'web' if KEYS.get(env) else 'env' if os.environ.get(env) else None


def save_keys():
    os.makedirs(os.path.dirname(KEYS_FILE), mode=0o700, exist_ok=True)
    tmp = KEYS_FILE + '.tmp'
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)          # private from the first byte
    with os.fdopen(fd, 'w', encoding='utf-8') as fh:
        json.dump(KEYS, fh)
    os.replace(tmp, KEYS_FILE)


def set_key(env, value=None):
    """Saves (or, with no value, removes) one key. The value is never returned or logged."""
    if env not in KEY_NAMES:
        raise ApiError('Kunci tidak dikenal')
    with KEYS_LOCK:
        if value is None:
            KEYS.pop(env, None)
        else:
            value = str(value).strip()
            if not value or len(value) > 4096 or not value.isprintable() or ' ' in value:
                raise ApiError('Kunci tidak valid: satu baris, tanpa spasi')
            KEYS[env] = value
        try:
            save_keys()
        except OSError as e:
            raise ApiError(f'Kunci tidak bisa disimpan di {KEYS_FILE}: {e.strerror}', 500)


def config_state():
    return {'keys': [{'name': n, 'env': e, 'set': bool(getkey(e)), 'source': key_source(e)} for n, e in API_KEYS],
            'login': False, 'root': REPO, 'keysFile': KEYS_FILE,
            'gpu': {'url': GPU['url'], 'keySet': bool(getkey(GPU_KEY)), 'source': key_source(GPU_KEY)}}


# ---------- actions ----------
class Cancelled(Exception):
    pass


PROCS = {}                   # video id -> subprocess its job is waiting on, so "Batalkan" can stop it
JOB_CTX = threading.local()  # which video the current worker thread is working for


def track(proc):
    """Registers a subprocess of the current job so it can be killed on cancel."""
    vid = getattr(JOB_CTX, 'vid', None)
    if vid:
        PROCS[vid] = proc
        if JOBS.get(vid, {}).get('cancel'):
            stop(proc)
    return proc


def stop(proc):
    """Stops a job's subprocess and everything it started. INT first (Claude CLI ends its turn cleanly on INT, while TERM
    drops it), TERM after 5 seconds, KILL after 10."""
    if proc.poll() is not None:
        return
    try:
        os.killpg(proc.pid, signal.SIGINT)
    except OSError:
        proc.kill()

    def escalate(sig):
        if proc.poll() is None:
            try:
                os.killpg(proc.pid, sig)
            except OSError:
                pass
    threading.Timer(5, escalate, (signal.SIGTERM,)).start()
    threading.Timer(10, escalate, (signal.SIGKILL,)).start()


def check_cancel(job):
    if job.get('cancel'):
        raise Cancelled()


def cancel_job(vid):
    job = JOBS.get(vid)
    if not job or job.get('status') != 'running':
        raise ApiError('Tidak ada proses yang berjalan untuk video ini', 409)
    job['cancel'] = True
    write_log(job, 'Dibatalkan dari dashboard')
    proc = PROCS.get(vid)
    if proc:
        stop(proc)


def start_job(vid, kind, work):
    with LOCK:
        if JOBS.get(vid, {}).get('status') == 'running':
            raise ApiError('Masih ada proses yang berjalan untuk video ini', 409)
        job = JOBS[vid] = {'kind': kind, 'status': 'running', 'log': '', 'started': time.time()}
    job['file'] = new_log_file(video_dir(vid)[1], kind)

    def runner():
        JOB_CTX.vid = vid
        write_log(job, f'== mulai: {JOB_NAMES.get(kind, kind)}')
        try:
            work(job)
            check_cancel(job)
            if not job.get('streamed') and job['log']:       # QA hands over its output at the end
                write_log(job, job['log'])
            write_log(job, '== selesai')
            job['status'] = 'done'
        except Exception as e:                      # the message is shown in the browser
            if job.get('cancel'):                   # a killed subprocess also lands here
                write_log(job, '== dibatalkan')
                job['status'] = 'cancelled'
            else:
                traceback.print_exc()
                job['log'] += f'\n{e}'
                write_log(job, f'{e}')
                write_log(job, '== gagal')
                job['status'] = 'failed'
        finally:
            PROCS.pop(vid, None)

    threading.Thread(target=runner, daemon=True).start()


JOB_NAMES = {'qa': 'QA gerak', 'naskah': 'Naskah AI', 'blend': 'Preview otomatis'}
LOG_DIR = 'logs'              # inside the video folder: one file per run, never overwritten


def new_log_file(d, kind):
    folder = os.path.join(d, LOG_DIR)
    try:
        os.makedirs(folder, exist_ok=True)
        stem, n = f'{time.strftime("%Y%m%d-%H%M%S")}_{kind}', 1
        path = os.path.join(folder, stem + '.log')
        while os.path.exists(path):
            n += 1
            path = os.path.join(folder, f'{stem}_{n}.log')
        open(path, 'x').close()
        return path
    except OSError:
        return None                                  # a job still runs if its log cannot be written


def write_log(job, text):
    if not job.get('file'):
        return
    try:
        with open(job['file'], 'a', encoding='utf-8') as fh:
            fh.write(f'{time.strftime("%H:%M:%S")}  {text}\n')
    except OSError:
        pass


def job_log(job, text):
    """One progress line: kept in memory for the page and appended to the run's log file."""
    job['log'] = '\n'.join(((job.get('log') or '') + '\n' + text).strip().split('\n')[-200:])
    job['streamed'] = True
    write_log(job, text)


def read_logs(vid, d, limit=5):
    """The newest runs for a video, newest first, each with the tail of its text."""
    job = JOBS.get(vid) or {}
    out = []
    for path in sorted(glob.glob(os.path.join(d, LOG_DIR, '*.log')), key=os.path.getmtime, reverse=True)[:limit]:
        try:
            with open(path, 'rb') as fh:
                fh.seek(max(0, os.path.getsize(path) - 20000))
                text = fh.read().decode('utf-8', 'replace')
        except OSError:
            continue
        last = text.rstrip().rsplit('\n', 1)[-1]
        if job.get('file') == path and job.get('status') == 'running':
            status = 'running'
        else:                                        # no end marker: the dashboard stopped while it ran
            status = next((st for mark, st in (('== selesai', 'done'), ('== gagal', 'failed'), ('== dibatalkan', 'cancelled'))
                           if last.endswith(mark)), 'stopped')
        kind = os.path.basename(path)[:-4].split('_')[1:2]
        out.append({'file': os.path.basename(path), 'kind': kind[0] if kind else '', 'status': status,
                    'time': os.path.getmtime(path), 'text': text})
    return out


def save_script(vid, d, body):
    """A person's edit of the script. The old text is kept in script_versi/ and the video is marked as edited."""
    if JOBS.get(vid, {}).get('status') == 'running':
        raise ApiError('Tunggu proses yang sedang berjalan selesai dulu', 409)
    path = os.path.join(d, 'script.txt')
    if not os.path.isfile(path):
        raise ApiError('Belum ada naskah untuk diedit', 409)
    text = str(body.get('script') or '').replace('\r\n', '\n').strip()
    if not text:
        raise ApiError('Naskah tidak boleh kosong')
    if len(text) > 20000:
        raise ApiError('Naskah terlalu panjang (maks 20.000 karakter)')
    with WRITE:
        if body.get('mark') != digest(path):
            raise ApiError('Naskah berubah sejak halaman dibuka. Muat ulang dulu.', 409)
        old = read(path)
        if text == old.strip():
            return
        folder = os.path.join(d, 'script_versi')
        os.makedirs(folder, exist_ok=True)
        stamp, n = time.strftime('%Y%m%d-%H%M%S'), 1
        keep = os.path.join(folder, f'script_{stamp}.txt')
        while os.path.exists(keep):
            n += 1
            keep = os.path.join(folder, f'script_{stamp}_{n}.txt')
        shutil.copy2(path, keep)
        write_text(path, text + '\n')
        state = load_state(d)
        state['naskah_diedit'] = {'time': time.time()}
        state.setdefault('history', []).append({'gate': '1', 'decision': 'edited', 'time': time.time(), 'note': os.path.relpath(keep, d)})
        save_state(d, state)


def decide_gate(vid, ch, d, body):
    gate, decision = str(body.get('gate')), body.get('decision')
    if gate not in ch.adapter.gates or decision not in ('approved', 'rejected'):
        raise ApiError('Gerbang atau keputusan tidak dikenal')
    info = inspect(vid, ch, d, detail=True)
    detail = info['gateDetail'][gate]
    # Gates open in order: a locked gate accepts neither approval nor rejection.
    order = ch.adapter.gates
    locked = [n for n in order[:order.index(gate)] if info['gates'][n] != 'approved']
    if locked:
        raise ApiError(f'Gerbang ini terkunci: setujui Gerbang {GATE_NAMES[locked[0]]} dulu', 409)
    if not detail['ready']:
        raise ApiError('Bahan untuk gerbang ini belum ada', 409)
    if body.get('mark') != detail['mark']:
        raise ApiError('Berkas berubah sejak halaman dibuka. Muat ulang dan periksa lagi.', 409)
    note = str(body.get('note') or '').strip()[:2000]
    if decision == 'rejected' and not note:
        raise ApiError('Tulis alasan penolakan')
    if decision == 'approved':
        if sorted(body.get('checked') or []) != list(range(len(info['checklists'][gate]))):
            raise ApiError('Centang semua butir sebelum menyetujui')
        if detail['blockers']:
            raise ApiError('Belum bisa disetujui: ' + ', '.join(detail['blockers']), 409)
    state = load_state(d)
    record = {'decision': decision, 'mark': detail['mark'], 'note': note, 'time': time.time()}
    state.setdefault('gates', {})[gate] = record
    state.setdefault('history', []).append(dict(record, gate=gate))
    save_state(d, state)
    if gate == '1' and decision == 'approved' and ch.adapter.can()['agent']:
        try:                                     # the approval stands even if the chain cannot start
            start_blend_agent(vid, ch, d, render=True)
        except (ApiError, RuntimeError) as e:
            JOBS[vid] = {'kind': 'blend', 'status': 'failed', 'log': f'Preview otomatis tidak dimulai: {e}', 'started': time.time()}


# ---------- friend's GPU render service ----------
def gpu_url(url):
    """The service's base URL: plain http, a Tailscale IPv4 address, a port, nothing else."""
    u = urlparse(str(url or '').strip())
    try:
        ip = ipaddress.ip_address(u.hostname or '')
    except ValueError:
        raise ApiError('Alamat harus IPv4 Tailscale, misalnya http://100.x.y.z:8765')
    if u.scheme != 'http' or u.username or u.password or u.query or u.fragment or u.path not in ('', '/') \
            or not u.port or ip.version != 4 or ip not in ipaddress.ip_network('100.64.0.0/10'):
        raise ApiError('Alamat harus http://<IPv4 Tailscale>:<port> tanpa path, misalnya http://100.x.y.z:8765')
    return f'http://{ip}:{u.port}'


def gpu_config(body):
    with GPU_LOCK:
        if 'url' in body:
            url = gpu_url(body['url'])
            if url != GPU['url']:
                set_key(GPU_URL_KEY, url)
                GPU['url'] = url
        if body.get('clearKey'):
            set_key(GPU_KEY)
        key = str(body.get('key') or '').strip()
        if key:
            if len(key) > 512 or not key.isprintable():
                raise ApiError('Kunci tidak valid')
            set_key(GPU_KEY, key)


def gpu_call(path, data=None, timeout=30):
    """One request to the service. Never retried: a repeated upload could start a second job."""
    if not GPU['url']:
        raise ApiError('Alamat GPU teman belum diisi di Konfigurasi', 409)
    key = getkey(GPU_KEY)
    if not key:
        raise ApiError('Kunci render GPU teman belum diisi di Konfigurasi', 409)
    headers = {'X-Render-Key': key}
    if data is not None:
        headers.update({'Content-Type': 'application/octet-stream', 'Content-Length': str(len(data))})
    opener = build_opener(ProxyHandler({}))           # private address: never through an environment proxy
    try:
        r = opener.open(Request(GPU['url'] + path, data=data, headers=headers, method='POST' if data is not None else 'GET'),
                        timeout=timeout)
        return r.status, r.headers, r.read(GPU_MAX + 1)
    except HTTPError as e:
        text = e.read(2000).decode('utf-8', 'replace').strip()
        meaning = {401: 'kunci salah', 403: 'alamat (Host) tidak cocok', 409: 'hasil belum siap',
                   503: 'layanan teman sedang berhenti'}.get(e.code, '')
        raise ApiError(f'Layanan GPU teman menjawab {e.code}{f" ({meaning})" if meaning else ""}: {text[:300]}', 502)
    except (URLError, OSError) as e:
        raise ApiError(f'Layanan GPU teman tidak bisa dihubungi ({getattr(e, "reason", e)}). '
                       'Cek Tailscale dan minta teman menyalakan layanannya.', 502)


def gpu_status():
    _, _, raw = gpu_call('/api/status')
    try:
        return json.loads(raw)
    except ValueError:
        raise ApiError('Jawaban status dari layanan GPU teman bukan JSON', 502)


def gpu_blends(d):
    out = []
    for p in sorted(glob.glob(os.path.join(d, '**', '*.blend'), recursive=True)):
        r = rel(d, p)
        if not r.startswith(('packages/', 'gpu_renders/')) and os.path.isfile(p):
            out.append({'file': r, 'size': os.path.getsize(p)})
    return out[:50]


def gpu_upload(vid, d, body):
    target = os.path.realpath(os.path.join(d, str(body.get('file') or '')))
    if not target.startswith(os.path.realpath(d) + os.sep) or not target.endswith('.blend') or not os.path.isfile(target):
        raise ApiError('Pilih file .blend dari folder video ini')
    try:
        frame = int(body.get('frame'))
    except (TypeError, ValueError):
        raise ApiError('Frame harus angka')
    if not 0 <= frame <= 1048574:
        raise ApiError('Frame harus 0–1048574')
    mode, end, fps = ('animation' if body.get('mode') == 'animation' else 'png'), frame, None
    if mode == 'animation':
        try:
            end, fps = int(body.get('end')), int(body.get('fps'))
        except (TypeError, ValueError):
            raise ApiError('Frame akhir dan FPS harus angka')
        if not frame <= end <= 1048574 or end - frame + 1 > 1000:
            raise ApiError('Frame akhir tidak boleh sebelum frame awal, maksimal 1000 frame per animasi')
        if not 1 <= fps <= 60:
            raise ApiError('FPS harus 1–60')
    if not 12 <= os.path.getsize(target) <= GPU_MAX:
        raise ApiError('File .blend harus 12 byte sampai 256 MiB')
    with open(target, 'rb') as fh:
        data = fh.read()
    if not data.startswith(b'BLENDER'):
        raise ApiError('File .blend terkompresi. Simpan ulang dengan Compress mati (File → Save As → Compress).')
    with GPU_LOCK:
        job = (gpu_status() or {}).get('job') or {}
        if job.get('state') in ('uploading', 'waiting', 'rendering'):
            raise ApiError(f'Layanan teman masih punya pekerjaan ({job.get("state")}). Tunggu sampai selesai atau ditolak.', 409)
        last = GPU['last']
        if job.get('state') == 'done' and last and not last.get('downloaded'):
            raise ApiError('Hasil render sebelumnya belum diunduh. Unduh PNG-nya dulu di halaman video itu.', 409)
        query = f'frame={frame}' if mode == 'png' else f'mode=animation&frame={frame}&end={end}&fps={fps}'
        _, _, raw = gpu_call(f'/api/upload?{query}', data=data, timeout=600)
        GPU['last'] = {'vid': vid, 'downloaded': False}
    try:
        answer = json.loads(raw)
    except ValueError:
        answer = {}
    state = load_state(d)
    state['gpu'] = {'file': rel(d, target), 'mode': mode, 'frame': frame, 'end': end, 'fps': fps, 'time': time.time(), 'downloaded': False,
                    'id': (answer.get('job') or answer).get('id') if isinstance(answer, dict) else None}
    save_state(d, state)


def gpu_download(d):
    state = load_state(d)
    sent = state.get('gpu')
    if not sent:
        raise ApiError('Video ini belum mengirim render ke GPU teman', 409)
    job = (gpu_status() or {}).get('job') or {}
    if sent.get('id') and job.get('id') and job['id'] != sent['id']:
        raise ApiError('Pekerjaan terakhir di layanan teman bukan milik video ini', 409)
    if job.get('state') != 'done':
        raise ApiError(f'Render belum selesai (status: {job.get("state") or "tidak ada"})', 409)
    _, headers, raw = gpu_call('/api/result', timeout=120)
    video = sent.get('mode') == 'animation'
    if video:
        if headers.get_content_type() != 'video/mp4' or raw[4:8] != b'ftyp':
            raise ApiError('Hasil dari layanan teman bukan MP4 yang valid. Pastikan panel Alvin sudah direstart ke versi baru.', 502)
    elif headers.get_content_type() != 'image/png' or not raw.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ApiError('Hasil dari layanan teman bukan PNG yang valid', 502)
    if len(raw) > GPU_MAX:
        raise ApiError('Hasil dari layanan teman terlalu besar', 502)
    if headers.get('Content-Length') and int(headers['Content-Length']) != len(raw):
        raise ApiError('Unduhan terputus; coba unduh lagi', 502)
    folder = os.path.join(d, 'gpu_renders')
    os.makedirs(folder, exist_ok=True)
    stem = re.sub(r'[^A-Za-z0-9._-]+', '_', os.path.splitext(os.path.basename(sent['file']))[0]) or 'render'
    tag = f'{stem}_f{sent["frame"]:04d}' + (f'-{sent["end"]:04d}' if video else '')
    ext = '.mp4' if video else '.png'
    out, n = os.path.join(folder, tag + ext), 1
    while os.path.exists(out):                                     # never overwrite an earlier result
        n += 1
        out = os.path.join(folder, f'{tag}_{n}{ext}')
    with open(out, 'xb') as fh:
        fh.write(raw)
    sent['downloaded'] = True
    save_state(d, state)
    with GPU_LOCK:
        if GPU['last'] and GPU['last'].get('downloaded') is False:
            GPU['last']['downloaded'] = True
    return rel(d, out)


# ---------- new script (manual or AI) ----------
def create_video(slug, body):
    """A new video folder with a script: typed by hand, or written by Claude in the background."""
    ch = channel(slug)
    judul = str(body.get('judul') or '').strip()
    name = re.sub(r'[^a-z0-9]+', '-', judul.lower()).strip('-')[:40].strip('-')
    if len(name) < 2:
        raise ApiError('Isi judul video (huruf atau angka)')
    mode = body.get('mode')
    llm = str(body.get('llm') or ch.alur.get('starter', {}).get('llm') or 'claude')
    if llm not in LLMS:
        raise ApiError('Model AI tidak dikenal')
    naskah = str(body.get('naskah') or '').replace('\r\n', '\n').strip()
    topik = str(body.get('topik') or '').strip()[:1000]
    if mode == 'manual' and not naskah:
        raise ApiError('Tulis naskahnya')
    if mode not in ('manual', 'ai'):
        raise ApiError('Pilih manual atau AI')
    if len(naskah) > 20000:
        raise ApiError('Naskah terlalu panjang (maks 20.000 karakter)')
    sub = 'projects' if ch.adapter.patterns != ('*',) else ''    # legacy rickstyle folders keep videos in projects/
    with WRITE:
        if mode == 'ai':
            drafts = sum(1 for v, (c, d) in video_dirs({slug: ch}).items() if inspect(v, c, d)['draft'])
            if drafts >= ch.cfg.get('batas_draf', 10):
                raise ApiError(f'Sudah ada {drafts} naskah yang belum diputuskan (batas {ch.cfg.get("batas_draf", 10)}). '
                               'Putuskan sebagian dulu atau naikkan batas di Pengaturan.', 409)
        d = os.path.join(ch.adapter.root, sub, name)
        if os.path.exists(d):
            raise ApiError(f'Folder {name} sudah ada. Pakai judul lain.', 409)
        os.makedirs(d)
        if mode == 'manual':
            write_text(os.path.join(d, 'script.txt'), naskah + '\n')
    vid = slug + SEP + (sub + SEP if sub else '') + name
    if mode == 'ai':
        state = load_state(d)
        state['naskah_ai'] = {'judul': judul, 'topik': topik, 'llm': llm}     # kept so a failed run can be retried
        save_state(d, state)
        start_job(vid, 'naskah', lambda job: ai_script(ch, d, judul, topik, job, llm))
    return vid


def retry_script(vid, ch, d, body):
    ask = load_state(d).get('naskah_ai')
    if not ask:
        raise ApiError('Video ini tidak dibuat dengan AI', 409)
    if os.path.exists(os.path.join(d, 'script.txt')):
        raise ApiError('Naskah sudah ada', 409)
    llm = str(body.get('llm') or ask.get('llm') or 'claude')
    if llm not in LLMS:
        raise ApiError('Model AI tidak dikenal')
    start_job(vid, 'naskah', lambda job: ai_script(ch, d, ask['judul'], ask.get('topik', ''), job, llm))


def ask_claude(system, ask):
    try:
        import anthropic
    except ImportError:
        raise RuntimeError('Paket anthropic belum terpasang. Jalankan: pip install anthropic, lalu restart dashboard.')
    try:
        key = getkey('ANTHROPIC_API_KEY')
        client = anthropic.Anthropic(api_key=key) if key else anthropic.Anthropic()      # no key: ant auth login profile
        resp = client.beta.messages.create(
            model=AI_MODEL, max_tokens=16000, output_config={'effort': 'medium'},
            betas=['server-side-fallback-2026-07-01'], fallbacks='default',
            system=system, messages=[{'role': 'user', 'content': ask}])
    except anthropic.AuthenticationError:
        raise RuntimeError('Kredensial Claude ditolak. Periksa kunci di Konfigurasi → Kunci API.')
    except anthropic.RateLimitError:
        raise RuntimeError('Batas pemakaian Claude API tercapai. Coba lagi nanti.')
    except anthropic.APIStatusError as e:
        raise RuntimeError(f'Claude API menjawab {e.status_code}: {e.message}')
    except anthropic.APIConnectionError:
        raise RuntimeError('Tidak bisa menghubungi Claude API. Periksa koneksi internet.')
    except anthropic.AnthropicError as e:
        raise RuntimeError(f'Kunci Claude belum diisi: isi di Konfigurasi → Kunci API, atau jalankan ant auth login. ({e})')
    if resp.stop_reason == 'refusal':
        raise RuntimeError('Claude menolak menulis naskah ini. Ubah judul atau topiknya.')
    if resp.stop_reason == 'max_tokens':
        raise RuntimeError('Naskah dari Claude terpotong. Coba lagi.')
    return ''.join(b.text for b in resp.content if b.type == 'text').strip()


def gemini_get(path, key):
    req = Request(GEMINI_BASE + path, headers={'x-goog-api-key': key})
    with urlopen(req, timeout=30) as r:
        return json.load(r)


def gemini_pick(key):
    """(chosen model id, all text models the key can use). The newest stable Flash wins: cheap and good enough for scripts."""
    stamp = hashlib.sha1(key.encode()).hexdigest()[:10]
    hit = GEMINI_CACHE.get(stamp)
    if hit and time.time() - hit[0] < 600:
        return hit[1], hit[2]
    models, token = [], ''
    for _ in range(5):
        data = gemini_get('/models?pageSize=1000' + (f'&pageToken={quote(token)}' if token else ''), key)
        models += data.get('models', [])
        token = data.get('nextPageToken')
        if not token:
            break
    skip = re.compile(r'image|tts|audio|live|embed|vision|robotics|computer|imagen|veo|aqa|learnlm|gemma|banana|lite', re.I)
    ids = [m['name'].split('/', 1)[-1] for m in models
           if 'generateContent' in m.get('supportedGenerationMethods', []) and m['name'].split('/', 1)[-1].startswith('gemini')
           and not skip.search(m['name'])]

    def rank(i):
        version = tuple(float(x) for x in re.findall(r'\d+(?:\.\d+)?', i)) or (0,)
        return ('flash' in i, not re.search(r'preview|exp', i), version)
    ids.sort(key=rank, reverse=True)
    choice = os.environ.get('GEMINI_MODEL') or (ids[0] if ids else None)
    GEMINI_CACHE[stamp] = (time.time(), choice, ids)
    return choice, ids


def ask_gemini(system, ask):
    key = getkey('GEMINI_API_KEY')
    if not key:
        raise RuntimeError('Kunci Gemini belum diisi. Buat kunci di Google AI Studio, lalu isi di Konfigurasi → Kunci API. '
                           '(Langganan Google AI Pro tidak mencakup API.)')
    body = json.dumps({'systemInstruction': {'parts': [{'text': system}]},
                       'contents': [{'role': 'user', 'parts': [{'text': ask}]}]}).encode()
    try:
        model, available = gemini_pick(key)
    except HTTPError as e:
        raise RuntimeError(f'Gemini API menjawab {e.code} saat mencari model yang tersedia'
                           f'{" (kunci ditolak)" if e.code in (400, 401, 403) else ""}. Periksa kunci di Konfigurasi.')
    except (URLError, OSError, ValueError) as e:
        raise RuntimeError(f'Tidak bisa menghubungi Gemini API ({getattr(e, "reason", e)}).')
    if not model:
        raise RuntimeError('Kunci Gemini ini tidak punya model teks yang bisa dipakai. Periksa kunci dan akunmu di Google AI Studio.')
    # Overload (503) is usually brief: retry the same model with a pause, then try the next-best model. Only
    # overload-type errors are retried; a request that was refused or invalid is reported at once.
    candidates = [model] + [m for m in available if m != model][:2]
    data, overloaded = None, []
    for model in candidates:
        for attempt in range(3):
            url = f'{GEMINI_BASE}/models/{quote(model, safe="")}:generateContent'
            req = Request(url, data=body, method='POST', headers={'Content-Type': 'application/json', 'x-goog-api-key': key})
            try:
                with urlopen(req, timeout=180) as r:
                    data = json.load(r)
                break
            except HTTPError as e:
                detail = ''
                try:
                    detail = json.loads(e.read(4000)).get('error', {}).get('message', '')
                except ValueError:
                    pass
                if e.code in (500, 503, 504):
                    if attempt < 2:
                        time.sleep(3 * (attempt + 1) ** 2)            # 3 s, then 12 s
                        continue
                    overloaded.append(model)
                    break
                hint = {400: 'permintaan ditolak', 401: 'kunci ditolak', 403: 'kunci tidak punya izin atau wilayah tidak didukung',
                        404: f'model "{model}" tidak ditemukan; model yang tersedia untuk kuncimu: {", ".join(available[:8]) or "tidak ada"}. '
                             'Set GEMINI_MODEL untuk memilih salah satunya',
                        429: 'batas pemakaian atau kuota habis'}.get(e.code, '')
                raise RuntimeError(f'Gemini API menjawab {e.code}{f" ({hint})" if hint else ""}. {detail[:300]}')
            except (URLError, OSError, ValueError) as e:
                raise RuntimeError(f'Tidak bisa menghubungi Gemini API ({getattr(e, "reason", e)}).')
        if data is not None:
            break
    if data is None:
        raise RuntimeError(f'Server Gemini sedang kelebihan permintaan: sudah dicoba 3 kali pada {", ".join(overloaded)}. '
                           'Biasanya sementara, coba lagi beberapa menit lagi, atau pilih Claude di dialog + Naskah.')
    if (data.get('promptFeedback') or {}).get('blockReason'):
        raise RuntimeError(f'Gemini menolak permintaan ({data["promptFeedback"]["blockReason"]}). Ubah judul atau topiknya.')
    cand = (data.get('candidates') or [{}])[0]
    if cand.get('finishReason') not in (None, 'STOP'):
        raise RuntimeError(f'Gemini berhenti sebelum naskah utuh ({cand.get("finishReason")}). Coba lagi.')
    return ''.join(p.get('text', '') for p in (cand.get('content') or {}).get('parts', []) if not p.get('thought')).strip()


# Agent CLIs that run on this computer with the owner's own login (subscription), for scripts and for the Blender agent.
# Antigravity is not here: it is a desktop app with no headless mode the dashboard could drive.
AGENT_CLIS = {
    'claude_cli': ('Claude CLI', 'claude', 'jalankan claude di terminal untuk login'),
    'codex': ('Codex CLI', 'codex', 'jalankan codex login di terminal'),
    'gemini_cli': ('Gemini CLI', 'gemini', 'pasang dengan npm i -g @google/gemini-cli lalu jalankan gemini untuk login'),
}


def cli_bin(kind):
    label, name, hint = AGENT_CLIS[kind]
    path = shutil.which(name) or next((p for p in (os.path.expanduser(f'~/.local/bin/{name}'),) if os.access(p, os.X_OK)), None)
    if not path:
        raise RuntimeError(f'{label} tidak ditemukan. Pasang dan login dulu ({hint}), lalu restart dashboard.')
    return path


def claude_bin():
    return cli_bin('claude_cli')


def ask_cli(kind, system, ask):
    """One agent CLI in non-interactive mode with no tools: plain text in, text out, billed to the owner's subscription."""
    label, _, hint = AGENT_CLIS[kind]
    out_file = None
    if kind == 'claude_cli':
        cmd, stdin = [claude_bin(), '-p', '--tools', '', '--system-prompt', system, '--no-session-persistence',
                      '--disable-slash-commands', '--strict-mcp-config', '--output-format', 'text'], ask
        if os.environ.get('CLAUDE_CLI_MODEL'):
            cmd += ['--model', os.environ['CLAUDE_CLI_MODEL']]
    elif kind == 'codex':
        fd, out_file = tempfile.mkstemp(prefix='ainimate-', suffix='.txt')
        os.close(fd)
        cmd, stdin = [cli_bin('codex'), 'exec', '--skip-git-repo-check', '--ephemeral', '--sandbox', 'read-only', '--color', 'never',
                      '-C', tempfile.gettempdir(), '-o', out_file, '-'], f'{system}\n\n---\n\n{ask}'
    else:
        cmd, stdin = [cli_bin('gemini_cli'), '-p', f'{system}\n\n---\n\n{ask}'], ''
    proc = track(subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                  cwd=tempfile.gettempdir(), start_new_session=True))
    try:
        out, err = proc.communicate(stdin, timeout=600)
        if proc.returncode != 0:
            raise RuntimeError(f'{label} gagal ({proc.returncode}): {(err or out).strip()[-400:] or "tanpa pesan"}. '
                               f'Cek apakah sudah login ({hint}).')
        if out_file:
            out = read(out_file)
        return out.strip()
    except subprocess.TimeoutExpired:
        stop(proc)
        raise RuntimeError(f'{label} terlalu lama menjawab (10 menit). Coba lagi.')
    finally:
        if out_file and os.path.exists(out_file):
            os.remove(out_file)


LLMS = {'claude': ask_claude, 'gemini': ask_gemini,
        **{k: (lambda system, ask, k=k: ask_cli(k, system, ask)) for k in AGENT_CLIS}}


BLEND_PROMPT = """Kamu menyiapkan satu video Rickstyle sampai file .blend, di folder repo ini (rickstyle/).
Wajib baca dulu CLAUDE.md, RULEBOOK.md, docs/04_PIPELINE.md dan docs/11_BLENDER_AND_GPU_SETUP.md, lalu ikuti semuanya.

Video: {name}
Folder video: {rel}
Naskah yang SUDAH disetujui: {rel}/script.txt (jangan diubah).

Kerjakan berurutan, di dalam folder video itu (jangan menyentuh video lain):
1. Rancang kru karakter dan dunia sesuai gaya terkunci (atau seri, kalau folder ini bagian seri). Tulis rencana singkat di {rel}/timeline.md.
2. Buat cast, dunia, dan story (new_project.py, build_toon.py, story.js) sesuai pipeline. Pakai suara yang sudah ada di folder video; kalau belum ada suara, pakai penghitung waktu dari naskah dan CATAT di timeline.md bahwa suara belum dibuat.
3. Ekspor data adegan untuk Blender (blender/export.mjs) dan bangun scene.py (blender/build.py). Di Linux Edge/Brave mungkin tidak ada: pakai Chromium/Chrome yang terpasang atau sesuaikan skrip di salinan folder video, bukan di engine bersama.
4. Jalankan Blender (blender ada di PATH) secara headless untuk menyusun adegan, lalu simpan satu file .blend TANPA kompresi di {rel}/blender/scene.blend (bpy.ops.wm.save_as_mainfile(filepath=..., compress=False)). Ukuran maksimal 256 MiB. Render satu still dari tengah tiap shot untuk memeriksa, simpan di {rel}/stills/.
5. SELURUH ANIMASI WAJIB tersimpan di dalam scene.blend sebagai keyframe, karena laptop perender hanya membuka file .blend itu dan merender rentang frame, dengan auto-scripts, compositor, dan sequencer DIMATIKAN:
   - Tidak boleh bergantung pada handler frame_change, driver Python, atau skrip saat dibuka. Kamera, transform, visibilitas, dan pergantian gambar kartu karakter semuanya keyframe asli (misalnya hide_render per kartu, atau image sequence).
   - Semua gambar/tekstur di-pack ke dalam .blend (bpy.ops.file.pack_all), tanpa cache eksternal.
   - Render engine Cycles, 30 FPS, resolusi 540x960 untuk preview, samples serendah yang masih layak (16-32) supaya selesai di bawah 60 menit. Set scene.frame_start dan frame_end.
   - Verifikasi: buka ulang scene.blend dengan `blender -b scene.blend --disable-autoexec` dan render 3 frame yang berjauhan; hasilnya harus berbeda dan benar. Kalau tidak, perbaiki.
   Lalu tulis {rel}/blender/animation.json berisi {{"frame": 1, "end": N, "fps": 30}}.
6. Tulis ringkasan akhir: apa yang sudah jadi, apa yang belum, dan perintah untuk mengulang.

Aturan keras:
- Jangan memanggil API berbayar (ElevenLabs, Higgsfield, dsb.) dan jangan membuat akun atau mengunggah apa pun.
- Jangan menulis di luar folder video kecuali file sementara di /tmp. Jangan mengubah engine bersama (kit/, tools/, blender/parts/) tanpa menyebut alasannya di ringkasan.
- Jangan menghapus berkas yang sudah ada; versi baru diberi akhiran _v2, _v3.
- Kalau terhalang (alat tidak ada, ekspor gagal), berhenti dan jelaskan persis apa yang kurang. Jangan berpura-pura berhasil.
"""


def agent_command(kind, root, prompt):
    """The command line for one agent CLI working with tools inside root, plus a parser turning each output line into
    (log lines, final summary or None, error or None). Every CLI gets the same prompt and the same hard rules."""
    if kind == 'claude_cli':
        cmd = [claude_bin(), '-p', '--output-format', 'stream-json', '--verbose', '--no-session-persistence',
               '--tools', 'Read,Write,Edit,Bash,Glob,Grep', '--permission-mode', 'acceptEdits',
               '--allowedTools', 'Read', 'Write', 'Edit', 'Glob', 'Grep', 'Bash',
               '--disallowedTools', 'Bash(sudo *)', 'Bash(rm -rf *)', 'Bash(curl *)', 'Bash(wget *)', 'Bash(git push*)', 'Bash(ssh *)']
        if os.environ.get('CLAUDE_CLI_MODEL'):
            cmd += ['--model', os.environ['CLAUDE_CLI_MODEL']]

        def parse(ev):
            lines = []
            if ev.get('type') == 'assistant':
                for blk in ev.get('message', {}).get('content', []):
                    if blk.get('type') == 'text' and blk.get('text', '').strip():
                        lines.append(blk['text'].strip()[:400])
                    elif blk.get('type') == 'tool_use':
                        arg = blk.get('input', {})
                        lines.append(f'→ {blk.get("name")}: {str(arg.get("command") or arg.get("file_path") or arg.get("pattern") or "")[:160]}')
            elif ev.get('type') == 'result':
                final = str(ev.get('result') or '')
                return lines, final, final[:400] if ev.get('is_error') else None
            return lines, None, None
        return cmd, prompt, parse
    if kind == 'codex':
        # workspace-write: Codex may write inside the Rickstyle folder and /tmp only. CODEX_SANDBOX=danger-full-access lifts
        # that when Blender or a browser cannot run inside the sandbox.
        cmd = [cli_bin('codex'), 'exec', '--json', '--skip-git-repo-check', '--color', 'never', '-C', root,
               '--sandbox', os.environ.get('CODEX_SANDBOX', 'workspace-write'), '--add-dir', tempfile.gettempdir(), '-']
        if os.environ.get('CODEX_MODEL'):
            cmd += ['-m', os.environ['CODEX_MODEL']]

        def parse(ev):
            t, item = ev.get('type', ''), ev.get('item') or {}
            if t == 'item.completed' and item.get('type') == 'agent_message':
                return [str(item.get('text', '')).strip()[:400]], str(item.get('text', '')), None
            if t == 'item.started' and item.get('type') == 'command_execution':
                return [f'→ Bash: {str(item.get("command", ""))[:160]}'], None, None
            if t == 'item.completed' and item.get('type') == 'file_change':
                return [f'→ Edit: {", ".join(c.get("path", "") for c in item.get("changes", []))[:160]}'], None, None
            if t in ('turn.failed', 'error'):
                msg = (ev.get('error') or {}).get('message') if t == 'turn.failed' else ev.get('message')
                return [], None, str(msg or t)[:400]
            return [], None, None
        return cmd, prompt, parse
    cmd = [cli_bin('gemini_cli'), '--yolo', '-p', prompt]
    return cmd, '', None                    # plain text output: every line goes to the log


def run_blend_agent(vid, ch, d, job):
    """Runs the pipeline's agent CLI headless in the Rickstyle repo to build the scene and save scene.blend."""
    root = ch.adapter.root
    rel = os.path.relpath(d, root)
    kind = ch.alur.get('proses', {}).get('agen') or 'claude_cli'
    label = AGENT_CLIS[kind][0]
    cmd, stdin, parse = agent_command(kind, root, BLEND_PROMPT.format(name=os.path.basename(d), rel=rel))
    proc = track(subprocess.Popen(cmd, cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                  start_new_session=True))
    proc.stdin.write(stdin)
    proc.stdin.close()
    deadline, final, error = time.time() + 3 * 3600, '', None

    def push(text):
        job_log(job, text)
    push(f'{label} bekerja di folder {rel}')

    killer = threading.Timer(3 * 3600, stop, [proc])
    killer.start()
    try:
        for raw in proc.stdout:
            if not raw.strip():
                continue
            try:
                ev = json.loads(raw) if parse else None
            except ValueError:
                ev = None
            if not isinstance(ev, dict):
                push(raw.strip()[:300])
                continue
            lines, last, err = parse(ev)
            for line in lines:
                if line:
                    push(line)
            final = last if last is not None else final
            error = err or error
        proc.wait()
    finally:
        killer.cancel()
        stop(proc)
    if time.time() > deadline:
        raise RuntimeError('Melebihi batas waktu 3 jam.')
    if error:
        raise RuntimeError(f'{label} berhenti dengan galat: {error}')
    if proc.returncode not in (0, None):
        raise RuntimeError(f'{label} gagal ({proc.returncode}). Cek apakah sudah login ({AGENT_CLIS[kind][2]}).')
    blend = os.path.join(d, 'blender', 'scene.blend')
    ok = os.path.isfile(blend)
    push(f'{"File .blend siap: " + rel + "/blender/scene.blend" if ok else "Selesai, tetapi scene.blend belum ada. Baca ringkasan agen di atas."}')
    if final:
        push(final[:1500])
    if not ok:
        raise RuntimeError('Agen selesai tanpa membuat blender/scene.blend. Lihat ringkasan di log, lalu tekan Ulangi.')


def gpu_render_preview(vid, d, job):
    """After the agent: send scene.blend to the friend's GPU, wait for the host's approval and the render, download the PNG."""
    def push(text):
        job_log(job, text)
    if not GPU['url'] or not getkey(GPU_KEY):
        raise RuntimeError('Alamat atau kunci GPU teman belum diisi di Konfigurasi. Isi dulu, lalu tekan Ulangi.')
    try:
        with open(os.path.join(d, 'blender', 'animation.json'), encoding='utf-8') as fh:
            anim = json.load(fh)
        frame, end, fps = int(anim['frame']), int(anim['end']), int(anim.get('fps') or 30)
    except (OSError, ValueError, KeyError, TypeError):
        raise RuntimeError('blender/animation.json tidak ada atau rusak: tidak tahu rentang frame animasi. Kirim manual lewat panel Render GPU teman.')
    if end - frame + 1 > 1000:
        push(f'Animasi {end - frame + 1} frame melebihi batas 1000: preview hanya 1000 frame pertama.')
        end = frame + 999
    gpu_upload(vid, d, {'file': 'blender/scene.blend', 'mode': 'animation', 'frame': frame, 'end': end, 'fps': fps})
    push(f'Terkirim ke GPU teman (frame {frame}-{end}, {fps} FPS). Menunggu Alvin menyetujui render…')
    deadline, shown = time.time() + 2 * 3600, None
    while time.time() < deadline:
        for _ in range(10):
            time.sleep(1)
            if job.get('cancel'):
                push('Berhenti menunggu. Render di laptop teman tidak ikut dibatalkan; hentikan dari panelnya bila perlu.')
                raise Cancelled()
        remote = (gpu_status() or {}).get('job') or {}
        st = remote.get('state')
        if st == 'done':
            push(f'Render selesai. Tersimpan: {gpu_download(d)}')
            return
        if st not in ('uploading', 'waiting', 'rendering', None):
            raise RuntimeError(f'Render GPU berhenti dengan status "{st}" {remote.get("message") or ""}. '
                               'Alvin bisa melanjutkannya dari panelnya; setelah selesai, unduh lewat panel Render GPU teman.')
        step = (st, remote.get('phase'), (remote.get('completed_frames') or 0) // 50)
        if st == 'rendering' and step != shown:
            shown = step
            push(f'{remote.get("phase") or st}: {remote.get("completed_frames", 0)}/{remote.get("frame_count", "?")} frame')
    raise RuntimeError('Menunggu render GPU lebih dari 2 jam. Cek manual di panel Render GPU teman.')


def start_blend_agent(vid, ch, d, render=True):
    """The automatic preview chain: agent builds scene.blend, the friend's GPU renders it, the preview lands in gpu_renders/.
    Started when the script gate is approved; Ulangi starts it again and skips the agent when scene.blend already exists."""
    info = inspect(vid, ch, d)
    if not ch.adapter.can()['agent']:
        raise ApiError('Pipeline workspace ini tidak punya tahap Blender', 409)
    if info['gates']['1'] != 'approved':
        raise ApiError('Setujui Gerbang Naskah dulu: agen bekerja dari naskah yang sudah disetujui', 409)
    ready = os.path.isfile(os.path.join(d, 'blender', 'scene.blend')) and os.path.isfile(os.path.join(d, 'blender', 'animation.json'))
    if not ready:
        cli_bin(ch.alur.get('proses', {}).get('agen') or 'claude_cli')

    def work(job):
        if ready:
            job_log(job, 'blender/scene.blend sudah ada: agen dilewati, langsung dikirim ke GPU teman.')
        else:
            run_blend_agent(vid, ch, d, job)
        if render:
            gpu_render_preview(vid, d, job)
    start_job(vid, 'blend', work)


def ai_script(ch, d, judul, topik, job, llm):
    system = (f'Kamu penulis naskah video pendek untuk channel "{ch.name}". Tema channel: {ch.cfg.get("tema") or "-"}. '
              f'Bahasa naskah: {ch.cfg.get("bahasa", "id")}.\n\nPanduan gaya channel:\n{ch.gaya()}')
    ask = (f'Tulis satu naskah baru berjudul "{judul}".' + (f' Topik dan catatan: {topik}' if topik else '') +
           '\nTulis hanya teks naskah yang akan dibacakan, tanpa judul, catatan, atau format markdown. '
           'Ikuti panduan gaya, termasuk panjang durasinya.')
    job_log(job, f'Model: {optionlabel(llm)}')
    job_log(job, f'Judul: {judul}' + (f' | topik: {topik}' if topik else ''))
    job_log(job, 'Permintaan dikirim, menunggu jawaban…')
    text = LLMS[llm](system, ask)
    check_cancel(job)                                 # an API answer that arrives after "Batalkan" is not saved
    if not text:
        raise RuntimeError('Model tidak mengembalikan naskah. Coba lagi.')
    path = os.path.join(d, 'script.txt')
    if os.path.exists(path):
        raise RuntimeError('script.txt sudah ada; naskah AI tidak ditulis supaya tidak menimpa')
    write_text(path, text + '\n')
    facts = os.path.join(d, 'facts.md')
    if not os.path.exists(facts):
        write_text(facts, '# Sumber fakta\n\nNaskah ini ditulis AI tanpa pencarian web. Cek setiap fakta dan angka, '
                          'lalu tulis sumbernya di sini sebelum menyetujui Gerbang Naskah.\n')
    job_log(job, f'Naskah diterima: {len(text.split())} kata. Disimpan ke script.txt.')


def optionlabel(llm):
    return next((n for k, n in OPTIONS['llm'] if k == llm), llm)


def delete_draft(vid, ch, d):
    """Moves a video folder to archives/dashboard-dihapus/<channel>/. Nothing is erased: Pengaturan → Arsip video moves it back."""
    info = inspect(vid, ch, d)
    if not info['canDelete']:
        raise ApiError('Video yang sedang diproses tidak bisa diarsipkan; batalkan prosesnya dulu', 409)
    real, root = os.path.realpath(d), os.path.realpath(ch.adapter.root)
    if not real.startswith(root + os.sep):
        raise ApiError('Folder video di luar folder channel; tidak diarsipkan', 409)
    target = os.path.join(archive_dir(ch.slug), f'{os.path.basename(real)}-{time.strftime("%Y%m%d-%H%M%S")}')
    with WRITE:
        os.makedirs(os.path.dirname(target), exist_ok=True)
        write_json(os.path.join(real, ARCHIVE_NOTE), {'path': os.path.relpath(real, root), 'time': time.time()})
        shutil.move(real, target)
    JOBS.pop(vid, None)
    return os.path.relpath(target, REPO)


ARCHIVE_NOTE = '.arsip.json'


def archive_dir(slug):
    return os.path.join(ARCHIVE, 'dashboard-dihapus', slug)


def archive_origin(ch, folder):
    """Where an archived folder came from: its note, or (for archives made before notes existed) the adapter's first pattern."""
    note = read_json(os.path.join(archive_dir(ch.slug), folder, ARCHIVE_NOTE)) or {}
    name = re.sub(r'-\d{8}-\d{6}$', '', folder)
    path = note.get('path') or os.path.join(os.path.dirname(ch.adapter.patterns[0]), name)
    return os.path.normpath(path), note.get('time') or os.path.getmtime(os.path.join(archive_dir(ch.slug), folder))


def list_archived(ch):
    base = archive_dir(ch.slug)
    out = []
    for folder in sorted(os.listdir(base), reverse=True) if os.path.isdir(base) else []:
        if not os.path.isdir(os.path.join(base, folder)):
            continue
        path, when = archive_origin(ch, folder)
        out.append({'folder': folder, 'path': path, 'time': when,
                    'free': not os.path.exists(os.path.join(ch.adapter.root, path))})
    return out[:50]


def restore_archived(slug, body):
    ch = channel(slug)
    folder = str(body.get('folder') or '')
    src = os.path.join(archive_dir(slug), folder)
    if not folder or os.sep in folder or folder.startswith('.') or not os.path.isdir(src):
        raise ApiError('Arsip tidak ditemukan', 404)
    path, _ = archive_origin(ch, folder)
    root = os.path.realpath(ch.adapter.root)
    target = os.path.realpath(os.path.join(root, path))
    if not target.startswith(root + os.sep):
        raise ApiError('Tujuan pemulihan di luar folder channel', 409)
    with WRITE:
        if os.path.exists(target):
            raise ApiError(f'Sudah ada video di {path}. Arsipkan atau ganti namanya dulu.', 409)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        shutil.move(src, target)
        try:
            os.remove(os.path.join(target, ARCHIVE_NOTE))
        except OSError:
            pass
    return path


def open_folder(d):
    """Opens the video folder in the desktop file manager (the dashboard only ever runs on this computer)."""
    opener = 'open' if sys.platform == 'darwin' else 'xdg-open'
    if not shutil.which(opener):
        raise ApiError(f'{opener} tidak ada; buka manual: {d}', 409)
    subprocess.Popen([opener, d], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)


def health():
    """Checks the tools and settings the pipelines rely on. ok: True = ready, None = optional or limited, False = broken."""
    checks = []
    add = lambda group, name, ok, detail: checks.append({'group': group, 'name': name, 'ok': ok, 'detail': detail})
    channels = load_channels()
    adapters = {type(ch.adapter).__name__ for ch in channels.values()}
    add('Sistem', 'Python', sys.version_info >= (3, 9), sys.version.split()[0])
    add('Sistem', 'Folder data', os.access(REPO, os.W_OK), REPO if os.access(REPO, os.W_OK) else f'{REPO} tidak bisa ditulis')
    free = shutil.disk_usage(REPO).free / 1e9
    add('Sistem', 'Ruang disk', True if free >= 20 else None if free >= 5 else False, f'{free:.0f} GB kosong')
    add('Sistem', 'Proses berjalan', True, f"{sum(1 for j in JOBS.values() if j.get('status') == 'running')} proses")
    for kind, (label, _, hint) in AGENT_CLIS.items():
        try:
            path = cli_bin(kind)
        except RuntimeError:
            path = None
        add('Agen', label, bool(path) or None, path or f'tidak ditemukan; {hint}')
    add('Agen', 'Antigravity', None, 'aplikasi desktop tanpa mode baris perintah, jadi tidak bisa dijalankan dashboard')
    for tool, why in (('ffmpeg', 'dipakai QA gerak, paket render, dan finishing PS2'), ('blender', 'dipakai agen Blender')):
        path = shutil.which(tool)
        add('Alat', tool, bool(path) or None, path or f'tidak ada di PATH; {why}')
    has_sdk = importlib.util.find_spec('anthropic') is not None
    add('Alat', 'Paket anthropic', True if has_sdk else False if getkey('ANTHROPIC_API_KEY') else None,
        'terpasang' if has_sdk else 'belum terpasang; mode Claude API butuh ini: pip install anthropic')
    if 'Rickstyle' in adapters:
        qa = os.path.join(RICKSTYLE, 'tools', 'study', 'qa_motion.py')
        add('Rickstyle', 'qa_motion.py', os.path.isfile(qa), os.path.relpath(qa, os.path.dirname(HERE)) if os.path.isfile(qa) else 'tidak ditemukan')
        add('Rickstyle', 'numpy', importlib.util.find_spec('numpy') is not None, 'dipakai QA gerak')
    for name, env in API_KEYS:
        add('Kunci', name, True if getkey(env) else None, {'web': 'tersimpan', 'env': 'dari environment'}.get(key_source(env), 'belum diisi'))
    gpu_ready = bool(GPU['url']) and bool(getkey(GPU_KEY))
    add('Kunci', 'GPU teman', True if gpu_ready else None, 'alamat dan kunci terisi; tekan Cek koneksi untuk mencoba' if gpu_ready
        else 'alamat atau kunci belum diisi')
    return checks


# ---------- HTTP ----------
class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'
    server_version = 'ai.nimate'

    def log_message(self, fmt, *args):
        if args and str(args[1] if len(args) > 1 else '').startswith(('4', '5')):
            super().log_message(fmt, *args)

    def local_only(self):
        # Rejects DNS-rebinding: the Host header must be this machine.
        host = (self.headers.get('Host') or '').rsplit(':', 1)[0]
        if host not in ('127.0.0.1', 'localhost'):
            raise ApiError('Host tidak diizinkan', 403)

    def send_json(self, data, code=200):
        raw = json.dumps(data, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(raw)

    def send_file(self, path, download=False):
        size = os.path.getsize(path)
        start, end, code = 0, size - 1, HTTPStatus.OK
        m = re.match(r'bytes=(\d*)-(\d*)$', self.headers.get('Range') or '')
        if m and (m.group(1) or m.group(2)):                 # video seeking
            if m.group(1):
                start = int(m.group(1))
                end = min(int(m.group(2) or size - 1), size - 1)
            else:
                start = max(0, size - int(m.group(2)))
            if start > end:
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.send_header('Content-Range', f'bytes */{size}')
                self.send_header('Content-Length', '0')
                self.end_headers()
                return
            code = HTTPStatus.PARTIAL_CONTENT
        self.send_response(code)
        self.send_header('Content-Type', mimetypes.guess_type(path)[0] or 'application/octet-stream')
        self.send_header('Content-Length', str(end - start + 1))
        self.send_header('Accept-Ranges', 'bytes')
        self.send_header('Cache-Control', 'no-cache')
        self.send_header('X-Content-Type-Options', 'nosniff')
        if code == HTTPStatus.PARTIAL_CONTENT:
            self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
        if download:
            self.send_header('Content-Disposition', "attachment; filename*=UTF-8''" + quote(os.path.basename(path)))
        self.end_headers()
        with open(path, 'rb') as f:
            f.seek(start)
            left = end - start + 1
            while left > 0:
                chunk = f.read(min(262144, left))
                if not chunk:
                    break
                self.wfile.write(chunk)
                left -= len(chunk)

    def handle_safely(self, fn):
        try:
            self.local_only()
            fn()
        except ApiError as e:
            self.close_connection = True
            self.send_json({'error': str(e)}, e.code)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:
            traceback.print_exc()
            self.close_connection = True
            self.send_json({'error': f'Kesalahan server: {e}'}, 500)

    def do_GET(self):
        self.handle_safely(self.get)

    def do_POST(self):
        self.handle_safely(self.post)

    def get(self):
        url = urlparse(self.path)
        path = unquote(url.path)
        if path == '/api/state':
            return self.send_json(full_state())
        if path == '/api/config':
            return self.send_json(config_state())
        if path == '/api/health':
            return self.send_json(health())
        m = re.match(r'/api/(videos|pipelines|channels)/([^/]+)$', path)
        if m:
            kind, key = m.groups()
            if kind == 'videos':
                ch, d = video_dir(key)
                return self.send_json(inspect(key, ch, d, detail=True))
            return self.send_json(pipeline_detail(key) if kind == 'pipelines' else channel_detail(key))
        m = re.match(r'/files/([^/]+)/(.+)$', path)
        if m:
            base = os.path.realpath(video_dir(m.group(1))[1])
            target = os.path.realpath(os.path.join(base, m.group(2)))
            if not target.startswith(base + os.sep) or not target.endswith(('.mp4', '.zip', '.txt', '.jpg', '.png', '.wav')) \
                    or not os.path.isfile(target):
                raise ApiError('Berkas tidak ditemukan', 404)
            return self.send_file(target, download='download' in parse_qs(url.query))
        name = 'index.html' if path == '/' else path.lstrip('/')
        if name in ('index.html', 'app.css', 'app.js', 'preferences.js'):
            return self.send_file(os.path.join(STATIC, name))
        raise ApiError('Tidak ditemukan', 404)

    def body(self, length):
        if length > 300_000:
            raise ApiError('Permintaan terlalu besar', 413)
        try:
            data = json.loads(self.rfile.read(length) or b'{}')
        except ValueError:
            raise ApiError('JSON tidak valid')
        if not isinstance(data, dict):
            raise ApiError('JSON tidak valid')
        return data

    def post(self):
        # A custom header cannot be sent cross-site without a CORS preflight, which this server never grants.
        if self.headers.get('X-Pipeline') != '1':
            raise ApiError('Permintaan ditolak', 403)
        url = urlparse(self.path)
        path = unquote(url.path)
        length = int(self.headers.get('Content-Length') or 0)
        result = {'ok': True}
        if path == '/api/pipelines':
            result['nama'] = create_pipeline(self.body(length))
        elif path == '/api/channels':
            result['slug'] = create_channel(self.body(length))
        elif path == '/api/keys':
            body = self.body(length)
            if body.get('clear'):
                set_key(str(body.get('env') or ''))
            else:
                set_key(str(body.get('env') or ''), body.get('value'))
        elif path == '/api/gpu/config':
            gpu_config(self.body(length))
        elif path == '/api/gpu/status':
            result['status'] = gpu_status()
        elif re.match(r'/api/pipelines/[^/]+$', path):
            result['versi'] = save_pipeline(path.rsplit('/', 1)[1], self.body(length))
        elif re.match(r'/api/channels/[^/]+/videos$', path):
            result['id'] = create_video(path.split('/')[3], self.body(length))
        elif re.match(r'/api/channels/[^/]+/(settings|pipeline|sync|restore)$', path):
            slug, action = path.split('/')[3:5]
            if action == 'restore':
                result['path'] = restore_archived(slug, self.body(length))
            elif action == 'settings':
                save_settings(slug, self.body(length))
            elif action == 'pipeline':
                save_channel_pipeline(slug, self.body(length))
            else:
                result['arsip'] = sync_channel(slug)
        else:
            m = re.match(r'/api/videos/([^/]+)/(gate|script|retry|cancel|qa|gpu-upload|gpu-download|delete|blend-agent|open-folder)$', path)
            if not m:
                raise ApiError('Tidak ditemukan', 404)
            vid, action = m.groups()
            ch, d = video_dir(vid)
            body = self.body(length)
            if action == 'gate':
                decide_gate(vid, ch, d, body)
            elif action == 'script':
                save_script(vid, d, body)
            elif action == 'retry':
                retry_script(vid, ch, d, body)
            elif action == 'cancel':
                cancel_job(vid)
            elif action == 'qa':
                ch.adapter.run_qa(vid, d, inspect(vid, ch, d, detail=True))
            elif action == 'delete':
                result['arsip'] = delete_draft(vid, ch, d)
            elif action == 'open-folder':
                open_folder(d)
            elif action == 'blend-agent':
                start_blend_agent(vid, ch, d)
            elif action in ('gpu-upload', 'gpu-download'):
                if not ch.adapter.can()['gpu']:
                    raise ApiError('Pipeline channel ini tidak memakai render GPU teman', 409)
                if action == 'gpu-upload':
                    gpu_upload(vid, d, body)
                else:
                    result['file'] = gpu_download(d)
        self.send_json(result)



def run_with_reload():
    """Dev mode: runs the server as a child process and restarts it whenever a .py file next to this one changes."""
    watched = lambda: {f: os.path.getmtime(f) for f in glob.glob(os.path.join(HERE, '*.py'))}
    env = dict(os.environ, ANIMATE_CHILD='1')
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))    # stop the child too on kill
    while True:
        seen = watched()
        child = subprocess.Popen([sys.executable, os.path.abspath(__file__)], env=env)
        try:
            while child.poll() is None and watched() == seen:
                time.sleep(1)
        except KeyboardInterrupt:
            child.terminate()
            child.wait()
            return
        if child.poll() is not None:          # the server itself stopped (e.g. port in use): do not loop forever
            return child.returncode
        print('server.py berubah, memuat ulang…', flush=True)
        child.terminate()
        child.wait()


if __name__ == '__main__' and '--reload' in sys.argv and not os.environ.get('ANIMATE_CHILD'):
    sys.exit(run_with_reload())

if __name__ == '__main__':
    load_keys()
    GPU['url'] = getkey(GPU_URL_KEY) or ''
    print(f'ai.nimate: http://127.0.0.1:{PORT}')
    for nama in load_pipelines():
        print(f'  pipeline {nama}')
    for ch in load_channels().values():
        print(f'  channel  {ch.slug:<16} {ch.adapter.root}' + ('' if os.path.isdir(ch.adapter.root) else '   (folder tidak ada)'))
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))
    try:
        ThreadingHTTPServer(('127.0.0.1', PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        pass
    finally:                                    # jobs run in their own process group: stop them with the server
        for proc in list(PROCS.values()):
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGTERM)
