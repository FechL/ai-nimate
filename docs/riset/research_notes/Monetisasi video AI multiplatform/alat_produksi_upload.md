# Production and publishing toolchain for AI-assisted Indonesian 9:16 shorts (YT Shorts, TikTok, IG Reels, FB Reels), as of Nov 2026

Labels: **VERIFIED** = official vendor or platform page read in this session (Nov 29, 2026). **UNVERIFIED** = third-party source, a search snippet only, or background knowledge. Check these before relying on them. Monetization is covered in the other notes in this folder and is not repeated here.

## 1. One universal export spec and safe zones

### Takeaway
One master file is practical: MP4, H.264 + AAC, 1080x1920, 9:16, 30 fps, **at most 60 s**, well under 500 MB. 60 s is the safest cap because YouTube blocks any Short over 1 minute that has an active copyright claim. For safe zones, keep text and faces away from the top ~14%, the bottom ~35% and ~6% at each side. Those Meta-derived figures are UNVERIFIED but are the tightest common margins. TikTok publishes downloadable safe-zone files rather than percentages.

### Cited Findings
- VERIFIED: YouTube Shorts can be up to 3 minutes and must be square or vertical. Uploads on or after Oct 15, 2024 that meet the ratio are classified as Shorts automatically. — [YouTube Help 15424877](https://support.google.com/youtube/answer/15424877)
- VERIFIED: "Any Short that is over one minute in duration with an active copyright claim of any type" is blocked globally: no playback, no recommendation, no monetization. There is no channel penalty, and Shorts under 1 minute are exempt. — [YouTube Help 15424877](https://support.google.com/youtube/answer/15424877)
- VERIFIED (TikTok ads, not organic): 9:16 recommended at a minimum of 540x960. Accepted formats are .mp4/.mov/.mpeg/.3gp/.avi, length up to 10 min, file size 500 MB or less, bitrate at least 516 kbps. — [TikTok Ads Help: In-Feed Ads](https://ads.tiktok.com/help/article/tiktok-auction-in-feed-ads)
- VERIFIED: TikTok's safe zone "depends on orientation, caption length, and any additional formats." TikTok provides downloadable LTR safe-zone overlay files (RTL for Arabic), plus separate files for videos with anchors. The same page gives no percentages. — [TikTok Ads Help](https://ads.tiktok.com/help/article/tiktok-auction-in-feed-ads)
- VERIFIED: the TikTok Content Posting API accepts video/mp4, video/quicktime and video/webm uploads. — [TikTok Developers: Direct Post](https://developers.tiktok.com/doc/content-posting-api-reference-direct-post)
- UNVERIFIED: Meta Reels safe zone is about 14% top, 35% bottom and 6% sides, roughly 269 px / 672 px / 65 px on 1080x1920. Sources attribute it to Meta's Ads Guide, but Meta has moved those pages. Some guides cite a 40% bottom margin for ads with disclaimers. These margins apply to ads; organic Reels have no official equivalent. — [billo.app](https://billo.app/blog/meta-ads-safe-zones), [adnabu](https://blog.adnabu.com/meta-ads/meta-safe-zones/), [Strike Social safe-zone templates](https://strikesocial.com/blog/maximize-ad-visibility-and-cut-through-the-noise-with-safe-zone-guides)
- Not readable: the Meta Business Help "Requirements for Facebook Reels" page returned no body text, so Meta's Reels specs are not verified. — [facebook.com/business/help/1197310377458196](https://www.facebook.com/business/help/1197310377458196)

### Inferences
- Recommended master (UNVERIFIED as a single spec, but every value sits inside known platform limits): MP4 container, H.264 High profile, 1080x1920, constant 30 fps (or 24/25 for animation), about 8–12 Mbps VBR, AAC-LC 48 kHz stereo at 128–320 kbps, `-movflags +faststart`, length 15–60 s, file size well under 250 MB.
- Burn in subtitles in the middle band, roughly 15–60% of frame height from the top. That clears the TikTok and Reels caption/CTA area at the bottom, the right-side action buttons and the top header. Check by laying the official TikTok safe-zone file over a frame.
- YouTube Shorts has no official pixel safe zone in its help pages. Designing to the Meta and TikTok margins covers Shorts too (UNVERIFIED).

### Gaps
- Official organic maximum lengths and file sizes for TikTok, IG Reels and FB Reels were not read this session. Background knowledge (UNVERIFIED): IG Reels up to 3 min, FB now treats most videos as Reels, TikTok uploads up to 10 min in-app and longer on desktop. A 60 s cap avoids all of these limits anyway.
- No official YouTube Shorts safe-zone guidance was found.

## 2. Music cleared for all four platforms and for commercial/affiliate use

### Takeaway
The YouTube Audio Library is only "copyright-safe" on YouTube; YouTube gives no guidance for off-platform use, so it is a poor choice for a cross-posted master. Pixabay allows commercial use without attribution, but its summary says nothing about platforms or Content ID, and Pixabay tracks are known to trigger false claims (UNVERIFIED). Epidemic Sound Creator covers one channel per platform but excludes ads and client work. For affiliate content the lowest-risk option is **no music, with original or licensed SFX, or AI music with clear commercial terms**. Given the YouTube rule above, a claim on a Short over 60 s blocks it outright.

### Cited Findings
- VERIFIED: YouTube Audio Library is "royalty-free" and "copyright-safe". Downloaded tracks are not claimed through Content ID, YPP videos using them can be monetized, and Creative Commons tracks need a credit in the description. The library is "available only in YouTube Studio", and YouTube "can't give legal guidance, including guidance on issues with music that can occur off the platform." — [YouTube Help 3376882](https://support.google.com/youtube/answer/3376882)
- VERIFIED: Pixabay Content License allows free use, including commercial use, with no attribution required and modification allowed. It prohibits standalone resale or distribution, commercial use of content containing recognisable trademarks, and misleading use. The summary does not mention YouTube, TikTok, IG, FB or Content ID. — [Pixabay License Summary](https://pixabay.com/service/license-summary/)
- VERIFIED (partial): the Epidemic Sound pricing page lists Creator, Pro, Business and Enterprise plans. Ad campaigns are allowed only on Pro and Enterprise. Cancelled plans stay usable until the end date, with no prorated refunds. — [epidemicsound.com/pricing](https://www.epidemicsound.com/pricing/)
- UNVERIFIED (Epidemic pages seen only as search snippets): Creator covers YouTube, TikTok, Facebook, Twitch and Instagram, one channel per platform, and the channels must be connected before publishing. Creator does not cover digital ads or client work. Price is about $9.99/mo billed annually ($119.88/yr), or about $17.99 monthly; Pro is about $203.88/yr. — [Epidemic Creator plan](https://www.epidemicsound.com/our-plans/creator-plan/), [activepieces guide](https://www.activepieces.com/blog/epidemic-sound-pricing-plans-and-costs-2026-guide.md)
- Artlist pricing page returned HTTP 403, so it is not verified. — [artlist.io/pricing](https://artlist.io/pricing)

### Inferences
- Whether affiliate links in your own videos count as "ads" or "client work" under Epidemic Creator is unclear. Ask Epidemic before relying on Creator for affiliate content; Pro is the safer tier.
- Platform in-app music libraries (TikTok Commercial Music Library, Meta Sound Collection) cannot be baked into one identical master. Adding sound per platform breaks the one-file workflow.
- The safest route is voice-over plus SFX you made or have licensed, and no third-party music. That removes Content ID risk, which matters most for Shorts over 60 s.

### Gaps
- The Artlist plans and the platforms its licenses cover could not be verified (403).
- Pixabay's full Terms on platform claims and Content ID whitelisting were not read.

## 3. Indonesian TTS with commercial rights

### Takeaway
ElevenLabs grants a commercial license on every paid tier from Starter ($6/mo) up; the Free plan has no commercial license. Professional Voice Cloning starts at Creator ($22/mo). Azure has six id-ID voices, including the new HD and "MAI-Voice-2-Flash" voices. Google Cloud TTS pricing could not be read.

### Cited Findings
- VERIFIED, ElevenLabs:

  | Plan | Price | Credits | Commercial license | Instant clone | Professional clone |
  |---|---|---|---|---|---|
  | Free | $0 | 10k | No | No | No |
  | Starter | $6 ($1 first month) | 30k | Yes | Yes | No |
  | Creator | $22 ($11 first month) | 121k | Yes | Yes | Yes |
  | Pro | $99 | 600k | Yes | Yes | Yes |
  | Scale | $299 | 1.8M | Yes | Yes | 3 |
  | Business | $990 | 6M | Yes | Yes | 10 |

  — [elevenlabs.io/pricing](https://elevenlabs.io/pricing)
- VERIFIED: Azure id-ID voices are `id-ID-GadisNeural` (F) and `id-ID-ArdiNeural` (M), the HD voices `id-ID-Gadis:DragonHDLatestNeural` and `id-ID-Ardi:DragonHDLatestNeural`, and `id-ID-Sari:MAI-Voice-2-Flash` (F) and `id-ID-Cahya:MAI-Voice-2-Flash` (M), listed as "Neural HD Flash". — [Microsoft Learn: Speech language support](https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support?tabs=tts)
- Google Cloud TTS pricing page returned only its title, so it is not verified. — [cloud.google.com/text-to-speech/pricing](https://cloud.google.com/text-to-speech/pricing)

### Inferences
- For about 30–60 shorts a month of 60–100 Indonesian words each (roughly 500–800 characters), ElevenLabs Starter's 30k credits covers it. Creator gives headroom plus Professional Voice Cloning of your own voice.
- Cloud TTS (Azure or Google) is far cheaper per character and fully commercial under standard cloud terms, but less expressive for character animation.

### Gaps
- UNVERIFIED (background knowledge, may be outdated): Google TTS has historically charged about $4/1M characters for Standard, $16/1M for WaveNet/Neural2 and about $160/1M for Studio, with free tiers of 4M Standard and 1M WaveNet/Neural2 characters a month. Chirp 3 HD and Gemini TTS pricing is unknown. Azure neural TTS has been about $15–16/1M characters with 0.5M free per month on F0. Check the live pages.
- The ElevenLabs terms for cloning your own voice were not read. Background knowledge (UNVERIFIED): Professional Voice Cloning requires a voice-verification step, and you may only clone voices you own or have consent for.

## 4. Transcription/subtitles: Whisper and FFmpeg licensing

### Takeaway
Whisper's code and weights are MIT-licensed, so free commercial use is fine. Six model sizes exist, from tiny to large plus turbo (an optimised large-v3). Use large-v3 or turbo for Indonesian, and proofread names and slang. FFmpeg is free for this use: licensing only matters if you redistribute FFmpeg binaries, not for videos you encode with it.

### Cited Findings
- VERIFIED: "Whisper's code and model weights are released under the MIT License." Models are tiny (39M), base, small, medium, large (1550M) and turbo (809M, "an optimized version of `large-v3`"). "Whisper's performance varies widely depending on the language." The per-language WER figure is published as an image (see the paper's Appendix D). — [github.com/openai/whisper](https://github.com/openai/whisper)

### Inferences
- Indonesian is a high-resource language in Whisper's training data, so accuracy should be good for clean TTS audio (UNVERIFIED). Feeding it your own TTS script as `--initial_prompt`, or force-aligning the script to the audio instead of transcribing, gives near-perfect subtitles.

### Gaps
- No exact Indonesian WER figure could be extracted; it sits in an image or the paper appendix.
- FFmpeg licensing was not fetched this session. Background knowledge (UNVERIFIED, stable for years): FFmpeg is LGPL 2.1+ by default and becomes GPL when built with `--enable-gpl` components such as libx264. Video files produced with FFmpeg are not affected by its license. Source: ffmpeg.org/legal.html.

## 5. LLM API terms on owning outputs

### Takeaway
Both Anthropic and OpenAI assign their rights in outputs to the customer, which allows commercial use of scripts and captions. Anthropic's commercial terms also include an IP indemnity for paid use.

### Cited Findings
- VERIFIED, Anthropic Commercial Terms: "Anthropic hereby assigns to Customer its right, title and interest (if any) in and to Outputs." Section K.1 provides a defence against third-party IP claims over paid use or its Outputs. K.3 excludes customer modifications, combinations with third-party tech, customer Inputs, knowing infringement, and trademark use of Outputs in commerce. — [anthropic.com/legal/commercial-terms](https://www.anthropic.com/legal/commercial-terms)
- VERIFIED, OpenAI Terms of Use (rest of world, which applies in Indonesia): "We hereby assign to you all our right, title, and interest, if any, in and to Output." This "does not extend to other users' output or any Third Party Output." — [openai.com/policies/row-terms-of-use](https://openai.com/policies/row-terms-of-use/)

### Inferences
- "If any" matters: purely AI-generated text may not be protected by copyright, so others could reuse similar scripts. Ownership terms do not protect against copying.
- Consumer chat apps (claude.ai Free/Pro) fall under Consumer Terms, not the Commercial Terms, so the indemnity is API or commercial use only (UNVERIFIED nuance).

### Gaps
- None material.

## 6. Multi-platform schedulers

### Takeaway
Buffer (free: 3 channels, 10 queued posts per channel) and Metricool (free: 1 brand, 20 posts a month) both auto-publish to YouTube, TikTok, IG and FB on their free plans. Publer's free plan allows 3 accounts with 10 scheduled posts each. Native schedulers: TikTok Studio up to 10 days ahead, Meta Business Suite about 29–30 days ahead. TikTok's official API has an `is_aigc` flag and branded-content toggles, but none of the scheduler pricing pages say whether they expose them.

### Cited Findings
- VERIFIED, Buffer: Free $0 covers 3 channels, 10 scheduled posts per channel and 1 user. Essentials is $5/mo per channel ($60/yr); Team is $10/mo per channel ($120/yr). Auto-publishing works for YouTube Shorts, TikTok business profiles, IG business/creator accounts and FB Pages; IG personal profiles and FB groups get reminders only. No mention of AI labels. — [buffer.com/pricing](https://buffer.com/pricing)
- VERIFIED, Metricool: Free covers 1 brand, 20 posts a month, all networks except LinkedIn and X, and 30 days of analytics. Starter is from €16/$20 per month billed annually (5 brands), or €20/$25 monthly. Advanced is from €43/$53 per month billed annually. TikTok and YouTube are listed; Reels and AI labels are not mentioned. — [metricool.com/pricing](https://metricool.com/pricing/)
- Publer pricing page failed (redirect loop). UNVERIFIED (Publer help-centre snippets): Free covers 3 accounts excluding X, 10 scheduled posts per account at a time, 24-hour post history and 1 user. Professional starts at $5/mo per account. — [Publer Help: plans](https://publer.com/help/en/article/what-are-publers-plans-and-pricing-15h4yqh.md)
- UNVERIFIED, Later: Starter $18.75, Growth $37.50, Scale $82.50 per month billed yearly (Oct 2026 third-party guide). The pricing page shows a 14-day trial; a free plan is disputed. Later auto-publishes to IG, TikTok and FB. YouTube Shorts auto-publish on 2026 plans is unconfirmed. — [SocialPilot: Later pricing](https://www.socialpilot.co/insights/later-pricing)
- TikTok Studio scheduler: 15 minutes to 10 days ahead, from TikTok's 2021 announcement; the current help page was not read. — [TikTok Business blog](https://ads.tiktok.com/business/en/blog/introducing-video-scheduler-now-you-can-plan-tiktoks-in-advance)
- Meta Business Suite: third-party guides say up to 29 days. Meta's own help page says 30 days without a subscription, and up to a year with Meta One Advanced, Expert or Max (seen as a snippet only). — [Meta Help (Meta One)](https://www.meta.com/help/subscriptions/1931535524918664/), [Planable](https://planable.io/blog/schedule-facebook-reels/)
- VERIFIED, TikTok Content Posting API `post_info` fields:
  - `is_aigc` (bool) adds the "Creator labeled as AI-generated" tag.
  - `brand_content_toggle` marks a paid partnership.
  - `brand_organic_toggle` marks promotion of your own business.
  - Unaudited API clients can post only privately, and the API allows 6 requests per minute per token. A daily post cap exists but no number is given.
  
  — [TikTok Developers: Direct Post](https://developers.tiktok.com/doc/content-posting-api-reference-direct-post)
- YouTube Studio scheduling: not fetched this session.

### Inferences
- Zero-cost stack: Buffer Free (YT, TikTok, IG; 3 channels) plus Meta Business Suite for FB and IG Reels, or Metricool Free (1 brand, all 4 networks, but only 20 posts a month, about 5 videos across 4 platforms).
- Any scheduler built on TikTok's audited Direct Post API can technically pass `is_aigc` and the branded toggles. Verify in each tool's TikTok composer before relying on it. If a tool doesn't expose them, post TikTok natively or set the label right after publishing.
- For YouTube's "altered or synthetic" disclosure and Meta's "AI info" label, assume you must set them in YouTube Studio or Meta's native composer unless the scheduler shows the option (UNVERIFIED).

### Gaps
- No scheduler pricing page confirms AI-label or branded-content controls.
- The YouTube Studio scheduling window and the official TikTok Studio current limit were not verified this session.

## 7. C2PA / Content Credentials and auto-labels

### Takeaway
YouTube carries forward C2PA 2.1+ manifests that say a video is fully AI-generated, and since 2025–26 it also auto-labels detected photorealistic AI. TikTok has auto-labelled content carrying C2PA Content Credentials since May 2024. Adobe Firefly and OpenAI (DALL-E 3, Sora) embed credentials. Re-encoding in an editor or with FFmpeg usually strips C2PA metadata (UNVERIFIED), but disclosure duties still apply.

### Cited Findings
- YouTube: it will "carry forward disclosures from tools… with secure Content Credentials (C2PA) 2.1 or higher that indicate the entire video was made with AI." If a creator doesn't disclose but YouTube's systems detect "significant photorealistic AI use", a label is applied automatically. On Shorts the label is an overlay on the video. A label alone doesn't change recommendations or monetization eligibility. Seen via search summary of the help page, so treat as near-verified. — [YouTube Help 15447836](https://support.google.com/youtube/answer/15447836?hl=en), [Captured with a camera](https://support.google.com/youtube/answer/15446725)
- UNVERIFIED (2024 news; TikTok newsroom seen via search only): TikTok automatically labels AI content made with TikTok AI effects, and AIGC from other platforms carrying C2PA Content Credentials. OpenAI attaches credentials to DALL-E images and planned them for Sora. Adobe Firefly embeds them. Not all AI content carries credentials. — [TikTok Newsroom](https://newsroom.tiktok.com/partnering-with-our-industry-to-advance-ai-transparency-and-literacy?lang=en), [TechCrunch](https://techcrunch.com/2024/05/09/tiktok-automatically-label-ai-generated-content-created-other-platforms)
- Meta reported using C2PA (plus IPTC) signals for its labels; the source is 2024. — [Fortune](https://fortune.com/2024/05/09/tiktok-deepfakes-ai-labels-content-credentials-adobe/)

### Inferences
- For stylised (non-photorealistic) animation, YouTube's own disclosure duty is lighter, but C2PA from source tools (Firefly, Sora, Google tools with SynthID) can still trigger labels if the metadata survives. Label proactively: TikTok AIGC toggle, YouTube "altered/synthetic" where it applies, Meta "AI info". That avoids penalties for undisclosed AI content and keeps the one master consistent.

### Gaps
- No current (2026) official list of which tools embed C2PA, no confirmation that Sora 2, Veo, Kling or Runway emit C2PA, and no confirmation of Meta's current "AI info" rules. c2pa.org was not fetched.
