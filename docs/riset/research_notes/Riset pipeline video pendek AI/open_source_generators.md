# Open-source AI faceless short-video generators: architecture, structure, workflow and UX lessons (state as of 13 Dec 2026)

Method note: the repo stats, folder trees, source files and issue lists below were pulled live from the GitHub REST API (`gh api`) on 2026-12-13. The stats URLs (api.github.com/repos/...) return current values, so they will drift. Source-file links use `blob/HEAD`. Commit counts are on the default branch only. The API caps each page at 100, so "100" means "at least 100".

## Q1. Which 6–10 projects matter most as of December 2026, and what does each do end to end?

### Takeaway
MoneyPrinterTurbo dominates (about 149k stars, releases every 2–3 weeks) and has become the reference architecture. Pixelle-Video (ComfyUI-based) and MoneyPrinterV2 have large star counts but much less recent activity. RedditVideoMakerBot, NarratoAI and ShortGPT make up the second tier. short-video-maker (Remotion + MCP) was archived in Dec 2026. The Claude-Code-skill + Remotion pattern (claude-faceless-shorts-creator) is the newest design style but is still small. Many names in the brief (AutoShorts, text2youtube, Faceless-short, MoneyPrinterPlus, ShortGPT) are now stale or abandoned.

### Cited Findings
**Stats table (GitHub API, 2026-12-13)**

| Project | Stars | Forks | Open issues | Last push | Status / cadence | License |
|---|---|---|---|---|---|---|
| harry0703/MoneyPrinterTurbo | 148,966 | 24,067 | 108 | 2026-12-12 | Very active: v1.3.12 (2026-12-08), v1.3.11 (11-23), v1.3.10 (11-07); ≥100 commits since 2026-11-01 | MIT |
| ATH-MaaS/Pixelle-Video (was AIDC-AI/Pixelle-Video) | 30,879 | 4,470 | 175 | 2026-06-14 | Slowing: last release v0.1.15 (2026-01-27); no push since June 2026 | Apache-2.0 |
| FujiwaraChoki/MoneyPrinterV2 | 32,710 | 3,489 | 97 | 2026-09-15 | Low activity: 2 commits since 2026-06-01; no GitHub releases | AGPL-3.0 |
| elebumm/RedditVideoMakerBot | 12,574 | 2,853 | 26 | 2026-12-10 (push) | Maintenance mode: release 3.4.0 (2025-10-28), previous 3.3.0 (2024-06); 0 default-branch commits since 2026-06-01 | GPL-3.0 |
| linyqh/NarratoAI | 12,088 | 1,645 | 13 | 2026-10-24 | Active: v0.8.7 (2026-07-17); 87 commits since 2026-06-01 | MIT |
| RayVentura/ShortGPT | 8,260 | 1,202 | 86 | 2025-02-10 | Stale (~22 months without a push) | MIT |
| ddean2009/MoneyPrinterPlus | 7,444 | 1,268 | 80 | 2025-03-07 | Stale | GPL-3.0 |
| Anil-matcha/AI-Youtube-Shorts-Generator | 6,785 | 1,259 | 35 | 2026-12-11 | Active (32 commits since June). Clips long-form video into shorts rather than making faceless shorts from a topic | MIT |
| gyoridavid/short-video-maker | 1,539 | 475 | 38 | 2026-12-01 | **Archived**; README: "This repository is archived, feel free to fork it!"; issues disabled | MIT |
| hassancs91/claude-faceless-shorts-creator | 444 | — | — | 2026-08-18 | New (2026) Claude Code skills + Remotion approach | — |
| remotion-dev/template-tiktok | 316 | 77 | 3 | 2026-11-24 | Official Remotion template for TikTok-style captions with Whisper.cpp | — |
| alamshafil/auto-shorts | 342 | 66 | 9 | 2024-12-07 | **Archived** | MIT |
| artkulak/text2youtube | 317 | — | — | 2023-11-12 | Abandoned | — |
| codewithdark-git/Faceless-short | 22 | — | — | 2025-02-14 | Abandoned, negligible adoption | — |
| FujiwaraChoki/MoneyPrinter (v1) | 14,310 | 1,851 | 23 | 2026-03-26 | Superseded by MPT/MPV2 | MIT |

Sources: [MPT API](https://api.github.com/repos/harry0703/MoneyPrinterTurbo); [MPT releases](https://github.com/harry0703/MoneyPrinterTurbo/releases); [Pixelle API](https://api.github.com/repos/ATH-MaaS/Pixelle-Video); [Pixelle releases](https://github.com/ATH-MaaS/Pixelle-Video/releases); [MPV2 API](https://api.github.com/repos/FujiwaraChoki/MoneyPrinterV2); [RVMB API](https://api.github.com/repos/elebumm/RedditVideoMakerBot); [RVMB releases](https://github.com/elebumm/RedditVideoMakerBot/releases); [NarratoAI API](https://api.github.com/repos/linyqh/NarratoAI); [ShortGPT API](https://api.github.com/repos/RayVentura/ShortGPT); [MoneyPrinterPlus API](https://api.github.com/repos/ddean2009/MoneyPrinterPlus); [AI-Youtube-Shorts-Generator API](https://api.github.com/repos/Anil-matcha/AI-Youtube-Shorts-Generator); [short-video-maker README](https://github.com/gyoridavid/short-video-maker/blob/HEAD/README.md); [claude-faceless-shorts-creator](https://github.com/hassancs91/claude-faceless-shorts-creator); [template-tiktok](https://github.com/remotion-dev/template-tiktok); [auto-shorts](https://github.com/alamshafil/auto-shorts); [text2youtube](https://github.com/artkulak/text2youtube); [Faceless-short](https://github.com/codewithdark-git/Faceless-short)

**End-to-end pipelines**
- **MoneyPrinterTurbo (MPT).** Pipeline: topic → LLM script → LLM search "terms" → TTS audio → subtitles (Edge word boundaries or Whisper) → materials (stock Pexels/Pixabay/Coverr, local uploads, or paid AI video/image generators) → combine clips → final render with BGM and subtitles → optional publish through Upload-Post to TikTok/Instagram/YouTube. It can be driven from a WebUI, the REST API, a CLI or an "AI Agent". The README claims it goes "from a topic to script, voiceover, footage, subtitles, music, and editing automatically, while retaining control over every stage", and lists batch generation, task history, and import/export/restore of settings and API keys — [README-en](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/README-en.md); stage order in [task.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/services/task.py)
- **Pixelle-Video.** Pipeline: topic or content → LLM narration split into frames → per frame: TTS audio, AI image or video (ComfyUI workflow, self-hosted or RunningHub cloud), HTML-template compositing, segment mp4 → concatenate + BGM. Its 8-step `LinearVideoPipeline` (Template Method) runs `setup_environment`, `generate_content`, `determine_title`, `plan_visuals`, `initialize_storyboard`, `produce_assets`, `post_production`, `finalize` (+ `handle_exception`) — [linear.py](https://github.com/ATH-MaaS/Pixelle-Video/blob/HEAD/pixelle_video/pipelines/linear.py)
- **MoneyPrinterV2.** A CLI "money-making" bundle rather than a video tool: "Twitter Bot (with CRON Jobs => `scheduler`)", "YouTube Shorts Automator (with CRON Jobs)", "Affiliate Marketing (Amazon + Twitter)", and "Find local businesses & cold outreach" — [README](https://github.com/FujiwaraChoki/MoneyPrinterV2/blob/HEAD/README.md)
- **RedditVideoMakerBot.** Pipeline: Reddit thread → Playwright screenshots of the post and comments → TTS per comment (GTTS, TikTok, AWS Polly, Streamlabs Polly, ElevenLabs, OpenAI, pyttsx) → background gameplay video and audio → ffmpeg stitching → `results/<subreddit>/` — [repo tree](https://github.com/elebumm/RedditVideoMakerBot), [final_video.py](https://github.com/elebumm/RedditVideoMakerBot/blob/HEAD/video_creation/final_video.py)
- **short-video-maker.** Pipeline: list of scenes (text + search terms) → Kokoro TTS → Whisper.cpp captions → Pexels video → Remotion composition. It is exposed as a REST and MCP server meant to be called by n8n or other agents — [README](https://github.com/gyoridavid/short-video-maker/blob/HEAD/README.md)
- **ShortGPT.** "Engines" (content_short, facts_short, reddit_short, content_video, translation) run an LLM-driven "EditingEngine" that uses "Editing Markup Language and JSON". Voice comes from ElevenLabs or EdgeTTS, footage from Pexels/Bing. It has a Gradio UI, and the README highly recommends running it on Colab — [README](https://github.com/RayVentura/ShortGPT/blob/HEAD/README.md)
- **NarratoAI.** Film/drama commentary: it takes an existing video, writes a narration script with an LLM, and then handles clipping, voice-over, subtitles and export to Jianying (CapCut) drafts. It is adjacent to faceless shorts rather than a topic-to-short tool — [README-en](https://github.com/linyqh/NarratoAI/blob/HEAD/README-en.md)
- **claude-faceless-shorts-creator.** Five Claude Code skills (`/make-short` for pure-code Remotion TSX, `/make-ai-short` for fal video with a "locked recurring character", `/make-vox` for collage, `/suggest-sfx`, `/vidtsx-2d-generator`). All share an ElevenLabs voice with "word-exact synced captions" — [README](https://github.com/hassancs91/claude-faceless-shorts-creator/blob/HEAD/README.md)
- Community attention outside GitHub is thin. Hacker News: ShortGPT Show HN (2023-07-22) got 33 points and 1 comment ([HN](https://news.ycombinator.com/item?id=36824333)); MoneyPrinterTurbo Show HN (2024-11-15) got 2 points ([HN](https://news.ycombinator.com/item?id=42150493)); short-video-maker "MCP server" Show HN (2025-04-22) got 2 points ([HN](https://news.ycombinator.com/item?id=43761250))

### Inferences
- For architecture lessons, the projects worth studying in depth are MPT (task/stage/storage design, paid-confirmation UX, revisioned projects), Pixelle-Video (frame-level storyboard, HTML templates, ComfyUI workflow JSON as the "pipeline definition"), RedditVideoMakerBot (simple per-video temp folder + done-registry) and claude-faceless-shorts-creator (file-based, human-in-the-loop, cost-gated). The others mostly show what to avoid.
- Star counts track marketing reach ("money printer" naming, Chinese-language community) more than code quality. Pixelle's 30k stars sit alongside open complaints that it funnels users to a paid platform (see Q7).

### Gaps
- Star-trend history (stars/month) was not retrieved. Only current totals and commit/release recency are reported.
- `cporter202/automate-faceless-content` (3,403 stars) and `SamurAIGPT/AI-Faceless-Video-Generator` (554) appeared in search but were not inspected. Their nature (tool vs. awesome-list) is unverified.
- `SamurAIGPT/Text-To-Video-AI` now resolves to a 9-star repo. What happened to the original popular repo was not established.

## Q2. Repository layout of each project (code vs config vs output)

### Takeaway
The mature projects separate a provider/service layer (`app/providers`, `app/services`, or `TTS/`) from the UI (`webui/`, `web/`, `GUI/`) and the API (`app/controllers`, `api/routers`). They keep a single example config at the root and write all runtime output to a git-ignored folder (`storage/`, `output/`, `assets/temp` + `results/`, `.mp/`, `.database/`).

### Cited Findings
- **MoneyPrinterTurbo** top level: `app/`, `webui/`, `desktop/` (Tauri: `src-tauri/`, `ui/`), `docs/`, `resource/` (`public`, `songs`, `fonts`), `test/` (`services/`, `browser/`), `cli.py`, `main.py`, `config.example.toml`, `Dockerfile`, `Dockerfile.gpu`, `Dockerfile.claude`, `docker-compose*.yml`, `AGENTS.md`, `pyproject.toml`. Inside `app/`: `config/`, `controllers/{v1,manager}`, `models/{const,schema,exception,llm_provider}.py`, `providers/{llm,material,tts}/` (each with `registry.py`), `services/` (`task.py`, `state.py`, `task_artifacts.py`, `generation_progress.py`, `video.py`, `voice.py`, `subtitle.py`, `material.py`, `video_project.py`, `upload_post.py`, plus one module per paid provider), and `utils/`. `docs/skill/SKILL.md` + `mpt_agent.py` provide an agent-skill entry point — [tree](https://github.com/harry0703/MoneyPrinterTurbo)
- MPT `webui/` is organised by feature: `Main.py`, `core/{settings,session,widgets}.py`, `accounts/`, `settings/` (llm_panel, material_panel, tts, publish, system, transfer…), `features/{audio,material,script,subtitle,generation,tasks}/`, `components/`, `i18n/`. Its dependency rules: "Backend providers and services must not depend on WebUI components" — [webui-architecture.md](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/docs/development/webui-architecture.md)
- **Pixelle-Video**:
  - `api/` (FastAPI with `routers/` content, files, frame, health, image, llm, resources, tasks, tts, video; `schemas/`; `tasks/manager.py`, `tasks/models.py`)
  - `pixelle_video/` (`config/{loader,manager,schema}.py`, `models/{media,progress,storyboard}.py`, `pipelines/{base,linear,standard,custom,asset_based}.py`, `prompts/*.py`, `services/`, `utils/`)
  - `web/` (Streamlit `app.py`, `pages/1_🎬_Home.py`, `pages/2_📚_History.py`, `components/`, `pipelines/`, `state/session.py`, `utils/{batch_manager,history_persistence}.py`)
  - `templates/<WxH>/*.html` (e.g. `1080x1920/image_default.html`, `image_neon.html`, `video_default.html`)
  - `workflows/{runninghub,selfhost}/*.json` (ComfyUI workflows, e.g. `image_flux.json`, `video_wan2.2.json`, `tts_edge.json`)
  - `bgm/`, `config.example.yaml`, `docs/` (mkdocs), `packaging/windows/`

  — [tree](https://github.com/ATH-MaaS/Pixelle-Video)
- **MoneyPrinterV2**: `src/` (`main.py`, `cron.py`, `config.py`, `cache.py`, `llm_provider.py`, `status.py`, `classes/{YouTube,Twitter,AFM,Outreach,PostBridge,Tts}.py`), `config.example.json`, `docs/`, `scripts/`, `tests/`, `fonts/`, `AGENTS.md`, `CLAUDE.md` — [tree](https://github.com/FujiwaraChoki/MoneyPrinterV2)
- **RedditVideoMakerBot**: `main.py`, `GUI.py` + `GUI/` (Flask templates `index.html`, `backgrounds.html`, `settings.html`, `layout.html`, `voices/*.mp3` samples), `TTS/` (`engine_wrapper.py` + one module per engine), `reddit/subreddit.py`, `utils/` (`.config.template.toml`, `background_videos.json`, `background_audios.json`, `cleanup.py`, `settings.py`, `playwright.py`…), `video_creation/` (`background.py`, `final_video.py`, `data/videos.json`, cookie JSONs) — [tree](https://github.com/elebumm/RedditVideoMakerBot)
- **short-video-maker** (TypeScript): `src/short-creator/ShortCreator.ts` (+ `libraries/`, `music.ts`), `src/server/{server.ts,validator.ts,routers/}`, `src/components/videos` (Remotion), `src/ui/pages/{VideoCreator,VideoList,VideoDetails}.tsx`, `static/music/*.mp3`, `remotion.config.ts`, `.env.example`, three Dockerfiles (tiny/normal/cuda) — [tree](https://github.com/gyoridavid/short-video-maker)
- **ShortGPT**: `shortGPT/{api_utils,audio,config,database,editing_framework/{editing_steps,flows},editing_utils,engine,gpt}`, `gui/` (Gradio tabs `ui_tab_short_automation.py`, `ui_tab_video_automation.py`, `ui_tab_video_translation.py`, `ui_tab_asset_library.py`, `ui_tab_config.py`), `.database/template_asset_db.json`, `runShortGPT.py`. Compiled `gui/__pycache__/*.pyc` files are committed to the repo — [tree](https://github.com/RayVentura/ShortGPT)
- **claude-faceless-shorts-creator**: `.claude/skills/{make-short,make-ai-short,make-vox,suggest-sfx,vidtsx-2d-generator}`, `shorts/<short-N-slug>/`, `ai-shorts/<character>/`, `vox-shorts/`, `media/{library/{logos,music,sfx},projects/<slug>}`, `remotion/` (`src/shots/`, `src/registry.gen.tsx`, `scripts/render-all.mjs`), `tools/` (`gen_voice.py`, `gen_image.py`, `gen_clip.py`, `gen_music.py`, `gen_sfx.py`, `mix_music.py`, `mix_sfx.py`), `brand.md`, `CLAUDE.md` — [tree](https://github.com/hassancs91/claude-faceless-shorts-creator)

### Inferences
- How the "pipeline definition" lives differs by project:
  - Code (MPT stage functions plus a `stop_at` parameter; Pixelle pipeline classes)
  - Swappable JSON assets (Pixelle ComfyUI `workflows/*.json` and HTML `templates/`; ShortGPT `editing_framework/flows` JSON)
  - Per-video plan files (claude-faceless `script.md` + `beats.json` + `sfx-plan.json`; MPT `episode.json` manifests)
- None defines whole pipelines declaratively in YAML. For a dashboard with "pipeline templates", the closest precedents are Pixelle's template+workflow file pairs and MPT's portable presets (import/export of generation settings).

### Gaps
- Full Pixelle `pixelle_video/services/` listing was truncated, so not all service modules are listed.
- MoneyPrinterPlus, NarratoAI and AI-Youtube-Shorts-Generator trees were only partially inspected (NarratoAI: `app/`, `webui/`, `resource/{videos,srt,scripts}`, `config.example.toml` — [tree](https://github.com/linyqh/NarratoAI)).

## Q3. Per-video task folder structure, overwrite avoidance, versioning

### Takeaway
Every project isolates each video in its own directory named by a unique ID (UUID, timestamp+random hex, cuid, or a source ID) with predictable filenames inside. Only MPT's newer "video projects" CLI adds true versioning (immutable revisions, SHA-256, last-good export kept). Everything else overwrites in place or never re-renders.

### Cited Findings
- **MPT** per-task folder `storage/tasks/<task_id>/` holds `script.json`, `audio.mp3`, `subtitle.srt`, `combined-<i>.mp4` and `final-<i>.mp4` (i = 1..video_count for batch variants) — [task.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/services/task.py). The task history accepts only files matching `final-<index>.(mp4|mov|mkv|webm)` as finished outputs and reads `script.json` for the summary — [history.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/webui/features/tasks/history.py)
- MPT stock materials go to `./storage/cache_videos` by default (shared cache). `material_directory = "task"` stores them per task instead — [config.example.toml](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/config.example.toml)
- MPT uses per-task directory locks under `storage/tasks/.locks` (`task_directory_lock`, `is_task_directory_held`) — [task.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/services/task.py)
- MPT writes `script.json` atomically: a temp file in the same directory, then `fsync`, then `os.replace`, "to avoid process interruption leaving half a file" — [task_artifacts.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/services/task_artifacts.py)
- **MPT versioning ("Editable local video projects", opt-in CLI)**:
  - A project lives in `storage/projects/<project_id>/` and is driven by an `episode.json` manifest of scenes (`id`, `footage`, `audio`, `narration`, `duration`) plus `bgm`.
  - `revise` snapshots the inputs into an immutable revision ID. `plan` explains what will rebuild; `render`, `status`, `compare OLD NEW`, `cancel` and `render --retry` round it out.
  - `project.json` points to the current revision and the last successful export, "which is preserved until a newer current revision succeeds".
  - Artifacts are reused only when dependencies and the SHA-256 match. Changing one scene rebuilds only that scene plus assembly/export; a BGM change rebuilds only the final mix.
  - Atomic file replacement everywhere; temporary `.work` directories are "never a source of trusted reusable artifacts"; a 600 s default per-stage timeout.
  - "There is no automatic artifact pruning or deletion of older successful exports."

  — [docs/video-projects.md](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/docs/video-projects.md)
- **Pixelle-Video** creates `output/{task_id}/` with `final.mp4`, `frames/01_audio.mp3`, `01_image.png`, `01_composed.png`, `01_segment.mp4`, … and `metadata.json`. The task_id format is `YYYYMMDD_HHMMSS_<4 hex>` (e.g. `20251028_143052_ab3d`), sortable by time — [os_util.py](https://github.com/ATH-MaaS/Pixelle-Video/blob/HEAD/pixelle_video/utils/os_util.py). The web history saves task metadata via `persistence.save_task_metadata` — [history_persistence.py](https://github.com/ATH-MaaS/Pixelle-Video/blob/HEAD/web/utils/history_persistence.py)
- **RedditVideoMakerBot**:
  - Works in `assets/temp/<reddit_id>/` with `mp3/` (`title.mp3`, `postaudio.mp3`, `0.mp3`…), `png/` (`title.png`…), `background.mp4`, `background_noaudio.mp4`, `background.mp3` and `audio.mp3`.
  - Final output goes to `./results/<subreddit>/` (plus `OnlyTTS/` and `thumbnails/` subfolders) — [final_video.py](https://github.com/elebumm/RedditVideoMakerBot/blob/HEAD/video_creation/final_video.py).
  - A done-registry `video_creation/data/videos.json` records subreddit, filename, title, id and credit. `check_done` skips posts already made unless the config names that post explicitly — [utils/videos.py](https://github.com/elebumm/RedditVideoMakerBot/blob/HEAD/utils/videos.py)
- **short-video-maker** keeps only the finished file, `DATA_DIR_PATH` (default `~/.ai-agents-az-video-generator`, `/app/data` in Docker) `/videos/<cuid>.mp4`. Intermediates are `<cuid>.wav/.mp3/.mp4` in a temp dir, deleted on failure — [ShortCreator.ts](https://github.com/gyoridavid/short-video-maker/blob/HEAD/src/short-creator/ShortCreator.ts), [README](https://github.com/gyoridavid/short-video-maker/blob/HEAD/README.md)
- **ShortGPT** keeps per-content state in TinyDB. Any engine attribute prefixed `_db_` is persisted automatically, so steps can resume. Assets go to `.editing_assets/{contentType}_assets/{id}/`, and the "done" flag is `_db_ready_to_upload` — [abstract_content_engine.py](https://github.com/RayVentura/ShortGPT/blob/HEAD/shortGPT/engine/abstract_content_engine.py)
- **MoneyPrinterV2** state is a hidden `.mp/` folder with `youtube.json`, `twitter.json`, `afm.json` (accounts and the videos per account) — [cache.py](https://github.com/FujiwaraChoki/MoneyPrinterV2/blob/HEAD/src/cache.py)
- **claude-faceless-shorts-creator** gives each short a slug folder `shorts/short-7-kids/` holding `script.md`, `beats.json`, `sfx-plan.json` and `images/`, with media in `media/projects/<slug>`. Generated clips are committed "because video-model pixels" cannot be regenerated identically. A per-character folder holds `character.json`, `character.png`, `shots/` and `bakeoff/` — [repo](https://github.com/hassancs91/claude-faceless-shorts-creator), [README](https://github.com/hassancs91/claude-faceless-shorts-creator/blob/HEAD/README.md)
- MPT maintainers' own rationale for a ledger: "The artifacts live in `storage/tasks/<task_id>/` and the history list is built by scanning that directory, but there is nowhere to record which platform a video went to, which account published it, or whether it was published at all." The proposed `storage/publish_board.db` (SQLite, stdlib only) with an add-only `sync_from_tasks()` was **not merged**. Review found that navigating between Streamlit pages lost the in-progress draft — [PR #1656](https://github.com/harry0703/MoneyPrinterTurbo/pull/1656)

### Inferences
- Overwrites are avoided with unique folder IDs, not filename versioning. Within a folder, re-runs overwrite fixed names (`audio.mp3`, `final-1.mp4`). Explicit versioning shows up only where re-render cost matters (MPT video_project; claude-faceless committing paid clips).
- For a gated pipeline, the useful pattern is a hybrid: the per-video folder keeps fixed stage filenames, revision subfolders or `-vN` suffixes are created only at gates where a human rejects a stage, and a pointer file (like MPT `project.json`) names the current approved revision and the last good export.
- A done-registry per channel (RVMB `videos.json`) plus a scan-built history (MPT) is enough for single-user scale. A ledger of publish status per channel/platform is what MPT users asked for and lacked.

### Gaps
- MPT's exact `script.json` schema beyond `script`, `terms` and params was not fully extracted.
- No project was found that stores explicit per-stage approval records in the video folder. This appears to be unaddressed territory.

## Q4. How progress and logs are shown; which task states are used

### Takeaway
Every project uses polling, not websockets. MPT's UI polls task state every 1 s, maps it to a fixed list of named stages, and shows remote-provider sub-phases separately without inventing percentages. Pixelle reports structured per-frame events. short-video-maker derives status from file existence, which breaks easily.

### Cited Findings
- **MPT state constants**: `TASK_STATE_FAILED = -1`, `TASK_STATE_COMPLETE = 1`, `TASK_STATE_PROCESSING = 4`. Cross-posting uses strings `pending/processing/complete/failed` — [const.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/models/const.py)
- **MPT progress integers**: 5 at start, 10 after script, 20 after terms, 30 after audio, 40 after subtitle, then incremental during rendering. A stage failure records `failed_stage` via `_mark_task_failed(task_id, "<stage>", msg)` — [task.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/services/task.py)
- **MPT UI stage list**: `preparing, script, terms, audio, subtitle, materials, rendering`, plus remote phases `submitting, checking, remote_queued, generating, generated, downloading, verifying`. The UI also shows `generation_skipped_stages` and elapsed time; the stage function's docstring: "never invent provider percentages" — [progress.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/webui/features/generation/progress.py)
- **MPT polling**: the generation panel uses `@st.fragment(run_every="1s")` — [panel.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/webui/features/generation/panel.py). `run_view.py` handles "Status polling, recovery, and the generated-video result area", and the active task ID is kept in session state so a page reload can reattach — [run_view.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/webui/features/generation/run_view.py)
- **MPT provider activity**:
  - Written as a whitelisted `generation_activity` dict (phase, provider, remote_id, started_at, updated_at, remote_status normalised to succeeded/queued/running/failed/unknown).
  - Logged on phase change or every 30 s.
  - Code comment: status display "is auxiliary; Redis being briefly unavailable must not interrupt a paid task, nor trigger a new generation through an exception retry".
  - Remote IDs are validated so URLs or credentials can't leak into the UI or logs.

  — [generation_progress.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/services/generation_progress.py)
- **MPT state store**: in-memory or Redis (`enable_redis`), with Lua scripts for ownership-checked writes, `max_concurrent_tasks = 5`, `max_queued_tasks = 100` — [state.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/services/state.py), [config.example.toml](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/config.example.toml)
- **MPT REST** (`/api/v1`): `POST /videos`, `POST /subtitle`, `POST /audio`, `GET /tasks`, `GET /tasks/{task_id}` ("Query task status"), `DELETE /tasks/{task_id}`, BGM and material list/upload, `GET|HEAD /stream/{path}` (byte-range), `GET|HEAD /download/{path}` — [video.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/controllers/v1/video.py), [artifact-metadata.md](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/docs/artifact-metadata.md)
- **MPT `stop_at` parameter** (`script`, `terms`, `audio`, `subtitle`, `materials`, `video`): a task can complete at an intermediate stage (state COMPLETE, progress 100, returning e.g. `{"script": ...}`) — [task.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/services/task.py)
- **Pixelle task states**: `pending, running, completed, failed, cancelled`. `TaskProgress{current,total,percentage,message}`, plus `created_at/started_at/completed_at` and `request_params` — [api/tasks/models.py](https://github.com/ATH-MaaS/Pixelle-Video/blob/HEAD/api/tasks/models.py)
- **Pixelle `ProgressEvent`** fields: `event_type` (e.g. `generating_narrations`, `frame_step`, `concatenating`), `progress` 0.0–1.0, `frame_current/frame_total`, `step` 1–4, `action` (`audio/image/compose/video`), `extra_info` (batch progress). The UI layer translates these events — [progress.py](https://github.com/ATH-MaaS/Pixelle-Video/blob/HEAD/pixelle_video/models/progress.py)
- **short-video-maker**: an in-memory FIFO queue. `status(id)` returns `"processing"` if the id is in the queue, `"ready"` if the mp4 exists, else `"failed"`. The README calls its MCP `get-video-status` tool "Somewhat useless… since the AI agents aren't really good with the concept of time" — [ShortCreator.ts](https://github.com/gyoridavid/short-video-maker/blob/HEAD/src/short-creator/ShortCreator.ts), [README](https://github.com/gyoridavid/short-video-maker/blob/HEAD/README.md)
- **ShortGPT** has a `rendering_logger.py` and step-numbered engines. Users report getting stuck at a numbered step ("stuck at 12 th step of adding youtube metadata") — [tree](https://github.com/RayVentura/ShortGPT), [issue #154](https://github.com/RayVentura/ShortGPT/issues/154)
- **RedditVideoMakerBot** prints rich console steps (`utils/console.py`, `print_step`). There is no task-state model — [utils/videos.py](https://github.com/elebumm/RedditVideoMakerBot/blob/HEAD/utils/videos.py)

### Inferences
- For a stdlib server plus a vanilla JS dashboard, 1 s polling of a JSON status endpoint is the established pattern even in the largest project. Websockets or SSE add little for single-user use.
- A good status object (synthesised from MPT and Pixelle) contains: `state`, a fixed `stage` enum, `failed_stage` + error, `skipped_stages`, per-item `current/total` (frames/scenes), and an optional `remote` sub-object (provider, remote_id, remote_status, updated_at). Persist it to the video folder (e.g. `status.json`) so it survives restarts; short-video-maker's memory-only queue loses state on restart.
- MPT's `stop_at` is the closest existing analogue to human gates. It ends the task early, and the next stage is a new task with the script passed in, not a "paused/awaiting_approval" state. A gated dashboard needs an explicit `awaiting_review` state, which none of these projects has.

### Gaps
- Whether MPT writes a per-task log file inside `storage/tasks/<id>/` was not confirmed. Logging appears to be global (loguru, `docs/diagnostic-logging.md` not read).
- Pixelle's API task manager persistence (memory vs disk) was not verified.

## Q5. Human review/approval steps before spending money or publishing

### Takeaway
Explicit money gates exist only in MPT, and only for paid providers: quote → confirm → bound to account/endpoint → never auto-retry a paid call. Script review is informal everywhere: the user edits the generated script in a text box before clicking Generate. Publish gates are "auto-upload off by default". claude-faceless-shorts-creator is the only project that writes human gates into its process ("your ear is the final gate", "state the cost before spending it").

### Cited Findings
- MPT config: "loomloom" is a paid Shengsuan Cloud source that "requires explicit confirmation in the WebUI before each generation request". Other sources (wavespeed, ofox, modelflare, hiapi) are "billed per request" or "per submitted clip" — [config.example.toml](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/config.example.toml)
- MPT README: Aigei footage needs you to "Set up an API key and confirm the charge before downloading". LoomLoom AI Video clips are generated "after reviewing a quote and confirming the charge" — [README-en](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/README-en.md)
- **MPT WebUI design rules for paid runs**:
  - Generation "checks provider requirements and paid confirmation before staging local data".
  - "a paid quote is cleared only after handoff".
  - Quotes bind to the effective account and endpoint, and "an endpoint change requires a fresh script quote and confirmation".
  - "a polling failure never clears a paid run's identity".
  - "Local stop tracking is not remote cancellation".
  - The material panel has "scoped charge confirmations".
  - "Narration duration matching only uses a valid full preview from the same script, provider, voice and rate", so a TTS preview is reused instead of being paid for twice.

  — [webui-architecture.md](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/docs/development/webui-architecture.md)
- MPT script step: the user can "Generate or rewrite multilingual video scripts with AI, or supply a complete custom script" in the WebUI before generating — [README-en](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/README-en.md). The API's `stop_at="script"` returns only the script — [task.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/app/services/task.py)
- MPT publishing: `upload_post_auto_upload = false` by default. YouTube privacy and the `made_for_kids` flag are explicit. "Cross-post jobs run in the current process and are not resumed after restart" — [config.example.toml](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/config.example.toml). The maintainer says Upload-Post YouTube uploads are marked as containing synthetic media — [issue #1178](https://github.com/harry0703/MoneyPrinterTurbo/issues/1178)
- claude-faceless-shorts-creator gates:
  - "frame-by-frame QA: Claude renders PNGs at phone scale and READS them"
  - SFX/music "audition mix, your ear is the final gate"
  - The `/make-ai-short` "iron rules": "never regenerate a locked character from text, state the cost before spending it"

  — [README](https://github.com/hassancs91/claude-faceless-shorts-creator/blob/HEAD/README.md)
- NarratoAI has a "Video Review Interface" (README screenshot) and exports to Jianying drafts, so a human finishes the edit in an NLE — [README-en](https://github.com/linyqh/NarratoAI/blob/HEAD/README-en.md)
- MoneyPrinterV2 runs YouTube Shorts and Twitter on CRON schedules with no review step described — [README](https://github.com/FujiwaraChoki/MoneyPrinterV2/blob/HEAD/README.md)
- A 2026 third-party review recommends "a per-task cap on generated clips, explicit confirmation before paid generation, caching, and separating draft-resolution generation from final rendering", plus a manual review step before publishing. It is promotional in tone and has no named author — [aiidelist review, 2026-10-03](https://aiidelist.com/blog/moneyprinterturbo-review-2026.md)

### Inferences
- The user's three gates (script, video preview, final video) are better placed than anything in these projects. The money-gate lessons from MPT carry over directly:
  - (a) Show an estimated cost/quota at the gate before the paid stage (TTS, AI clips, render).
  - (b) Bind the approval to the exact inputs (script hash, voice, provider). If the inputs change after approval, require a new approval.
  - (c) Never auto-retry a paid external call. Persist the remote job ID so the run can be recovered instead.
  - (d) Reuse an approved preview artifact (e.g. TTS audio) instead of re-generating it at final render.
- A "draft resolution preview" gate (low-res/fast render) before the final render matches the third-party advice and MPT's preview-reuse rule.

### Gaps
- None of the projects shows an approval history or audit log (who approved what, when). No precedent was found.
- How MPT's quote amounts are displayed (currency, per-clip vs. total) was not inspected in code.

## Q6. How API keys and config are handled

### Takeaway
The single-file-config-at-repo-root pattern dominates: TOML (MPT, RVMB, NarratoAI), YAML (Pixelle), JSON (MPV2), or `.env` (short-video-maker). An example file is committed, and the web UI writes back into the same file. MPT adds optional API-key protection for its HTTP API and import/export of credential backups.

### Cited Findings
- MPT: `config.example.toml` (1,042 lines) is copied to `config.toml`. Sections include `[app]` (LLM providers, `video_source`, `pexels_api_keys = []`, `subtitle_provider`, `endpoint`, `material_directory`, Redis, `max_concurrent_tasks`, Upload-Post), plus `[whisper]`, `[proxy]`, `[azure]`, `[siliconflow]`, `[minimax_tts]`, `[elevenlabs]`, `[kokoro]`, `[fish_audio]`, `[voxcpm]` and `[ui]`. `hide_config = false` can hide the WebUI config panel — [config.example.toml](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/config.example.toml)
- MPT optional `api_key`: when set, clients must send an `x-api-key` header for API routes and generated files under `/tasks`. The config says "Keep real keys only in config.toml and never commit them". OAuth-based providers (ChatGPT/Codex/Kimi Code) store credentials in `storage/auth` — [config.example.toml](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/config.example.toml)
- MPT WebUI: a `settings/transfer.py` handles "preset and credential backup validation, import/export UI". `provider_readiness.py` runs "local readiness checks". Rule: "Selecting an endpoint does not test connectivity or submit a task"; connection tests are explicit buttons — [webui-architecture.md](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/docs/development/webui-architecture.md)
- MPT video_project manifests: "Unknown manifest/settings fields are rejected, including provider credentials" — [video-projects.md](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/docs/video-projects.md)
- Pixelle: `config.example.yaml` has `llm.{api_key,base_url,model}`, `api_providers.{openai,dashscope,ark,kling}`, and `comfyui.{comfyui_url, comfyui_api_key, runninghub_api_key, runninghub_concurrent_limit}`. It sets the default workflow per modality (`tts.default_workflow: selfhost/tts_edge.json`, `image.default_workflow: runninghub/image_flux.json`, `video.default_workflow: runninghub/video_wan2.1_fusionx.json`) with a `prompt_prefix` style string, plus `template.default_template` — [config.example.yaml](https://github.com/ATH-MaaS/Pixelle-Video/blob/HEAD/config.example.yaml)
- RVMB: `utils/.config.template.toml` sections `[reddit.creds]`, `[reddit.thread]`, `[ai]`, `[settings]`, `[settings.background]` and `[settings.tts]`. The Flask GUI (`GUI.py`) edits settings via tomlkit — [template](https://github.com/elebumm/RedditVideoMakerBot/blob/HEAD/utils/.config.template.toml), [GUI.py](https://github.com/elebumm/RedditVideoMakerBot/blob/HEAD/GUI.py)
- MPV2: `cp config.example.json config.json` — [README](https://github.com/FujiwaraChoki/MoneyPrinterV2/blob/HEAD/README.md)
- short-video-maker: env vars `PEXELS_API_KEY`, `KOKORO_MODEL_PRECISION`, `CONCURRENCY`, `VIDEO_CACHE_SIZE_IN_BYTES`, `DATA_DIR_PATH`, `LOG_LEVEL` (`.env.example`) — [README](https://github.com/gyoridavid/short-video-maker/blob/HEAD/README.md)
- ShortGPT: keys in an "api-key-manager" backed by TinyDB (`shortGPT/config/api_db.py`), edited in a Gradio Config tab — [tree](https://github.com/RayVentura/ShortGPT)
- claude-faceless-shorts-creator: `.env.example` (ElevenLabs, fal, Gemini keys) — [repo](https://github.com/hassancs91/claude-faceless-shorts-creator)

### Inferences
- For a local single-user stdlib dashboard: keep secrets in one git-ignored file (`.env` or `config.toml`) separate from pipeline templates and channel configs. Templates and channel files should be safe to export or share. MPT now rejects credentials inside manifests for this reason.
- A "readiness" check per provider (key present, endpoint reachable on demand) shown in settings is worth copying. Auto-testing on every change is not.

### Gaps
- No project was found that uses the OS keyring. All store keys in plaintext files.

## Q7. Recurring complaints and failure modes

### Takeaway
The dominant failures are infrastructure fragility, not AI quality:
- Free or unofficial TTS endpoints get blocked (edge-tts 403, TikTok TTS).
- MoviePy and ImageMagick breakage.
- Browser automation (Selenium/Playwright) for upload and scraping keeps breaking.
- Streamlit UI state is lost on reruns.
- Cloud lock-in disguised as local (Pixelle/RunningHub).

Policy risk is the strategic one: YouTube's inauthentic/reused-content rules make fully automated template content unmonetisable, as the MPT maintainer acknowledged.

### Cited Findings
- **MPT most-discussed issues**:
  - Voice/TTS 403 and other errors: [#514](https://github.com/harry0703/MoneyPrinterTurbo/issues/514), [#509](https://github.com/harry0703/MoneyPrinterTurbo/issues/509), [#562 403 from wss://speech.platform.bing.com](https://github.com/harry0703/MoneyPrinterTurbo/issues/562), [#570](https://github.com/harry0703/MoneyPrinterTurbo/issues/570), [#828 TTS failing in latest one-click package, 2026-02](https://github.com/harry0703/MoneyPrinterTurbo/issues/828)
  - MoviePy 2.0 break, `ModuleNotFoundError: No module named 'moviepy.editor'`: [#535](https://github.com/harry0703/MoneyPrinterTurbo/issues/535)
  - ImageMagick policy.xml: [#418](https://github.com/harry0703/MoneyPrinterTurbo/issues/418)
  - "combine_videos doesn't work at all": [#578](https://github.com/harry0703/MoneyPrinterTurbo/issues/578)
  - Pexels failures: [#491](https://github.com/harry0703/MoneyPrinterTurbo/issues/491)
  - Streamlit disconnects: [#85](https://github.com/harry0703/MoneyPrinterTurbo/issues/85)
  - Page resetting to its initial state after generation: [#644](https://github.com/harry0703/MoneyPrinterTurbo/issues/644)
  - "Corrupt cached videos are reused without validation", 2026-10-30: [#1740](https://github.com/harry0703/MoneyPrinterTurbo/issues/1740)
  - Custom-material bug, 2026-10: [#1696](https://github.com/harry0703/MoneyPrinterTurbo/issues/1696)
  - "Can I use my own material?": [#62](https://github.com/harry0703/MoneyPrinterTurbo/issues/62)
  - Requests for SD/ComfyUI image generation: [#179](https://github.com/harry0703/MoneyPrinterTurbo/issues/179)
- MPT issue "Youtube monetization rules. Rethinking about the promise of printing money" (2026-08). It cites YouTube's "Inauthentic," "Reused," or "Mass-Produced" policies and AI disclosure rules. The maintainer's reply: synthetic-media disclosure "does not make generic or mass-produced content eligible for monetization. Creators still need to add original commentary, meaningful editing, a distinct narrative…". The issue was closed as a content-policy matter — [#1178](https://github.com/harry0703/MoneyPrinterTurbo/issues/1178)
- **Provider/sponsor sprawl in MPT**: the README sponsor block promotes Kimi, VolcEngine, APIMart, Metaso MiniMax, ModelGo, Modelflare, Infistar, OfoxAI, Shengsuan Cloud, RunningHub, APINEBULA, APIXO, HiAPI, Aigei and Picwish. `video_source` accepts 17 values, and the LLM list names roughly 40 providers and gateways — [README-en](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/README-en.md), [config.example.toml](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/config.example.toml)
- **Pixelle-Video complaints**:
  - "Don't bother, it's just driving traffic to sell memberships; apart from [the] quick [one], all workflows are on paying platforms; 3 months without updates" (translated) — [#127](https://github.com/ATH-MaaS/Pixelle-Video/issues/127)
  - Local ComfyUI configured but cloud still used: [#188](https://github.com/ATH-MaaS/Pixelle-Video/issues/188)
  - Still asks for a RunningHub key: [#52](https://github.com/ATH-MaaS/Pixelle-Video/issues/52), [#66](https://github.com/ATH-MaaS/Pixelle-Video/issues/66)
  - Local ComfyUI succeeds once, then fails on the second run: [#22](https://github.com/ATH-MaaS/Pixelle-Video/issues/22)
  - Multiple workflows fail: [#39](https://github.com/ATH-MaaS/Pixelle-Video/issues/39)
  - The community-group link is broken (37 comments): [#42](https://github.com/ATH-MaaS/Pixelle-Video/issues/42)
- **RedditVideoMakerBot**:
  - Playwright login/screenshot breakage, `waiting for locator("input[name="username"]")`: [#2333](https://github.com/elebumm/RedditVideoMakerBot/issues/2333), [#1925](https://github.com/elebumm/RedditVideoMakerBot/issues/1925)
  - "Timeout 30000ms exceeded": [#1971](https://github.com/elebumm/RedditVideoMakerBot/issues/1971)
  - Translation failure, 53 comments: [#2222](https://github.com/elebumm/RedditVideoMakerBot/issues/2222)
  - MoviePy errors: [#176](https://github.com/elebumm/RedditVideoMakerBot/issues/176)
  - TikTok TTS: [#1450](https://github.com/elebumm/RedditVideoMakerBot/issues/1450)
- **MoneyPrinterV2**:
  - Selenium/Firefox-profile failures in the browser-automated YouTube/Twitter flows: [#90](https://github.com/FujiwaraChoki/MoneyPrinterV2/issues/90), [#79](https://github.com/FujiwaraChoki/MoneyPrinterV2/issues/79), [#32](https://github.com/FujiwaraChoki/MoneyPrinterV2/issues/32), [#111](https://github.com/FujiwaraChoki/MoneyPrinterV2/issues/111)
  - TTS build failures: [#34](https://github.com/FujiwaraChoki/MoneyPrinterV2/issues/34), [#104](https://github.com/FujiwaraChoki/MoneyPrinterV2/issues/104)
- **ShortGPT**:
  - MoviePy duration errors: [#34](https://github.com/RayVentura/ShortGPT/issues/34)
  - OpenAI rate limits: [#48](https://github.com/RayVentura/ShortGPT/issues/48)
  - "is there any way to use Open AI for free??": [#112](https://github.com/RayVentura/ShortGPT/issues/112)
  - macOS install stuck for over 1000 s: [#149](https://github.com/RayVentura/ShortGPT/issues/149)
  - Stuck at step 12: [#154](https://github.com/RayVentura/ShortGPT/issues/154)
- short-video-maker: the README tells users to set `CONCURRENCY=1` and a `VIDEO_CACHE_SIZE_IN_BYTES` cap "to overcome OOM errors coming from Remotion with limited resources". "Kokoro-js only supports English" — [README](https://github.com/gyoridavid/short-video-maker/blob/HEAD/README.md)
- Quality limits (third-party, 2026):
  - Keyword-matched stock B-roll can be "visually related but factually inaccurate".
  - TTS mispronounces names and acronyms.
  - Defects to check include duplicated footage, subtitle clipping and music volume.
  - Batch runs can "multiply API spending quickly".
  - "Generic, repetitive, or mass-produced template content can create monetization problems."

  Source quality: a promotional review without author or user data — [aiidelist review](https://aiidelist.com/blog/moneyprinterturbo-review-2026.md). Another commentary says MPT is built for short clips rather than long-form narrative — [dev.to](https://dev.to/creeta/101k-stars-and-cant-do-long-form-moneyprinterturbos-limit-26jk) (not fetched; title and snippet only)

### Inferences
- The biggest wastes of maintainer effort across these projects are third-party integrations they don't control: unofficial TTS, scraping, and browser-automated uploading. Every long-lived complaint thread traces back to one.
- Low output quality and the "reused content" policy problem stem from the same design choice: keyword → stock clip → generic voice. Projects that put a human in the loop (NarratoAI review + NLE export; claude-faceless QA gates; MPT's custom script) answer this better than more automation does.
- "Local" claims should be verifiable. Pixelle's defaults pointing at a paid cloud (RunningHub) produced the most hostile issue threads.

### Gaps
- No Reddit threads were retrieved. HN discussion is negligible (see Q1). Sentiment beyond GitHub issues is therefore weakly sourced.
- I found no hard data on how many channels using these tools were demonetised. Only policy-level statements exist.

## Q8. What the web UIs look like, and which features a small single-user local dashboard should copy or avoid

### Takeaway
UIs are almost all Python form builders (Streamlit for MPT, Pixelle and NarratoAI; Gradio for ShortGPT) or a small Flask/React app. They are single-page "fill the form → Generate → watch progress → download" screens plus a history list and a settings area. Worth copying: the per-video folder, fixed stage enum, polling status, history-with-restore, preview reuse, cost confirmation and a done-registry. Worth avoiding: provider sprawl, cron auto-posting, browser-automation uploading, Redis/queue machinery, and frameworks that lose state across navigation.

### Cited Findings
- **MPT WebUI** (Streamlit):
  - Main page in four columns (`st.columns(4)` in [Main.py](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/webui/Main.py)): script, material, audio, subtitle panels.
  - A settings dialog with tabs (LLM, TTS, material, publish, system).
  - A task-manager popover with "history, pagination and delete confirmation".
  - "restore persisted task parameters" so a past task's settings can be reloaded.
  - Generate button with "restore warnings and result placement".
  - Inline video playback and downloads.

  — [webui-architecture.md](https://github.com/harry0703/MoneyPrinterTurbo/blob/HEAD/docs/development/webui-architecture.md). MPT also ships a Tauri desktop wrapper (`desktop/`) and a REST API — [tree](https://github.com/harry0703/MoneyPrinterTurbo)
- Streamlit pain shows up in MPT's own review of a multi-page addition: switching pages emptied the subject, script and keyword fields — [PR #1656](https://github.com/harry0703/MoneyPrinterTurbo/pull/1656). Related issues: [#644](https://github.com/harry0703/MoneyPrinterTurbo/issues/644), [#85](https://github.com/harry0703/MoneyPrinterTurbo/issues/85)
- **Pixelle web** (Streamlit multipage):
  - `1_🎬_Home.py` and `2_📚_History.py`.
  - Components `content_input`, `style_config`, `digital_tts_config`, `output_preview`, `settings`, `faq`.
  - Pipeline-specific UIs: `standard`, `asset_based`, `i2v`, `digital_human`, `action_transfer`, `api_workflows`.
  - A `batch_manager.py`.

  — [tree](https://github.com/ATH-MaaS/Pixelle-Video)
- **RVMB GUI**: Flask with routes `/`, `/backgrounds`, `/background/add` and a settings page (templates `index.html`, `backgrounds.html`, `settings.html`). Voice samples are bundled as mp3 for preview — [GUI.py](https://github.com/elebumm/RedditVideoMakerBot/blob/HEAD/GUI.py), [tree](https://github.com/elebumm/RedditVideoMakerBot)
- **short-video-maker UI**: React/Vite/Tailwind with three pages, `VideoCreator`, `VideoList` and `VideoDetails` — [src/ui/pages](https://github.com/gyoridavid/short-video-maker/tree/HEAD/src/ui/pages)
- **ShortGPT UI**: Gradio tabs for Short automation, Video automation, Video translation, Asset library and Config, on port 31415 — [tree](https://github.com/RayVentura/ShortGPT), [README](https://github.com/RayVentura/ShortGPT/blob/HEAD/README.md)
- **NarratoAI**: Streamlit `webui.py` with a "Video Review Interface" and Jianying draft export — [README-en](https://github.com/linyqh/NarratoAI/blob/HEAD/README-en.md)
- MPT's publish-ledger proposal (not merged) asked for "publish board" and "accounts" pages: per-video platform tags, the account that posted it, a work URL and remarks, with SQLite + add-only sync from the task folders — [PR #1656](https://github.com/harry0703/MoneyPrinterTurbo/pull/1656)

### Inferences
**Copy (fits a local stdlib server + vanilla JS with pipelines, channels and 3 gates)**
1. **One folder per video with a sortable ID** (Pixelle `YYYYMMDD_HHMMSS_xxxx`) and fixed stage filenames (`script.json`, `audio.mp3`, `subtitle.srt`, `frames/NN_*`, `preview.mp4`, `final.mp4`, `metadata.json`/`status.json`). Write JSON atomically (tmp + fsync + `os.replace`, as in MPT).
2. **A fixed stage enum with milestone percentages** plus `failed_stage`, `skipped_stages`, per-scene `current/total` and an optional remote sub-status. **1 s polling** from the dashboard. Add an explicit `awaiting_review` state at each gate; none of the projects has one.
3. **`stop_at` semantics** (MPT): run up to a gate, persist, and resume from the next stage using the approved artifacts instead of regenerating them.
4. **Cost gate** at script approval and preview approval: show the estimated paid calls, bind the approval to an input hash, never auto-retry paid calls, and store the remote job IDs.
5. **Preview reuse**: final render reuses the approved TTS and approved clips (MPT preview-fingerprint rule). Only changed scenes re-render (MPT video_project).
6. **History with "restore settings / duplicate"** (MPT) and a **per-channel done-registry** (RVMB `videos.json`) to stop the same topic being made twice.
7. **A small publish ledger** per channel (platform, URL, posted_at, status), built by scanning video folders in add-only mode, which is exactly the gap MPT users identified. Keep auto-upload off by default and record an AI-disclosure flag.
8. **Pipeline templates as data files** (Pixelle's `templates/` + `workflows/` JSON; MPT's portable presets), with secrets kept out of them.

**Avoid**
1. **Provider sprawl**: dozens of LLM/TTS/video gateways, many sponsor-driven (MPT). Pick 1–2 per modality behind a thin adapter.
2. **Unofficial or free endpoints as the default** (edge-tts, TikTok TTS) and **browser automation** (Selenium/Playwright) for upload or scraping. These cause the most recurring breakage.
3. **MoviePy/ImageMagick stacks.** Call ffmpeg directly (RVMB, and MPT's newer video_project use ffmpeg/ffprobe).
4. **Redis, Lua and queue/slot ownership machinery** (MPT `state.py`). That is multi-user server complexity; a single user needs a file-backed status and one worker.
5. **In-memory-only job state** (short-video-maker): status becomes "failed" after a restart.
6. **Cron "fully automated" posting** (MoneyPrinterV2) and "money printer" positioning. They conflict with YouTube's inauthentic/reused-content policy and with the user's human gates.
7. **UI frameworks with rerun/navigation state loss** (Streamlit problems in MPT). A vanilla JS SPA that reloads state from the server's JSON avoids this.
8. **"Local" defaults that silently hit paid cloud** (Pixelle/RunningHub). Make every paid path explicit and visible.

### Gaps
- No usage telemetry exists for any project, so "used vs bloat" is inferred from issue volume, maintainer statements and feature churn, not measured.
- Screenshots of the UIs (MPT `docs/webui-en.jpg`-style images) were not viewed. UI descriptions come from code and docs structure only.
