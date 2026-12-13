# Google AI Pro (consumer) subscription: what it includes, and whether it covers Gemini API / AI Studio (as of Dec 2026)

Caveat for the writer: pages were read through a summarizing fetch tool. Model names on the pages (Gemini 4 Neon/Carbon/Hydrogen, Nano Banana 3, Omni Flash, Veo 3.1 Lite) are reported as the tool returned them. Google changes limits often; verify on the live pages before relying on any number.

## Does AI Pro include Gemini API usage? If not, what separate billing is needed in AI Studio?

### Takeaway
AI Pro does NOT include API credits or a billing tier. It only gives "higher limits" for using Gemini and Nano Banana inside the AI Studio web UI, plus a $10/month Google Cloud credit via the Google Developer Program premium. Real programmatic API use is billed separately through a Google Cloud Billing project (postpay or prepaid), and the Gemini API terms treat only billing-enabled projects as "Paid Services".

### Cited Findings
- Official plans page lists for AI Pro: "Gemini API / AI Studio: expanded limits for prototyping" with Gemini 4 Neon and Nano Banana 3; Cloud credits US$10/month from the Google Developer Program; Colab 200 compute units/month; higher Gemini limits in Android Studio; expanded Antigravity access. No API credit or tier upgrade is listed. — [Google AI plans (official)](https://one.google.com/about/google-ai-plans/)
- Support page: AI Pro gives higher limits with Gemini and Nano Banana in AI Studio; Developer Program premium "includes a $10 Google Cloud credits each month"; requires an active AI Pro membership linked to a developer profile; cannot be shared with family group. — [Use Google AI Pro benefits (official)](https://support.google.com/googleone/answer/14534406)
- AI credits (top-ups) apply to Gemini, Google Flow and Google Antigravity only. The page does not mention API or AI Studio. Not purchasable if subscribed via third party, Pixel Pass or Apple billing; not available in Japan; may expire. — [Manage your AI credits (official)](https://support.google.com/googleone/answer/16287445)
- The Gemini Apps limits page says AI credits are deducted "at standard API pricing" (a rate reference, not API access). — [Gemini Apps limits (official)](https://support.google.com/gemini/answer/16275805)
- Rate-limit docs: rate limits apply per project, not per API key. Paid tiers require billing. Tier 1: prepay at least $5 or link an active billing account; Tier 2: $100 total prepaid (or $100 paid plus 3 days postpay); Tier 3: $1,000 prepaid (or $1,000 paid plus 30 days). Spend limit per rolling 10 minutes: Tier 1 $10, Tiers 2-3 $200. The page does not mention AI Pro. — [AI Studio rate limits (official)](https://aistudio.google.com/docs/rate-limits)
- API terms: AI Studio is "paid" when the account has a Cloud Project with active Cloud Billing; Gemini API is paid only via a Cloud Project with active billing. Payments handled by Cloud Billing under Google Cloud terms. — [Gemini API terms (official)](https://aistudio.google.com/docs/terms)
- A developer forum thread titled "Google AI PRO needs to be renamed to Google AI Flash ONLY" exists, indicating user complaints that Pro limits in AI Studio are narrow. Not read in detail. — [Google AI developers forum (secondary/user)](https://discuss.ai.google.dev/t/google-ai-pro-needs-to-be-renamed-to-google-ai-flash-only/134318.md)

### Inferences
- For a pipeline calling the API, budget for a separate Cloud Billing account (Tier 1 via $5 prepay is the minimum entry). AI Pro's $10/month Cloud credit may offset a small amount of spend, but the exact scope of that credit (which Cloud/API SKUs) was not verified.

### Gaps
- Exact meaning of "expanded limits" in AI Studio for Pro (numbers) is not published on pages read.
- Whether the $10 Developer Program Cloud credit applies to Gemini API billing was not confirmed.

## Price: USD and Indonesia (IDR)

### Takeaway
Indonesia official Gemini page: AI Plus Rp75,000; AI Pro Rp309,000/month; AI Ultra from Rp1,579,000 (5x) or Rp3,399,000 (20x). USD price was not shown in the fetched pages.

### Cited Findings
- Rp 0 free; Plus Rp75,000/mo; Pro Rp309,000/mo; Ultra from Rp1,579,000/mo (5x Pro limits) or Rp3,399,000/mo (20x). — [Gemini subscriptions Indonesia (official)](https://gemini.google/id/subscriptions/?hl=id-ID)
- Plus Rp75,000 confirmed by Google Indonesia blog. — [Google Indonesia blog (official)](https://blog.google/intl/id-id/company-news/technology/lakukan-lebih-banyak-dengan-ai-pertama-di-dunia-google-ai-plus-kini-tersedia-di-indonesia/)
- A third-party guide claims ~Rp320,000 and 2 TB for Pro (disagrees with official Rp309,000 and 5 TB; treat as unreliable). — [GPTPrompts (secondary)](https://gptprompts.ai/id/harga-gemini)
- Flow help page labels Ultra tiers "$100" (10,000 credits) and "$200" (25,000 credits) plans, implying US prices for those; the plans page lists Ultra 5x at 10,000 and 20x at 25,000 credits. — [Flow credits (official)](https://support.google.com/flow/answer/16526234?hl=en)

### Inferences
- US Pro price is widely known as $19.99/month but was NOT verified from a source in this research.

### Gaps
- USD Pro price not confirmed in fetched pages.

## Veo / Flow credits and Gemini-app limits under AI Pro vs Ultra

### Takeaway
Flow uses a monthly credit pool: Pro 1,000 credits/month, Ultra 10,000 or 25,000; no rollover. Gemini app limits are compute-based (Pro = 4x free), not fixed per-day counts. Veo cost per clip in credits: Veo 3.1 Lite 10 credits (Pro) for 720p 4/6/8s.

### Cited Findings
- Monthly Flow credits: no subscription 50/day; Plus 200/mo; Pro 1,000/mo; Ultra $100 tier 10,000/mo; Ultra $200 tier 25,000/mo. Unused monthly credits do not roll over. Purchased credits may expire. — [Flow credits (official)](https://support.google.com/flow/answer/16526234?hl=en)
- Veo 3.1 Lite: 720p, 4s/6s/8s clip: 10 credits for non-Ultra (so ~100 clips/month on Pro), 5 credits for Ultra; 0 credits in Lower Priority mode only for Ultra 20x and family plan managers. — [Flow credits (official)](https://support.google.com/flow/answer/16526234?hl=en)
- Omni Flash 1.2 in Flow: up to 10s at 360p = 1 credit/sec, 720p = 3 credits/sec (10s 720p = 30 credits); Plus/Pro/Ultra can do up to 15s (extra seconds 2 or 6 credits/sec); extend 3-10s; upscale to 1080p free for 1-10s; 4K upscale Ultra only (50 credits). — [Flow credits (official)](https://support.google.com/flow/answer/16526234?hl=en)
- Plans page: Pro 1,000 Flow credits + 10,000 Flow Music credits/month; Ultra 10,000 (5x tier) / 25,000 (20x) Flow credits, 30,000 Music credits, 4K upscaling, custom Flow tools. — [Google AI plans (official)](https://one.google.com/about/google-ai-plans/)
- Gemini app limits: no plan = standard; Plus 2x; Pro 4x; Ultra 5x or 20x of Pro. Limits refresh every 5 hours up to a weekly limit; "Video generally requires the most usage". Video generation not available without a plan. Pro/Ultra can buy AI credits when limits hit. — [Gemini Apps limits (official)](https://support.google.com/gemini/answer/16275805)
- Android Central reports a "quiet downgrade" of AI Pro with shared limits across Gemini app, Flow and Antigravity. Not read in full. — [Android Central (secondary)](https://www.androidcentral.com/apps-software/ai/google-ai-pro-plan-just-got-a-quiet-downgrade)

### Inferences
- Pro ~ 1,000 credits = about 100 Veo 3.1 Lite 720p clips (<=8s), or about 33 ten-second 720p Omni Flash clips, ignoring a possible 2-videos-per-request multiplier (a search summary indicated Flow may generate 2 videos per request; unverified).

### Gaps
- Credit costs for Veo 3.1 Fast and Quality (older docs reportedly 20 and 100 credits) not confirmed on the current page.
- Whether Veo output includes native audio, and max resolution (1080p/4K) per model under Pro, not confirmed on the current page.
- No fixed "videos per day" number in the Gemini app is published.

## Nano Banana image limits under AI Pro

### Takeaway
No fixed per-day image count is published. Image generation is available on all plans (including free) in the Gemini app; Pro gets higher (4x compute-based) limits; in AI Studio UI Pro gets "expanded limits". Via API Nano Banana is paid-only.

### Cited Findings
- Image generation ("Nano Banana 3") checkmarked for all plans; limits are compute-based, Pro 4x. — [Gemini Apps limits (official)](https://support.google.com/gemini/answer/16275805)
- Flow credit pages did not list image costs. — [Flow credits (official)](https://support.google.com/flow/answer/16526234?hl=en)
- API paid price: Nano Banana 3 $0.0336 (1K), $0.0504 (2K), $0.113 (4K), $0.3402 (8K) per image; Gemini 3 Pro Image (Nano Banana Pro) $0.134 (1K/2K), $0.24 (4K); Batch is half. — [Gemini API pricing (official)](https://aistudio.google.com/docs/pricing)

### Gaps
- Daily image counts for Pro/Ultra not published in sources read.

## AI Studio / Gemini API free tier: models, limits, training use

### Takeaway
Free tier exists for many Flash/Flash-Lite/Live/TTS models but NOT for Pro-tier models, image models (Nano Banana family) or video (Veo/Omni/Genie). Free-tier data is used to improve Google products and may be human-reviewed; paid data is not.

### Cited Findings
- Not available on free: Gemini 4 Carbon/Neon, Gemini 3.1 Pro Preview, Gemini 3 Pro Image, Nano Banana 3 / 2.1, Gemini 3.1 Flash Image, Genie 4, Omni Flash, Lyria. Free: Gemini 4 Hydrogen, 4 Live, 3.8/3.6 Flash, 3.5 and 3.1 Flash-Lite, 3 Flash Preview, 2.5 Flash-Lite, TTS and transcribe models. — [Gemini API pricing (official)](https://aistudio.google.com/docs/pricing)
- Free-tier rate-limit table shows Gemini 4 Live 65,000 TPM, Live Translate 20,000 TPM, Gemini Decision 1 200 RPM / 50,000 TPM / 10,000 RPD; Nano Banana 3, Omni Flash, Genie 4 "not supported". Table did not list every free model (incomplete). — [AI Studio rate limits (official)](https://aistudio.google.com/docs/rate-limits)
- Unpaid services: content used to improve products; human reviewers may read it (disconnected from account); do not submit sensitive info. Paid: not used for improvement; logged briefly for abuse detection. In EEA/Switzerland/UK paid terms apply to all services including free. — [Gemini API terms (official)](https://aistudio.google.com/docs/terms)
- Veo API pricing: not obtained (pricing page text truncated); not covered by rate-limit page.

### Gaps
- Veo API price per second and rate limits; complete free-tier RPM/RPD for Flash models.

## Terms: automated / commercial / programmatic use of Gemini app or Flow

### Takeaway
No explicit permission for automating the consumer Gemini app or Flow was found; Google's ToS restricts automated access that violates site instructions, abuse/interference, and describes a personal (non-commercial) consumer license. Programmatic use belongs on the paid Gemini API. This is not legal advice and the Flow-specific terms were not located.

### Cited Findings
- Google ToS: prohibits "using automated means to access content from any of our services" where it violates machine-readable instructions such as robots.txt; prohibits abuse, interference, bypassing protective measures; prohibits using AI output from the services to develop machine learning models. — [Google Terms of Service (official)](https://policies.google.com/terms)
- Software license is described as "personal"; consumer defined as use for personal, non-commercial purposes; no copying, selling, leasing of services. — [Google Terms of Service (official)](https://policies.google.com/terms)
- Generative AI Additional Terms: may not use services to develop ML models; no direct statement on automation or commercial use (and the page says it was superseded by the main ToS as of May 22, 2024). — [Generative AI Additional Terms (official)](https://policies.google.com/terms/generative-ai)
- Gemini API terms bar reverse engineering/extracting the services and building competing models. — [Gemini API terms (official)](https://aistudio.google.com/docs/terms)

### Inferences
- Driving the Gemini web app or Flow with browser automation/scripts is likely contrary to the spirit of the ToS and risks account suspension; the safe path for a pipeline is the paid API.

### Gaps
- Flow-specific terms and the Prohibited Use Policy were not fetched; commercial-use rights for Flow/Gemini-app outputs not confirmed.
