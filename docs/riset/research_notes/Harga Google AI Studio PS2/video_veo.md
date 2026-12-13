# Google Veo video models on Gemini API / AI Studio: pricing and capabilities (as of Dec 2026)

HEADLINE: Veo 3.1 preview model IDs on the Gemini API were SHUT DOWN on 22 Oct 2026. Google's replacement on AI Studio is Gemini Omni Flash (gemini-omni-1.2-flash), which supports 3-15 s clips, 9:16, native audio and up to 6 reference images. GA Veo remains on Vertex / "Gemini Enterprise Agent Platform". I could not retrieve an official Veo per-second price table for the current Vertex GA models (page truncated in fetch); Veo figures below are from official historical blog posts or secondary sources and are flagged.

## Price per second (USD) per model/tier/resolution?

### Takeaway
On AI Studio today the live video model is Gemini Omni 1.2 Flash at about $0.07/s (720p, audio included), $0.104/s (1080p), $0.209/s (4K), $0.023/s (360p), paid tier only. Veo 3.1 (Gemini API) was $0.40/s standard, $0.10-0.12/s Fast (after 7 Apr 2026), $0.05-0.08/s Lite, but those Gemini API Veo IDs are now shut down; I found no official current Veo price table.

### Cited Findings
- OFFICIAL (current, AI Studio pricing page): Gemini Omni 1.2 Flash (`gemini-omni-1.2-flash`) output video $12.00 per 1M tokens; 5,792 tokens/s at 720p, about $0.07/s; $0.023/s at 360p (1,931 tok/s); $0.104/s at 1080p with upsampling (8,688 tok/s); $0.209/s at 4K with upsampling (17,376 tok/s). 10 s 720p about $0.70; 15 s about $1.04. Input $1.50/1M (text/image/video). No separate audio price listed. Free tier "Not available". — [AI Studio pricing](https://aistudio.google.com/docs/pricing) (redirect of ai.google.dev/gemini-api/docs/pricing)
- OFFICIAL: Omni 1.1 Flash (deprecated) was about $0.10/s ($17.50/1M video tokens); from 3 Dec 2026 requests to 1.1 are routed to 1.2 and billed at 1.2 rates. — [AI Studio pricing](https://aistudio.google.com/docs/pricing); [Omni docs](https://aistudio.google.com/docs/omni)
- OFFICIAL: The pricing page text I could read (chars 0-100000 plus tail) returned no Veo rows, consistent with Veo being removed from the Gemini API. The last ~15k chars were not readable in my summarizer view for Omni/Veo, so a Veo row cannot be 100% excluded. — [AI Studio pricing](https://aistudio.google.com/docs/pricing)
- OFFICIAL (historical, 8 Sep 2025): Veo 3 $0.40/s (down from $0.75); Veo 3 Fast $0.15/s (down from $0.40); 1080p and 9:16 supported. — [Google Developers Blog](https://developers.googleblog.com/en/veo-3-and-veo-3-fast-new-pricing-new-configurations-and-better-resolution)
- OFFICIAL: Veo 3.1 Lite launched 31 Mar 2026 on Gemini API paid tier/AI Studio (paid preview), "less than 50% of the cost of Veo 3.1 Fast"; Veo 3.1 Fast price cut on 7 Apr 2026 (new figure not given in text, shown in an image). — [Google blog](https://blog.google/innovation-and-ai/technology/ai/veo-3-1-lite/)
- SECONDARY (press): Veo 3.1 Lite from $0.05/s at 720p; Fast was $0.15/s before the cut; standard about $0.40/s with audio. — [Decrypt](https://decrypt.co/363077/google-veo-3-1-lite-cuts-api-costs-half-openai-sora); [The Decoder](https://the-decoder.com/googles-veo-3-1-lite-cuts-video-generation-costs-by-more-than-half/)
- SECONDARY (search-snippet summary of The Decoder table, not verified on page): Lite $0.05 (720p) / $0.08 (1080p); Fast $0.10 (720p) / $0.12 (1080p) after 7 Apr; standard $0.40 at 720p and 1080p (4K reportedly $0.60 in some third-party guides). Treat as unverified.
- SECONDARY (user forum): Veo 3.1 Lite 8 s clip billed $0.40 = $0.05/s; AI Studio UI displayed "$0.05 per video" misleadingly. — [Google AI forum, May 2026](https://discuss.ai.google.dev/t/veo-3-1-lite-pricing-shows-0-05-per-video-but-actually-costs-8-times-more/143844)
- SECONDARY/unverified: third-party guides quote different video-only vs audio rates (e.g., Lite $0.03 video-only/$0.05-0.08 audio; Fast $0.08-0.25 video-only; standard $0.20 video-only). Not confirmed by Google; sources conflict. — [imagine.art](https://www.imagine.art/insights/Google-Veo-3.1-pricing) (via search summary)
- OFFICIAL: Vertex pricing for Veo is at the "Veo" section of the Google Cloud pricing page, which I could not read (truncated). — [Vertex pricing](https://cloud.google.com/vertex-ai/generative-ai/pricing#veo); [Lite blog](https://cloud.google.com/blog/products/ai-machine-learning/veo-3-1-lite-and-a-new-veo-upscaling-capability-on-vertex-ai)

### Inferences
- For a 15 s clip: Omni 1.2 Flash 720p about $1.04, 1080p about $1.56 (15 x 0.104), 4K about $3.13 (computed from per-second rates).
- Veo with/without audio split: Google's Veo 3/3.1 Gemini API prices were quoted as a single per-second rate that already included audio; I found no official video-only vs audio split for Gemini API.

### Gaps
- Official current per-second table for Veo 3.1 / Fast / Lite GA on Vertex (video vs audio, 720p/1080p/4K) not retrieved.
- Official post-7-Apr Fast price and Lite 1080p price not confirmed from Google text.

## Max duration per generation; does 15 s fit?

### Takeaway
Veo (all 3.x) maxes at 8 s per generation (4, 6 or 8 s), so 15 s does not fit. Gemini Omni 1.2 Flash does 3-15 s in one generation (default 10 s), so 15 s fits natively; extension goes to 30 s total.

### Cited Findings
- Veo 3.1 / Fast / Lite (Vertex): durations 4, 6 or 8 s; reference-image-to-video 8 s only; 24 fps mp4; up to 4 videos per prompt; us-central1 only. — [Vertex Veo 3.1 docs](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/veo/3-1-generate)
- Veo 3.1 Lite: 4, 6, 8 s. — [Google blog](https://blog.google/innovation-and-ai/technology/ai/veo-3-1-lite/)
- Omni 1.2 Flash: 3-15 s whole seconds, default 10 s; over 15 returns invalid argument. First/last-frame interpolation and per-turn extension limited to 3-10 s. Extension uses last 10 s of input as context, adds 3-10 s per turn, up to 30 s total; appends only. Uploaded-video extension unavailable in EEA/Switzerland/UK. — [Omni docs](https://aistudio.google.com/docs/omni)
- Veo 3.1 preview IDs (`veo-3.1-generate-preview`, `veo-3.1-fast-generate-preview`, `veo-3.1-lite-generate-preview`) shut down 22 Oct 2026. — [AI Studio video docs](https://aistudio.google.com/docs/video); [model page](https://aistudio.google.com/docs/models/veo-3.1-generate-preview)

### Inferences
- With Veo, a 15 s shot needs 2 generations (e.g., 8 s + extension) stitched; with Omni it is single-shot.

### Gaps
- Veo extension length per step/total on Vertex not retrieved.

## 9:16, reference images, dialogue/audio

### Takeaway
9:16 supported by Veo 3.x and Omni. Reference images: Omni up to 6 (3 per character, 2 characters); Veo 3.1 / Fast support reference ("asset") images on Vertex (count not listed; 8 s only), Lite does not. Audio is native and not separately priced on the Omni page.

### Cited Findings
- Omni 1.2 Flash: aspect 16:9 (default) and 9:16; resolutions 360p, 720p (default), 1080p (upscaled), 4k (upscaled); up to 6 reference images total, up to 3 per character for 2 characters; reference videos: 1 (up to 3 s) for 11-15 s outputs, up to 3 for 3-10 s outputs; native audio; spoken dialogue supported incl. when extending generated videos; English fully supported, others untested; no audio input/voice editing; no negative prompts, system instructions, temperature. — [Omni docs](https://aistudio.google.com/docs/omni)
- Veo 3.1 and Fast (Vertex): 9:16 and 16:9; reference images supported; Lite: reference images not supported, image-input not supported; sound generation supported; audio input not supported; prompts English. — [Vertex Veo 3.1 docs](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/veo/3-1-generate)
- Veo 3.1 preview model page: native synchronized audio, text input limit 1,024 tokens, 1 output video. — [model page](https://aistudio.google.com/docs/models/veo-3.1-generate-preview)
- Veo 3 / 3 Fast: 9:16 and 1080p supported (Sep 2025). — [Google Developers Blog](https://developers.googleblog.com/en/veo-3-and-veo-3-fast-new-pricing-new-configurations-and-better-resolution)

### Gaps
- Veo reference image max count (earlier Gemini API docs said up to 3 for 3.1, not re-verified here).
- Lip-sync quality claims: no official quantification found.

## Rate limits and free tier

### Takeaway
No free tier for Omni 1.2 Flash; paid tiers only. Veo on Gemini API was paid-only (Lite launched as paid preview) and is now shut down there.

### Cited Findings
- Omni 1.2 Flash rate limits: Tier 1 8 RPM / 40 RPD; Tier 2 16 RPM / 200 RPD; Tier 3 40 RPM / 2,000 RPD; free tier not supported. — [AI Studio rate limits](https://aistudio.google.com/docs/rate-limits)
- Omni pricing free tier "Not available". — [AI Studio pricing](https://aistudio.google.com/docs/pricing)
- Veo 3.1 Lite: "Paid tier of the Gemini API and Google AI Studio". — [Google blog](https://blog.google/innovation-and-ai/technology/ai/veo-3-1-lite/)
- Vertex Veo 3.1 quota: 50 per minute per base model (unit labelled inconsistently); Provisioned Throughput or fixed quota; batch/pay-as-you-go/deferred unsupported. — [Vertex Veo 3.1 docs](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/veo/3-1-generate)

### Gaps
- Veo-specific Gemini API rate limits: page no longer lists them (model shut down).
