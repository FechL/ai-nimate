# Render farm / job management and on-disk project structure for a small Blender + Remotion shorts pipeline

Scope: (a) sending Blender renders to one remote Windows laptop over Tailscale and tracking those jobs, (b) Remotion rendering, (c) folder, naming and versioning conventions from animation studios, and how to lay out a repo that mixes code and media. Research done 2026-12-13.

Notes on sources:
- flamenco.blender.org, docs.blender.org and studio.blender.org returned HTTP 403 to the fetch tool. Their content was read from the Markdown/RST source files in the official repositories on projects.blender.org, which build those sites. Citations point to the public doc URL, with the repo source where useful.
- The Flamenco CHANGELOG (main branch) was read directly, so version facts come from the primary source.

---

## Q1. Blender Flamenco 3.x: architecture, job types, task statuses, Windows workers, shared storage, fit for one remote worker; alternatives; packing; resume after interruption

### Takeaway
Flamenco (latest stable release 3.9.3, July 2026; 3.10 in development) is a small Manager + Worker system. It assumes **shared storage that every Worker sees immediately** and does not support cloud sync folders. A Linux Manager with one Windows Worker works if the Windows side maps the share to a **drive letter (no UNC)**, two-way variables translate paths, and Shaman stays off. Over Tailscale the Worker must be given `manager_url` by hand. For one laptop, a simpler "render package" (folder/zip + `.bat` calling `blender -b ... -a` with Overwrite off and Placeholders on) is a reasonable alternative. SheepIt is unsuitable for private work, B-Renderon is a local queue with no networking, and Deadline 10 is in maintenance mode.

### Cited Findings

**Versions / current state**
- Flamenco release history: 3.5 (2024-04-16), 3.6 (2024-12-01), 3.7 (2025-04-03), 3.8 (2025-12-05; Blender 5.0 support via BAT 1.21, web UI "Settings" editor for Manager config, multi-select of jobs/tasks, per-step task progress, Windows Manager-local storage can be an absolute path), 3.8.1–3.8.5 (Dec 2025–Mar 2026; SQLite WAL growth fixes, task log file-not-closed fix, Shaman GC fixes), **3.9 (2026-04-17)**, 3.9.1 (2026-05-08), 3.9.2 (2026-06-05), **3.9.3 (2026-07-23)**. "3.10 – in development" adds a Wake Lock slider, add-on options to submit only relative-path files or exclude patterns like `*.abc *.vdb`, BAT 2.2.0, and rejection of circular task dependencies. — [Flamenco CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)
- Breaking change in 3.9: "Render output overrides moved from the add-on into job types", so custom job types must be updated (see `py_render_settings` in `simple_blender_render.js`). 3.9 also makes the Manager **log an error when UNC paths are used for shared storage** and adds a `make-directory` command. — [Flamenco CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)
- 3.9.2 "Fixed file submission via Shaman on Windows". 3.9.3: jobs submitted via Shaman record enough info that deleting a job also deletes its files. — [Flamenco CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)
- A search summary of the official download page listed 3.9.2 as latest, while the CHANGELOG has a 3.9.3 entry dated 2026-07-23. The download page snippet may be stale; the CHANGELOG is the primary source. — [Flamenco download](https://flamenco.blender.org/download/); [CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)

**Architecture (Manager, Workers, add-on, API)**
- The Manager is configured by `flamenco-manager.yaml`. Key settings: `listen: :8080` (web UI, API and Shaman), `shared_storage_path`, `shaman: enabled`, `task_timeout: 10m`, `worker_timeout: 1m`, `blocklist_threshold: 3`, `task_fail_after_softfail_count: 3`, `database: flamenco-manager.sqlite`, `variables`, and `local_manager_storage_path: ./flamenco-manager-storage`. That last path is where "the Manager stores local files (e.g., logs, last-rendered images, etc.)". Workers never read it directly; it is exposed through the web UI. — [Manager configuration](https://flamenco.blender.org/usage/manager-configuration/)
- "Flamenco is implemented via OpenAPI… All communication between Flamenco Manager and the Worker, the web interface, and the Blender add-on is done via this API." The web UI links to self-documenting API docs where API calls can be run. — [Flamenco FAQ](https://flamenco.blender.org/faq/)
- 3.6 added scripted submission through `bpy.ops.flamenco.submit_job`. 3.5 added MQTT event publishing, which 3.8 made opt-in with `mqtt.client.enabled: true`. — [CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)
- Worker configuration (`flamenco-worker.yaml`, read from the working directory) has `manager_url`, `task_types` (e.g. `[blender, ffmpeg, file-management, misc]`), `restart_exit_code`, and `oom_score_adjust` (Linux only). If `manager_url` is blank, "the Worker will try to auto-detect the Manager on the network." Credentials are kept in `flamenco-worker-credentials.yaml`, on Windows under `C:\Users\UserName\AppData\Local\Blender Foundation\Flamenco`. Env vars: `FLAMENCO_HOME`, `FLAMENCO_WORKER_NAME`. — [Worker configuration](https://flamenco.blender.org/usage/worker-configuration/)
- Troubleshooting a Worker that can't find its Manager: check the Manager log for "auto-discovery" or "UPnP/SSDP" messages, open port 8080 in the firewall (Windows prompts during setup; third-party AV firewalls may need a manual rule), or pass the address directly with `flamenco-worker -manager http://192.168.0.1:8080/` or set it in the config file. — [Flamenco FAQ](https://flamenco.blender.org/faq/)
- If the Worker can't find Blender, the Manager can supply the path through a two-way variable named `blender` per platform. — [Flamenco FAQ](https://flamenco.blender.org/faq/)
- Workers can have tags and a sleep schedule, configured in the web UI. — [Flamenco FAQ](https://flamenco.blender.org/faq/)
- Flamenco cannot reliably pin a Worker to a specific GPU, because Blender has no reliable CLI GPU selection. — [Flamenco FAQ](https://flamenco.blender.org/faq/)

**Shared storage**
- Shared storage is "a place for files to be stored that can be accessed by all the computers in the farm". Flamenco assumes a file "is immediately available to any other worker". — [Shared Storage](https://flamenco.blender.org/usage/shared-storage/) (source: [repo md](https://projects.blender.org/studio/flamenco/src/branch/main/web/project-website/content/usage/shared-storage/_index.md))
- There are three modes. Working **directly on shared storage** is simple and efficient but doesn't isolate jobs: changed textures affect frames rendered afterwards. **Copying per job** is simple and isolated but not efficient, and submission can be slow. **Shaman** is efficient and isolated but not simple. For simplicity the docs suggest pointing `shared_storage_path` at your blend files with `shaman: enabled: false`. — [Shared Storage](https://flamenco.blender.org/usage/shared-storage/)
- Syncthing, Dropbox, Google Drive, OwnCloud and OneDrive "is not supported by Flamenco", because async sync doesn't guarantee files are present when the task runs. — [Shared Storage](https://flamenco.blender.org/usage/shared-storage/); [FAQ](https://flamenco.blender.org/faq/)
- On Windows, Flamenco "does not support UNC notation", so shares must be mapped to drive letters. Relative asset paths can't cross drives, so keep assets on the project drive or use symlinks. Assets referenced by absolute path are assumed valid on every Worker and are not copied, which suits large simulation caches. — [Shared Storage](https://flamenco.blender.org/usage/shared-storage/); UNC bug report: [issue #100540](https://projects.blender.org/studio/flamenco/issues/100540)
- Shaman relies on symlinks. A 3.5-era report with a macOS Manager and Windows Worker failed on symlinked blend files, and the suggested fix was to disable Shaman. — [issue #104335](https://projects.blender.org/studio/flamenco/issues/104335) (later 3.9.2 "Fixed file submission via Shaman on Windows": [CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md))
- Known pitfall: duplicated drive prefix (`Z:\` appearing twice) in the .blend path with a two-way variable on a bare drive root. — [issue #104216](https://projects.blender.org/studio/flamenco/issues/104216); see also [issue #104237](https://projects.blender.org/studio/flamenco/issues/104237) and the general Windows-shortcomings tracker [issue #99456](https://projects.blender.org/studio/flamenco/issues/99456)

**Multi-platform path translation (Linux Manager, Windows Worker)**
- Two-way variables do prefix replacement in both directions. Example:
  ```yaml
  variables:
    my_storage:
      is_twoway: true
      values:
      - platform: linux
        value: /media/shared/flamenco
      - platform: windows
        value: F:\flamenco
  ```
  At submission a path matching the client's platform is stored as `{my_storage}/renders/...`. At dispatch a Windows Worker gets `F:\flamenco\renders\...`. "If you change a job, you must resubmit it." — [Two-way variables](https://flamenco.blender.org/usage/variables/multi-platform/)
- 3.7 made path-to-variable conversion case-insensitive on all platforms (e.g. `S:\Flamenco`). — [CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)

**Job types and task types**
- Job types are JavaScript "job compiler scripts". The defaults are built into the Manager executable. Custom ones go in a `scripts/` directory next to `flamenco-manager` (e.g. `scripts/my_job_type.js`) and override built-ins of the same name. Each script defines `JOB_TYPE` (label + settings) and `compileJob(job)`, which builds tasks with `author.Task`, `author.Command` and `job.addTask`. Settings can have `eval` Python expressions (`bpy`, `C`, `abspath()`, `last_n_dir_parts()`…). — [Job Types](https://flamenco.blender.org/usage/job-types/)
- Task types decide which Worker may run a task: `blender`, `ffmpeg`, `file-management`, `misc`, plus any custom string ("Don't forget to configure your workers to run them!"). — [Job Types](https://flamenco.blender.org/usage/job-types/)
- Since 3.7, job compiler scripts load on demand, so editing them no longer needs a Manager restart. — [CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)
- The built-in scripts on `main` are `simple_blender_render.js` and `echo_sleep_test.js`. "Simple Blender Render" is described as "Render a sequence of frames, and create a preview video file". Settings: `frames`, `chunk_size` (default **1**, "Number of frames to render in one Blender render task"), `render_output_root`, `add_path_components`, `blendfile`, `fps`, `format`, `scene`. It emits `blender-render` commands per chunk, then a `preview-video` task (type `ffmpeg`) with a `frames-to-video` command. Video output formats (FFMPEG/AVI) are not supported by this job type. — [simple_blender_render.js](https://projects.blender.org/studio/flamenco/src/branch/main/internal/manager/job_compilers/scripts/simple_blender_render.js)
- Where rendered files go is decided by the job type. Custom job types can add settings (e.g. a sequence identifier) to control output paths. Flamenco can't split one still image across Workers. — [Flamenco FAQ](https://flamenco.blender.org/faq/)

**Job and task status model; failure handling**
- Job statuses: `under-construction`, `queued`, `active`, `completed`, `failed`, `cancel-requested`, `canceled`, `requeueing`, `paused` (marked not yet implemented in the doc; 3.7 fixed jobs stuck in `pause-requested`). Task statuses: `queued`, `active`, `completed`, `soft-failed` ("Same as queued, but previously failed on a Worker"), `failed`, `canceled`, `paused`. "Requeueing a job when some of its tasks are not `completed` will requeue these tasks only." — [Jobs, Tasks, Commands](https://flamenco.blender.org/usage/jobs-tasks-commands/); [CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)
- "A worker only gets to fail at a task once". The task then goes `soft-failed`, and other Workers may try until `task_fail_after_softfail_count` (default 3) is reached. A Worker failing several tasks of a type in one job is blocklisted for that type on that job (`blocklist_threshold: 3`). A job also fails when no Workers are left to do it. Offline or asleep Workers still count as available, so delete permanently-gone Workers. — [Failure handling](https://flamenco.blender.org/usage/failure-handling/)

**Resume after interruption / "skip existing frames"**
- Flamenco's built-in job type forces these render settings: `r.use_file_extension = True`, `r.use_overwrite = False`, `r.use_placeholder = False`, with the comment "Rescheduling should not overwrite existing frames." — [simple_blender_render.js](https://projects.blender.org/studio/flamenco/src/branch/main/internal/manager/job_compilers/scripts/simple_blender_render.js)
- Blender manual: **Overwrite** = "Overwrite existing files when rendering". **Placeholders** = "Create empty placeholder frames while rendering". The manual's "primitive render farm" hint: set up a shared network directory, "Disable *Overwrite*, enable *Placeholders*", and start as many machines as you like rendering to that directory. — [Blender Manual: Output properties](https://docs.blender.org/manual/en/latest/render/output/properties/output.html) (source: [manual RST](https://projects.blender.org/blender/blender-manual/src/branch/main/manual/render/output/properties/output.rst))
- Blender CLI flags: `-a/--render-anim`, `-s/--frame-start`, `-e/--frame-end`, `-j/--frame-jump`, `-f/--render-frame`, `-o/--render-output` (`//` = relative to blend file), `-E/--engine`, `-x/--use-extension`, `--python-expr`. **Argument order matters**: `blender --background test.blend --render-output /tmp --render-frame 1` works. Putting `--render-output` before the .blend fails because loading the file overwrites it, and putting it after `--render-frame` fails because the render has already happened. — [Blender Manual: Command line arguments](https://docs.blender.org/manual/en/latest/advanced/command_line/arguments.html) (source: [manual RST](https://projects.blender.org/blender/blender-manual/src/branch/main/manual/advanced/command_line/arguments.rst))

**Packing .blend files**
- File > External Data > **Pack Resources** marks all eligible external files as packed; the actual packing happens on next save. **Automatically Pack Resources** keeps packing new resources. Warning: "Some typically heavy external files, like videos from the Sequence Editor or Movie Clips, cannot be packed". Unpack can write files next to the blend (`//`) into grouped folders. — [Blender Manual: Packed Data](https://docs.blender.org/manual/en/latest/files/blend/packed_data.html) (source: [manual RST](https://projects.blender.org/blender/blender-manual/src/branch/main/manual/files/blend/packed_data.rst))
- Flamenco packs dependencies with Blender Asset Tracer (BAT). It went to BAT 1.21 in 3.8 (Blender 5.0 + Geometry Nodes simulation caches), BAT 2.0 in 3.9, 2.0.5 in 3.9.1 (fix for blends mixing regular and packed linking), 2.1.0 in 3.9.2, and 2.2.0 in 3.10-dev. — [CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)

**Alternatives**
- **SheepIt**: a volunteer-based distributed farm that "doesn't own machines that render". Points are based on render time. — [SheepIt FAQ](https://www.sheepit-renderfarm.com/faq). Project files go to other people's machines ("encrypted, but that will not stop knowledgeable and determined attacker"). — [GameDev.tv blog](https://blog.gamedev.tv/using-sheepit-render-farm/). The terms require running the client only on machines you own or have the owner's permission for. — [SheepIt Terms](https://www.sheepit-renderfarm.com/termsofuse). A forum post claims an own-machines-only option, but no official doc confirmed it (search summary, unverified).
- **B-Renderon** (paid, Superhive/Blender Market) is a standalone batch queue: different Blender versions per job, scenes/view layers/cameras, timers, parallel items, shutdown when done, per-job logs with average time per frame. Its FAQ says it does not provide network functions, though users build "local farms" with watch folders, and the developer suggests the overwrite-off + placeholders-on method to split one job across PCs. — [B-Renderon FAQ](https://superhivemarket.com/products/b-renderon/faq); [BlenderArtists thread](https://blenderartists.org/t/b-renderon-standalone-render-manager-for-blender/1152894)
- **AWS Thinkbox Deadline 10** entered maintenance mode on 2025-11-07. Feature work moved to Deadline Cloud, existing installs keep working with security and critical fixes, and the Thinkbox UBL Marketplace stopped working. — [Digital Production, 2025-10-23](https://digitalproduction.com/2025/10/23/deadline-10-enters-maintenance-mode-for-studios/)
- **Flamenco author's view** (SIGGRAPH 2025 talk titled "Please Don't Write a New Render Farm"): customise Flamenco via job types rather than writing a new farm. Only the title and a link to a 3.8 SIGGRAPH build were seen in search. — [talks.stuvel.eu](https://talks.stuvel.eu/2025-08-siggraph/index-siggraph-2025-flamenco.html)

### Inferences
- **Fit for one remote Windows laptop over Tailscale.** Flamenco works for this but is heavier than needed. It needs (1) an SMB share exported from the Linux PC (Samba) and mapped to a fixed drive letter on Windows over the tailnet IP or MagicDNS name, (2) a two-way variable (`linux: /srv/farm`, `windows: R:\`), (3) `shaman: enabled: false`, and (4) `manager_url: http://<linux-tailscale-name>:8080/` set by hand. Auto-discovery uses UPnP/SSDP (LAN multicast), so it shouldn't be expected to work across Tailscale (see Gaps). The payoff is a web UI with job/task status, retries, per-task logs and a frames-to-video preview, which matches the "tracking" requirement.
- **WAN/SMB risk.** Reading the .blend and textures and writing EXR/PNG frames over SMB through Tailscale may be slow or fragile on a friend's home connection. A middle path is Flamenco's "copy per job" approach: a custom job type whose first `file-management` task copies a pre-packed render package to a local folder on the laptop, then renders locally, then copies frames back. This is feasible because job types are just JS + task types, but not documented as a recipe.
- **Simplest robust option for one node: a "render package".** Pack Resources (videos can't be packed, so use image sequences for VSE inputs), make paths relative, then zip the `.blend` with a `render.bat` that runs `blender.exe -b scene.blend --python-expr "import bpy; r=bpy.context.scene.render; r.use_overwrite=False; r.use_placeholder=True" -o //frames/####### -s S -e E -a`. Order matters: blend file first, then settings and output, then `-a`. Re-running the `.bat` after an interruption skips finished frames. One caveat: placeholders left by a crash are 0-byte files that must be deleted before re-running. Flamenco itself uses Placeholders=False and relies on task-level requeue instead.
- Status tracking for the package approach can mimic Flamenco's model with a small JSON/SQLite record per job (`queued/active/completed/failed/soft-failed`, chunked frame ranges, per-chunk log file). Sync it back with rsync/scp over Tailscale rather than a sync folder.
- SheepIt is a poor fit for unreleased channel content (privacy) and adds no value for a single private node. B-Renderon is useful on the laptop only as a local queue. Deadline is overkill and in maintenance mode.

### Gaps
- No official Flamenco documentation or community write-up was found for Tailscale specifically (MagicDNS, ACLs, SMB over tailnet performance). Whether SSDP auto-discovery works over Tailscale was not verified.
- No source was found for the oft-repeated advice to save blends with **compression off** for farm or packing workflows. It wasn't confirmed by Flamenco or Blender docs in this pass.
- Flamenco authentication or security: no doc confirming whether the Manager API or web UI has any auth was found. Assume it should only be reachable inside the tailnet.
- CrowdRender's current (2025–2026) status and Blender 4.x/5.x support were not researched due to the tool-call budget.
- The Flamenco download page could not be fetched (403), so the "latest version" is taken from the CHANGELOG (3.9.3, 2026-07-23), which conflicts with a search snippet saying 3.9.2.

---

## Q2. Remotion rendering pipelines: local vs Lambda, renderMedia progress, project structure, per-video data in short-video generators

### Takeaway
For a budget single-user pipeline, self-hosted rendering (`bundle()` → `selectComposition()` → `renderMedia()` or the CLI) on the Linux PC is the cheapest per render. Remotion's own comparison recommends Lambda for most people for speed and scalability, but notes self-hosting means building your own queueing, progress and logging. `renderMedia()` gives an `onProgress` callback that can feed a dashboard. Short-video generators keep one template in `src/` and per-video data as JSON props, or a per-video folder under `public/content/<slug>/` (official prompt-to-video template). The Free License covers individuals and organizations of up to 3 people, including automated renders.

### Cited Findings
- `renderMedia()` (from `@remotion/renderer`, server-side) takes `serveUrl` (bundle path or URL from `bundle()`), `composition` (from `selectComposition()`/`getCompositions()`), `codec` (e.g. `'h264'`), `outputLocation` ("Must be a file path (not a folder)"; omitted → buffer), `inputProps` (must match those given to `selectComposition()`), and `concurrency` (number, `'50%'`, or null; default half the CPU threads, capped at 8). — [renderMedia()](https://www.remotion.dev/docs/renderer/render-media)
- `onProgress` gives `progress` (0–1), `renderedFrames`, `encodedFrames`, `stitchStage` (`'encoding'` | `'muxing'`), `renderedDoneIn`, `encodedDoneIn`. `onStart` gives `frameCount`, `parallelEncoding`, `resolvedConcurrency`. Cancellation uses `cancelSignal` from `makeCancelSignal()`. — [renderMedia()](https://www.remotion.dev/docs/renderer/render-media)
- Server-side options compared:
  - **Lambda** is the fastest. It renders chunks in parallel across functions, has webhooks and cost estimation, and is recommended for most people. Compute costs more, there's no GPU, and no AV1.
  - **Vercel Sandbox** has no distributed rendering and an 800 s function timeout. Use `detached: true` and poll `getRenderProgress()`.
  - **Cloud Run** is cheaper, but alpha.
  - **Self-hosted Node/Bun** has the "cheapest compute per render" and maximum flexibility, with a GPU guide available. You pay for idle time and "must build and manage queueing, traffic spikes, progress reporting, error handling, logging, and server provisioning". Distributed rendering must be custom-built.
  - **Cloudflare Containers** is a proof of concept.

  — [Comparison of SSR options](https://www.remotion.dev/docs/compare-ssr)
- Input props must be a JSON-serializable object. On the CLI the value can be JSON or a **path to a JSON file**. Default props act as placeholders in Studio. — [Passing props](https://www.remotion.dev/docs/passing-props); [Input props](https://www.remotion.dev/docs/terminology/input-props)
- Remotion's official **template-prompt-to-video** has `cli/` (generator: `cli/service.ts` for voice, `cli/timeline.ts` for timeline), `src/` (with `src/Root.tsx` loading the timeline **by project name**), per-story folders such as `public/content/history-of-venus` holding a `timeline.json` plus generated images and audio, and `.env.example`. `npm run gen` asks for a title and topic, then generates text, images and audio with timestamps. For remote rendering the README says to pass a timeline URL as a prop and upload assets so the timeline references URLs, not local file names. — [remotion-dev/template-prompt-to-video](https://github.com/remotion-dev/template-prompt-to-video)
- A community "short video creator" skill keeps per-video props in `props/{slug}.json` next to a shared `src/Root.tsx` and renders with `--props=props/{slug}.json`. Treat it as a community pattern, not official. — [skills.lc short-video-creator](https://www.skills.lc/hoanghd218/hoang-ai-marketing/hoanghd218-hoang-ai-marketing-claude-skills-short-video-creator-skill-md)
- Nx offers a monorepo template placing the Remotion project in `apps/video`. — [Nx Remotion template](https://nx.dev/docs/templates/remotion)
- License: the Free License covers individuals and "organizations… with up to 3 people", including incorporated ones with headcount ≤3. There is "no difference in functionality" from the Company License, and you can automate any number of renders locally or in the cloud. Larger companies need a Company License. The license file says it will "slightly change" in Remotion 5.0. — [License FAQ](https://www.remotion.dev/docs/license/faq); [LICENSE.md](https://github.com/remotion-dev/remotion/blob/main/LICENSE.md). Pricing figures were inconsistent across Remotion pages in search results (e.g. $25/seat/month "Creators" vs. different minimum-spend numbers for automation/enterprise). — [Pricing](https://www.remotion.dev/docs/license/pricing)

### Inferences
- For one user making shorts, render locally on the Linux PC with a small Node script per job: `bundle()` once per template version, then `selectComposition()` + `renderMedia()` per video, with `inputProps` loaded from the per-video JSON. Log the `onProgress` fields to a per-job log or JSON status file that the dashboard polls. This matches the "you must build progress reporting/logging" caveat.
- Lambda only becomes worthwhile if volume or turnaround grows. It needs assets at URLs (as the prompt-to-video README notes for remote rendering), which conflicts with a local media folder layout.
- Keep the Remotion **template code** in the git repo (e.g. `pipeline/remotion/` or `apps/video`) and the **per-video data** (timeline/props JSON, generated audio and images, renders) in the per-video working folder outside git. Then pass the folder or its JSON as props. Because `public/` is bundled, large per-video media in `public/content/<slug>` bloats every bundle, so a symlink or a static file server for media is preferable at scale. This is an inference from bundle mechanics and wasn't explicitly documented in sources read.
- Remotion can render on the Windows laptop too, since Node is cross-platform, but there's no built-in distributed mode. Splitting a video across machines would be custom (frame ranges + concat). For 30–60 s shorts that's rarely worth it.

### Gaps
- Exact Remotion version (4.x vs 5.0 release status) as of Dec 2026 and the precise 5.0 license change were not confirmed.
- Lambda per-render cost figures for short vertical videos were not collected.
- GPU acceleration guidance for local Remotion rendering (the "GPU setup guide" mentioned on the comparison page) was not read.

---

## Q3. Animation/VFX pipeline folder, naming and versioning conventions (Blender Studio, Kitsu/Gazu, Prism, AYON/OpenPype, ftrack)

### Takeaway
Studios split **version-controlled work files** (small `.blend`s, configs, in git/SVN) from a **shared, non-versioned media area** (previews, renders, frames, editorial exports). They organise production as `assets/` vs `shots/` (sequence → shot), use lowercase names with hyphens between fields and underscores inside fields, and put a `vNNN` suffix only on **renders and exports**. Work files rely on version-control history, or on numbered workfiles in Prism/AYON. Pipelines like AYON template every path from a configurable root and put the version in every publish path so iterations never overwrite each other.

### Cited Findings

**Blender Studio (current pipeline docs in blender-studio-tools repo)**
- Rules: "No caps, no gaps" (lowercase, no whitespace), no special characters, "Underscores are allowed as spacing, dashes to separate items", keep hierarchy from wide to narrow, and use dot notation for a variant or representation. — [Blender Studio: File & Naming Conventions](https://projects.blender.org/studio/blender-studio-tools/src/branch/main/docs/pipeline/file-and-naming-conventions/intro.md) (published at [studio.blender.org/tools/naming-conventions](https://studio.blender.org/tools/naming-conventions/introduction))
- Template: `{show_prefix:optional}-{type:only for assets}-{name}.{variant:optional}-{task}-v{version:optional}_{version_info:optional}.{extension}`. **version (v001, v002) "only for renders and exports, not for work files as they have a history on Git"**. Variant is also only for exports and renders. `version_info` (720p, lowres, cache) means the content is the same. Examples: `char-gabby-rigging.blend`, `char-gabby-shading-v001.mp4`, `char-gabby.red-shading-v006.png`. Asset task identifiers: reference, concept, design, sculpting, modeling, shading, rigging. — [same](https://projects.blender.org/studio/blender-studio-tools/src/branch/main/docs/pipeline/file-and-naming-conventions/intro.md)
- Shot ID `010_0030` uses a 3-digit sequence and 4-digit shot, "incremented by 10 at creation" (leaving room for inserts). Shot file: `140_0010-anim.blend` (task: layout, anim, lighting, comp, fx, sim_hair…). Location: `project_files/pro/shots/140_credits/140_0010/140_0010-anim.blend`. — [same](https://projects.blender.org/studio/blender-studio-tools/src/branch/main/docs/pipeline/file-and-naming-conventions/intro.md)
- Project files tree (marked "Work in Progress", proposal adopted Oct 2023):
  - `project_files/pro/` holds production files: `assets/{chars,props,sets,lib,maps,lgt,cam,fx,poses,nodes,scripts}`, `shots/<seq>/<shot>/`, and `config`.
  - `pre/` is pre-production, "like a sandbox, can be messy".
  - `dev/` holds concepts, boards and tests.
  - `edit/` holds the editorial `my_project_edit-v001.blend`.
  - There are also `.blender_project`, `promo` and `tools`.
  - Each asset folder holds the blend file, a `published` folder and a `maps` folder. "`pro` folder should be the very structured one".

  — [Blender Studio: Project Files Folder Structure](https://projects.blender.org/studio/blender-studio-tools/src/branch/main/docs/pipeline/file-and-naming-conventions/project-files-folder-structure.md)
- Shared folder: "mainly meant for content that should not be stored in Git". `shared/editorial/footage/{dev,pre,pro,post}/<sequence>/` holds `sequence_previews/`, `thumbnails/` and per-shot folders. Examples: `pro/010_intro/010_0010/010_0010-lighting/010_0010-lighting-v001.mp4`, final frames in `post/010_intro/010_0010/010_0010-lighting/000001.exr`, edit exports in `editorial/export/` with old ones moved to `export/_archive/`. Also `editorial/{audio,deliver}` and `shared/artifacts` (Blender and add-on builds). — [Blender Studio: Shared Folder Structure](https://projects.blender.org/studio/blender-studio-tools/src/branch/main/docs/pipeline/file-and-naming-conventions/shared-folder-structure.md)
- Datablock naming inside Blender uses type-prefixed collection roots (`CH-elder_sprite`, `LI-rock_large_013`) and a `TMP` prefix for placeholders, to keep datablock names unique and avoid override issues. — [Blender Studio in-file prefixes (search summary)](https://studio.blender.org/pipeline/naming-conventions/in-file-prefixes)

**Prism Pipeline**
- Default project root: `00_Pipeline` (configs, error logs; "usually you don't need to touch"), `01_Management` (schedules and docs; Prism doesn't write there), `03_Production` (all assets and shots, including scenefiles, caches, playblasts, renders). Each asset or shot gets `Export`, `Playblasts`, `Renders`, `Scenefiles` subfolders. — [Prism: Folder Structure](https://prism-pipeline.com/docs/latest/general/folderStructure/)
- Folder layout is template-driven (Project Settings > Folder Structure). "Backup scenefiles on publish" changes the structure, so don't change it mid-project. Product/media versions can match the scenefile version or be "highest existing version… incremented by 1". "Use master product versions" gives a push workflow. — [Prism: Project Settings](https://prism-pipeline.com/docs/latest/general/settings/project/); [Project Browser](https://prism-pipeline.com/docs/latest/general/Project%20Browser/)

**AYON (successor of OpenPype)**
- Roots are storage locations defined per platform and referenced in templates as `{root[work]}`. Multiple roots are allowed (e.g. separate work and renders). — [AYON: Project Anatomy](https://help.ayon.app/en/articles/3815114)
- Work template example: `{root[work]}/{project[name]}/{hierarchy}/{folder[name]}/work/{task[name]}`. Publish template: `{root[work]}/{project[name]}/{folder[path]}/publish/{product[type]}/{product[name]}/{@version}`. There are also Hero, Delivery and Staging templates. Versions are "v" plus 3-digit padding (`v001`). Publish templates should include the version so each iteration is isolated. Don't change anatomy mid-production. — [AYON: Project Anatomy](https://help.ayon.app/en/articles/3815114)
- During publishing AYON copies exported files from a staging directory into the official publish directory. — [AYON core API docs (search summary)](https://docs.ayon.dev/ayon-core/latest/autoapi/client/ayon_core/pipeline/publish/lib.html)

**Kitsu / Gazu (production tracking)**
- Gazu is the Python client for Kitsu. It sets task status via comments and publishes previews (`gazu.task.publish_preview`). Blender Studio's tools integrate with Kitsu (blender-kitsu add-on). — [Gazu examples](https://gazu.cg-wire.com/); [CGWire blog 2026: low-res previews from Blender to Kitsu](https://blog.cg-wire.com/blender-kitsu-low-res-preview/); [Blender Studio Kitsu issue](https://projects.blender.org/studio/blender-studio-tools/issues/101)
- A typical Kitsu status flow is Todo → WIP → Pending Review → Approved, with custom statuses like Retake and On Hold common. This came from a third-party mirror of Kitsu docs, so it is secondary. — [Kitsu tasks (mintlify mirror)](https://www.mintlify.com/cgwire/kitsu/features/tasks)

### Inferences
- Mapping to a shorts pipeline: treat a **channel** as a "show" and each **video** as a "shot" (or a sequence when a short has multiple Blender scenes). Use a stable sortable ID such as `<chan>_<NNNN>` (e.g. `kids_0010`, incremented by 10 like Blender Studio), or a date-based ID if order matters less.
- Apply Blender Studio's rule directly. Work files (`.blend`, Remotion props JSON, scripts) have **no version suffix** and live under version control or in a per-video `work/` folder. Every render or export gets `-vNNN` (e.g. `kids_0010-anim-v003.mp4`, `kids_0010-final-v002_1080x1920.mp4`) and is never overwritten. Old exports move to `_archive/`.
- Adopt the AYON idea of **roots**: every path in pipeline code should be `{DATA_ROOT}/...`, with `DATA_ROOT` set per machine (Linux `/srv/animate-data`, Windows `R:\`). This lines up with Flamenco's two-way variables.
- A Kitsu-style status vocabulary (todo/wip/review/approved/retake) suits per-video *creative* status. A separate Flamenco-style vocabulary (queued/active/completed/failed) suits *render jobs*. Keeping the two distinct avoids confusion in the dashboard.

### Gaps
- ftrack folder/naming conventions were not researched (budget). OpenPype docs were not read separately, since AYON is its successor.
- Blender Studio's newer project folder docs are marked WIP (Oct 2023). Whether the Charge/Gold/"Singularity" productions changed this was not verified.
- The official Kitsu docs page on statuses was not fetched directly (only a mirror).

---

## Q4. Laying out a repo that mixes a web dashboard, pipeline templates, channel workspaces, per-video folders, large media, archives, research and planning docs

### Takeaway
Both studio practice and Git hosting limits point the same way. Keep **code, templates, configs and docs in git**. Keep **media, renders, generated assets and archives in a separate data root** referenced by an env var or config root, never in git. Use Git LFS only for a few small binary templates if needed. This mirrors Blender Studio's git/SVN `project_files` vs `shared/` split, Prism's `00_Pipeline`/`01_Management`/`03_Production` split, and AYON's platform-specific roots.

### Cited Findings
- GitHub: Git warns on files >50 MiB, GitHub blocks files >100 MiB, and browser uploads are limited to 25 MiB. Repos should "remain small, ideally less than 1 GB, and less than 5 GB is strongly recommended". Files beyond the limit need Git LFS. GitHub suggests Releases for distributing large binaries and says Git is not a backup tool. — [GitHub Docs: About large files](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)
- Blender Studio: the shared folder "is mainly meant for content that should not be stored in Git". Previews, renders and editorial exports live there, while work files live in the versioned `project_files` tree. Work files carry no version suffix "as they have a history on Git". — [Shared Folder Structure](https://projects.blender.org/studio/blender-studio-tools/src/branch/main/docs/pipeline/file-and-naming-conventions/shared-folder-structure.md); [File & Naming Conventions](https://projects.blender.org/studio/blender-studio-tools/src/branch/main/docs/pipeline/file-and-naming-conventions/intro.md)
- Prism keeps pipeline config (`00_Pipeline`), management docs (`01_Management`) and production data (`03_Production`) as separate top-level areas. — [Prism: Folder Structure](https://prism-pipeline.com/docs/latest/general/folderStructure/)
- AYON resolves all paths from named roots set per platform. — [AYON: Project Anatomy](https://help.ayon.app/en/articles/3815114)
- Flamenco's shared storage must be a real shared filesystem, not a sync folder. Absolute paths are assumed valid everywhere, and relative paths can't cross Windows drives. — [Flamenco Shared Storage](https://flamenco.blender.org/usage/shared-storage/)
- Nx's Remotion template puts the video project under `apps/video` in a monorepo, which suits a repo that also holds a web dashboard. — [Nx Remotion template](https://nx.dev/docs/templates/remotion)

### Inferences
Suggested layout, synthesised from the sources above (an inference, not a cited standard):

```
animate/                         # git repo: code + templates + docs only
├── apps/
│   └── dashboard/               # web dashboard (reads DATA_ROOT, job status JSON/SQLite)
├── pipeline/
│   ├── blender/                 # template .blend (small; LFS only if needed), python scripts, render.bat template
│   ├── remotion/                # Remotion project: src/compositions, Root.tsx, small public/ brand assets
│   ├── flamenco/                # custom job-type .js files (symlinked into Manager's scripts/)
│   └── tools/                   # CLI: new-video, submit-render, package-render, publish
├── channels/
│   └── <channel>/channel.yaml   # brand config, prompts, defaults (text only)
├── docs/
│   ├── research/                # research notes (this file)
│   └── planning/
├── .env.example                 # ANIMATE_DATA_ROOT=/srv/animate-data
└── .gitignore                   # *.mp4 *.mov *.wav *.exr *.png renders/ out/ .env node_modules/ *.blend1

$ANIMATE_DATA_ROOT/              # NOT in git; backed up separately; SMB-shared to the laptop
├── channels/<channel>/videos/<chan>_<NNNN>/
│   ├── video.json               # metadata + status (todo/wip/review/approved/published)
│   ├── work/                    # unversioned work files: script.md, props.json/timeline.json, scene.blend
│   ├── assets/                  # generated images/audio/voice for this video
│   ├── renders/<chan>_<NNNN>-anim-v001/######.png   # frame sequences, versioned folders
│   ├── exports/<chan>_<NNNN>-final-v001_1080x1920.mp4  # never overwritten; old -> _archive/
│   └── logs/                    # per-job logs (render, remotion, upload)
├── farm/                        # Flamenco shared_storage_path / render packages in & out
└── archive/                     # finished/abandoned videos moved whole, read-only
```

- Pipeline code should never hardcode paths. Resolve `ANIMATE_DATA_ROOT` (from env or `.env`) and build paths from the ID, as AYON does with `{root[work]}`. The Windows laptop sees the same root as a mapped drive letter through Flamenco two-way variables, or receives packaged copies.
- Use `.gitignore` for all media by extension and by folder. Reserve Git LFS for the few binary *templates* (template `.blend`, fonts, logo PNG) if they must be versioned, given GitHub's 50/100 MiB thresholds and the 1–5 GB repo guidance.
- Treat `exports/` as **publish** (immutable, versioned) and `work/` as **work** (mutable). This is the work vs publish split that AYON and Prism formalise.
- Archives: move a finished video folder whole into `archive/`, so IDs stay stable and links in `video.json` keep working relative to the folder.

### Gaps
- No single authoritative source prescribes a repo layout for "dashboard + pipeline + media". The structure above is a synthesis.
- Specific guidance from data-science project conventions (e.g. immutable raw data folders, env-var data roots) was not fetched in this pass.
- Backup strategy for the data root (restic/borg, NAS) was not researched.

---

## Q5. How these tools record per-task job logs on disk and expose them

### Takeaway
Flamenco writes one append-only text log per task on the Manager, at `{local_manager_storage_path}/job-{first 4 chars of job UUID}/{job UUID}/task-{task UUID}.txt`. Lines are RFC3339-timestamped, updates are streamed live to the web UI, the UI tail shows the last 2 KB, and the logs are available through the OpenAPI API. Remotion gives you progress callbacks but leaves logging to you. B-Renderon keeps per-job logs with per-frame timing.

### Cited Findings
- Flamenco task logs: `Filepath()` joins `localStorage.ForJob(jobID)` with `task-<taskID>.txt`. `writeToDisk` does `os.MkdirAll` then opens with `O_APPEND|O_CREATE|O_WRONLY`. `WriteTimestamped` prefixes an RFC3339 timestamp. Each write is also broadcast via `BroadcastTaskLogUpdate`. `Tail()` returns at most the last **2048 bytes** (`tailSize`), trimmed to a line boundary. `TaskLogSize()` stats the file. `RotateFile()` rotates the log, with the rotation policy in another file. Per-task locks serialise reads and writes. — [task_logs.go](https://projects.blender.org/studio/flamenco/src/branch/main/internal/manager/task_logs/task_logs.go)
- Job directory: `relPathForJob(jobUUID)` = `filepath.Join("job-"+jobUUID[:4], jobUUID)` under the storage root. — [local_storage.go](https://projects.blender.org/studio/flamenco/src/branch/main/internal/manager/local_storage/local_storage.go)
- The storage root is `local_manager_storage_path` (default `./flamenco-manager-storage`), used for "logs, last-rendered images, etc.". Workers don't access it, and it's viewed via the web UI. — [Manager configuration](https://flamenco.blender.org/usage/manager-configuration/). Since 3.8 it can be an absolute path on Windows. — [CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)
- All Manager, Worker, UI and add-on communication goes through a self-documenting OpenAPI. The web UI links to interactive API docs. — [Flamenco FAQ](https://flamenco.blender.org/faq/). 3.8.2 fixed a case where a task log file was not closed. 3.8 added per-step progress for commands, tasks and jobs. 3.5 added MQTT event publishing (opt-in since 3.8). — [CHANGELOG](https://projects.blender.org/studio/flamenco/src/branch/main/CHANGELOG.md)
- Remotion self-hosted rendering leaves "progress reporting, error handling, logging" to the user. `renderMedia()` supplies `onStart` and `onProgress` data (frames rendered and encoded, stage, timings). — [Compare SSR](https://www.remotion.dev/docs/compare-ssr); [renderMedia()](https://www.remotion.dev/docs/renderer/render-media)
- B-Renderon logs each job including average render time per frame and total queue time. One user reported the queue was lost and logs were stale after a restart. — [B-Renderon FAQ/listing](https://superhivemarket.com/products/b-renderon/faq); [Superhive listing](https://superhivemarket.com/products/b-renderon)
- Kitsu records status changes as comments on tasks, with optional preview attachments, through Gazu. — [Gazu examples](https://gazu.cg-wire.com/)

### Inferences
- A homegrown tracker can copy Flamenco's design: one directory per job (`logs/<job-id>/`), one append-only `task-<n>.txt` per chunk with timestamped lines, a small status record (SQLite or JSON) holding status per task, and a "tail" endpoint returning the last ~2 KB for the dashboard. For Blender, capture stdout of `blender -b` per chunk. For Remotion, write `onProgress` snapshots as JSON lines.
- If Flamenco is adopted, the dashboard can read job and task status and logs from the Flamenco API, or subscribe to MQTT events, instead of reimplementing tracking. Per-video folders can then just store the Flamenco job ID.

### Gaps
- Exact Flamenco REST endpoint names for fetching a full task log or tail were not read from the OpenAPI spec (`pkg/api/flamenco-openapi.yaml`), only inferred from function names.
- Flamenco log rotation behaviour (`rotateLogFile`, e.g. on requeue) was not read.
- Deadline's and SheepIt's log storage were not researched.
