# Nano Banana 2 (Gemini 3.1 Flash Image) pricing on Gemini API / AI Studio (as of 2026-12-09)

Note: ai.google.dev/gemini-api/docs/* now 301-redirects to aistudio.google.com/docs/*. Figures below were fetched via WebFetch (a summarizing model), so exact wording was not seen verbatim.

## Official price per image at 1K/2K/4K, standard vs batch?

### Takeaway
Standard paid tier: $0.067 (1K), $0.101 (2K), $0.151 (4K); also $0.045 at 0.5K. The official pricing page, as fetched, listed only Standard for this model, with no Batch price. The model page says Batch API is supported, so the batch rate is not confirmed. A 50% discount, which would be $0.0335 / $0.0505 / $0.0755, is unverified.

### Cited Findings
- OFFICIAL: gemini-3.1-flash-image per image: 0.5K $0.045, 1K $0.067, 2K $0.101, 4K $0.151 — [Pricing](https://aistudio.google.com/docs/pricing); same figures on [model page](https://aistudio.google.com/docs/models/gemini-3.1-flash-image)
- OFFICIAL: token pricing: input (text/image) $0.50 per 1M; output text/thinking $3 per 1M; output images $60 per 1M — [Pricing](https://aistudio.google.com/docs/pricing)
- OFFICIAL: image output tokens per image: 0.5K = 747, 1K = 1120, 2K = 1680, 4K = 2520. At $60/1M these give $0.0448 / $0.0672 / $0.1008 / $0.1512, matching the per-image prices — [Pricing](https://aistudio.google.com/docs/pricing)
- OFFICIAL: the pricing page lists "Standard tier only" for this model, with no Batch, Flex or Priority line (the fetch covered only the first 100k of 115k characters) — [Pricing](https://aistudio.google.com/docs/pricing)
- OFFICIAL: the model page says Batch API is supported, and Flex and Priority inference are not — [Model page](https://aistudio.google.com/docs/models/gemini-3.1-flash-image)
- SECONDARY: AI Perks (dated 2026-09-16) says Batch is 50% off: about $0.0225 at 0.5K and about $0.0755 at 4K, with no 1K or 2K batch figures. It says its per-image numbers are derived from token rates, not quoted from Google — [getaiperks](https://www.getaiperks.com/en/ai/nano-banana-2-pricing)
- SECONDARY and conflicting: MyArchitectAI lists $0.050 for 2K and $0.076 for 4K, which contradicts the official $0.101 and $0.151 — [search snippet via myarchitectai](https://www.myarchitectai.com/es/blog/nano-banana-api-pricing). Treat it as unreliable.
- SECONDARY and doubtful: tech-insider describes a "Nano Banana 2.1" at $0.0336 per 1K, batch $0.0168. The article itself says Google has no separate model string, so I could not confirm it and do not recommend relying on it — [tech-insider](https://tech-insider.org/nano-banana-2-1-api-setup-2026/)
- Search grounding: 5,000 free requests per month, shared across Gemini 3+ models, then $14 per 1,000 requests (cap 1,500 per day) — [Model page](https://aistudio.google.com/docs/models/gemini-3.1-flash-image)

### Inferences
- If Batch is a flat 50% discount, as it is for gemini-2.5-flash-image ($0.039 standard vs $0.0195 batch), batch would be about $0.0335 / $0.0505 / $0.0755. This is unverified for 3.1.

### Gaps
- No official batch price for 3.1 Flash Image was found. The pricing page fetch was truncated (the last ~15k characters were not read by a clean pass), so a batch row may exist.
- I did not find the 4:3 and 16:9 pixel dimensions (see aspect ratios below).

## Are input reference images charged?

### Takeaway
Yes, but only as input tokens at $0.50 per 1M. There is no separate per-image reference fee for Nano Banana 2.

### Cited Findings
- OFFICIAL: input (text/image) is $0.50 per 1M tokens, with no separate reference-image line for 3.1 Flash Image — [Pricing](https://aistudio.google.com/docs/pricing)
- OFFICIAL: Nano Banana Pro (gemini-3-pro-image) input is $2.00 per 1M, stated as about $0.0011 per input image (560 tokens) — [Pricing](https://aistudio.google.com/docs/pricing)
- OFFICIAL: Nano Banana 2 accepts up to 10 object references plus 4 character references (14 total). Nano Banana Pro accepts up to 6 objects, 5 characters and 3 styles — [Image generation docs](https://aistudio.google.com/docs/image-generation)
- SECONDARY: AI Perks says the input token count depends on image size and there is no flat per-image input cost — [getaiperks](https://www.getaiperks.com/en/ai/nano-banana-2-pricing)

### Inferences
- If a reference image also counts as roughly 560 tokens (the Pro figure), it would cost about $0.00028 at $0.50 per 1M. Google does not state the per-image token count for Nano Banana 2, so this is a guess.

### Gaps
- The token count per reference image for 3.1 Flash Image is not stated.

## Free tier and rate limits for the image model

### Takeaway
No free tier for gemini-3.1-flash-image through the API. Paid-tier per-model RPM/RPD were not found on the rate-limit page.

### Cited Findings
- OFFICIAL: Free tier is "Not available" for gemini-3.1-flash-image, Nano Banana Pro and gemini-2.5-flash-image on the pricing page — [Pricing](https://aistudio.google.com/docs/pricing)
- OFFICIAL: the rate-limit page lists no Free-tier figures for 3.1 Flash Image or Nano Banana Pro. Nano Banana 3 (`gemini-nano-banana-3`) is "Not supported" on Free — [Rate limits](https://aistudio.google.com/docs/rate-limits)
- OFFICIAL: Batch enqueued token limits, Tier 1 / 2 / 3: Gemini 3.1 Flash Image Preview 1,000,000 / 250,000,000 / 750,000,000. Gemini 3 Pro Image Preview 2,000,000 / 270,000,000 / 1,000,000,000. Gemini Nano Banana 3 2,000,000 / 400,000,000 / 1,000,000,000. Batch limits are separate from non-batch limits — [Rate limits](https://aistudio.google.com/docs/rate-limits)
- OFFICIAL: token limits for gemini-3.1-flash-image are 131,072 input and 32,768 output — [Model page](https://aistudio.google.com/docs/models/gemini-3.1-flash-image)
- SECONDARY and contradicted by the official pages: AI Perks says it is "free to use in the Gemini app and Google AI Studio", with API use billed. This most likely refers to the consumer app or the AI Studio UI, not API free tier — [getaiperks](https://www.getaiperks.com/en/ai/nano-banana-2-pricing)

### Inferences
- The rate-limit page still labels the batch rows "Preview" even though the model page says GA, so the page may be stale or loosely labeled.

### Gaps
- Paid-tier RPM, TPM and RPD per tier were not retrieved. AI Studio UI free usage was not verified.

## Model IDs, preview or deprecated status, and differences between models

### Takeaway
Nano Banana 2 = `gemini-3.1-flash-image`, listed as stable (GA), latest update February 2026. A related preview ID, `gemini-3.1-flash-image-preview`, exists. The original Nano Banana (`gemini-2.5-flash-image`) is deprecated, with shutdown on March 15, 2027. Newer models now exist (Nano Banana 3, Nano Banana 2 Lite).

### Cited Findings
- OFFICIAL: `gemini-3.1-flash-image`, status Stable (GA), supports 0.5K, 1K (default), 2K and 4K, and adds aspect ratios 1:4, 4:1, 1:8 and 8:1 — [Model page](https://aistudio.google.com/docs/models/gemini-3.1-flash-image)
- Vertex AI docs list gemini-3.1-flash-image as GA, released May 28, 2026, with batch inference supported. There is also a `-preview` page — [Vertex AI docs](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/models/gemini/3-1-flash-image). OpenRouter lists both `gemini-3.1-flash-image-preview-20260226` and `...-20260528` — [OpenRouter](https://openrouter.ai/models/google/gemini-3.1-flash-image-20260528) (secondary)
- OFFICIAL: the image-generation guide calls Nano Banana 2 the previous-generation workhorse and recommends Nano Banana 3 for new projects. Nano Banana 3 has no 0.5K option — [Image generation docs](https://aistudio.google.com/docs/image-generation)
- OFFICIAL: Nano Banana Pro = `gemini-3-pro-image`. Per image $0.134 at 1K/2K and $0.24 at 4K, with no 0.5K. Tokens: input $2.00 per 1M, output text $12 per 1M, output images $120 per 1M. 1120 tokens up to 2K and 2000 tokens up to 4K. Standard only, no free tier. The rate-limit page calls it "Gemini 3 Pro Image Preview" — [Pricing](https://aistudio.google.com/docs/pricing)
- OFFICIAL: original Nano Banana = `gemini-2.5-flash-image`, DEPRECATED, shut down March 15, 2027, migrate to Gemini 3.1 Flash Lite Image. Standard: input $0.30 per 1M, $0.039 per image (1290 tokens, up to 1024x1024, $30 per 1M output). Batch and Flex: input $0.15, $0.0195 per image. Priority: input $0.54, $0.0702 per image. Text output $2.50 per 1M standard. No free tier — [Pricing](https://aistudio.google.com/docs/pricing)
- Gemini 3.1 Flash-Lite Image ("Nano Banana 2 Lite") exists — [Vertex docs](https://docs.cloud.google.com/gemini-enterprise-agent-platform/models/gemini/3-1-flash-lite-image). No prices were retrieved.

### Inferences
- Per image: Nano Banana 2 at 1K ($0.067) is about half of Pro ($0.134). At 4K, $0.151 versus $0.24.
- The original is the cheapest per image at $0.039 for roughly 1K, but it is being retired.

### Gaps
- Prices for Nano Banana 3 and Flash-Lite Image were not retrieved.
- A possible "Nano Banana 2.1" appears only in a doubtful secondary source.

## Aspect ratios (4:3 and 16:9)

### Takeaway
Not confirmed from the pages I could read. Price is by resolution tier, not aspect ratio.

### Cited Findings
- OFFICIAL: Nano Banana 2 adds 1:4, 4:1, 1:8 and 8:1 on top of the existing set. The full list and pixel table were in an unread part of the guide — [Model page](https://aistudio.google.com/docs/models/gemini-3.1-flash-image)
- OFFICIAL: per-image price is defined per resolution (0.5K/1K/2K/4K) token counts, with no aspect-ratio-specific price line — [Pricing](https://aistudio.google.com/docs/pricing)

### Inferences
- 4:3 and 16:9 are standard ratios in the Gemini image family, so they are very likely supported at the same per-tier price, but I did not verify this from the page.

### Gaps
- The pixel dimensions and token counts for 4:3 and 16:9 at each tier were not retrieved (the aspect ratio table is in the part of the 327k-character guide that WebFetch did not return).
