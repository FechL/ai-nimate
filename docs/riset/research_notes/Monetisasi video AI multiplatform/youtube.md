# YouTube (Shorts focus): rules and monetization for an Indonesia-based AI-assisted animated tech Shorts channel (status as of 29 Nov 2026)

Labels: **VERIFIED** = I read it on an official YouTube, Google or developers.google.com page during this session (26-29 Nov 2026). **UNVERIFIED** = third-party, news or creator claim, or a search snippet only.
Method note: WebFetch rendered support.google.com pages fine (hl=en and hl=id). Some pages were also checked with raw curl+grep (YouTube Data API docs, Shorts 3-min, paid promotion, Content ID).

## 1. YPP tiers, thresholds, the 1 Feb 2027 changes, and Indonesia availability

### Takeaway
Today a channel joins YPP in one of two tiers. The 500-subscriber tier unlocks fan funding and Shopping. The 1,000-subscriber tier adds ad revenue: 1,000 subs plus 4,000 watch hours in 12 months or 10M Shorts views in 90 days. Both tiers are available in Indonesia. From 1 Feb 2027 the ads tier gets harder to enter: 8,000 hours/365 days or 20M Shorts views/90 days. Shorts ad and Premium revenue then also needs a rolling 10M qualified Shorts views every 90 days, even for existing partners. Existing partners must accept the new terms in Studio by 31 Jan 2027.

### Cited Findings
- **VERIFIED, current 1,000-sub tier (ads):** 1,000 subscribers plus either 4,000 valid public long-form watch hours in the last 12 months or 10M valid public Shorts views in the last 90 days. Watch hours from the Shorts feed do NOT count toward the 4,000 hours. Meeting a threshold does not guarantee acceptance, because a standard policy review follows. The page also requires no active Community Guidelines strikes, 2-Step Verification, advanced features access, and a linked AdSense for YouTube account. Review takes about 1 month. You can appeal a rejection within 21 days or reapply after 30 days, and after a repeat rejection you wait 90 days. — [YouTube Help 72851 (en)](https://support.google.com/youtube/answer/72851?hl=en); same thresholds in [72851 (id)](https://support.google.com/youtube/answer/72851?hl=id)
- **VERIFIED, inactivity rule as currently written:** monetization may be turned off for channels with no uploads or Posts activity for 6+ months. — [YouTube Help 72851](https://support.google.com/youtube/answer/72851?hl=en)
- **VERIFIED, terms deadline:** creators must review and accept the updated YPP terms in YouTube Studio by **31 January 2027** to keep fully monetizing. The changes take effect **1 February 2027**. This appears on both the English and Indonesian pages. — [72851 (en)](https://support.google.com/youtube/answer/72851?hl=en), [72851 (id)](https://support.google.com/youtube/answer/72851?hl=id)
- **VERIFIED, 500-sub tier (expanded YPP):** 500 subscribers plus 3 valid public uploads in the last 90 days, plus either 3,000 qualified watch hours in 12 months or **3M qualified Shorts views in 90 days**. It unlocks channel memberships, Super Chat and Super Stickers, Super Thanks, Jewels and gifts, and Shopping (once you accept the Commerce Products Module). **Indonesia is on the country list**, as are Malaysia, the Philippines, Thailand, Vietnam and Singapore. — [YouTube Help 13429240](https://support.google.com/youtube/answer/13429240?hl=en)
- **VERIFIED, official announcement (blog.youtube, "The YouTube Team", 10 Aug 2026):**
  - New applicants for YPP ads and Premium revenue need **8,000 qualified watch hours in the last 365 days or 20M qualified Shorts views in the last 90 days**. The post says this "won't impact creators already in YPP".
  - Fan Funding and shopping entry thresholds "remain unchanged".
  - From 1 Feb 2027, only creators with **10M qualified Shorts views over the last 90 days** share in Shorts ads and subscription revenue. Channels below that stay in YPP, keep long-form earnings, and resume Shorts sharing automatically once they cross the line again.
  - Premium Lite expands to all Premium countries, with pools of 30% of net Premium and 60% of net Premium Lite subscription revenue. The long-form share stays at 55% and Shorts at 45%.
  - New earning options for creators below 10M are coming "soon": Shopping bonuses, brand-deal incentives and trend boosts.
  - The post does not mention AI, inauthentic content or Indonesia.
  - Source: [YouTube Blog, YPP updates 2027](https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/)
- **VERIFIED, Shorts 10M measurement window:** from 1 Feb 2027, each month's Shorts ad and Premium revenue requires at least 10M qualified Shorts views in the last 90 days, measured over a 90-day window that ends on the 15th of the preceding month. — [YouTube Help 12504220](https://support.google.com/youtube/answer/12504220?hl=en)
- **UNVERIFIED, new activity test:** the 6-month inactivity rule is said to become a defined test. A channel would need 1,000 watch hours in 365 days, or 1M Shorts views in 90 days, or 2 long-form videos or 5 Shorts every 90 days. I did not see this on any official page I read. — [DEV Community summary](https://dev.to/gary_walkers_fecd8f641755/youtube-partner-program-changes-on-1-february-2027-the-31-january-deadline-and-the-new-entry-n64), [vidIQ](https://vidiq.com/blog/post/youtube-partner-program-changes-2027/), [Creaticalc](https://creaticalc.com/blog/youtube-partner-program-changes-2027)
- **UNVERIFIED, unclear transition:** one source notes that YouTube's transition guidance does not say whether channels in the 500-sub tier can still unlock ads under the old 4,000h/10M thresholds after 1 Feb 2027. — [OutlierKit](https://outlierkit.com/resources/youtube-partner-program-changes-2027/)

### Inferences
- Once the channel has 1,000 subs, applying before 1 Feb 2027 under the old ads bar (4,000h or 10M Shorts/90d) is far easier than the 2027 bar (20M/90d). Even after joining, though, Shorts pool income from 1 Feb 2027 depends on sustaining about 10M Shorts views per rolling 90 days, roughly 111k views a day. For a small Indonesian-language channel, the realistic early income is the 500-sub tier (Shopping affiliate, memberships, Super Thanks) rather than the Shorts ad pool.
- Watch-hours-based entry (8,000h) does not come from Shorts-feed views. A Shorts-only channel would therefore depend entirely on the 20M Shorts-view route for new entry after Feb 2027.

### Gaps
- No official page I read defines the new activity rule or says what happens to 500-tier channels' path to ads after Feb 2027.
- The official YPP country-list page (answer 9384942) returned 404. Indonesia's availability for the ads tier is inferred from the 13429240 list and Indonesian-language help pages, not from a dedicated ads-tier list.

## 2. Shorts revenue sharing mechanics, length limits and specs

### Takeaway
Shorts feed ad revenue is pooled monthly. A share goes to music licensing, and the rest (the Creator Pool) is split by each creator's share of engaged views in each country. The creator keeps 45% of their allocation. Shorts can be up to 3 minutes in square or vertical format. Any Short over 1 minute with an active copyright claim is blocked globally.

### Cited Findings
- **VERIFIED, Creator Pool mechanics:**
  - Shorts feed ad revenue is pooled monthly.
  - Shorts without music send all their associated revenue to the Creator Pool. With 1 track, half goes to the pool. With 2 tracks, one third does.
  - Pool allocation follows each creator's share of total engaged views from monetizing creators in each country.
  - The creator keeps **45%** of their allocation whether or not they used music. The official example is $100k of revenue and 1% of the pool, which gives a $900 allocation and $405 kept.
  - You must accept the Shorts Monetization Module, and views from before acceptance don't count.
  - Ineligible views include unoriginal Shorts (unedited clips or compilations), artificial views, and content that is not advertiser-friendly.
  - Shorts masthead ads, navigation-page ads and Image Posts are excluded.
  - New from 1 Feb 2027: Shorts ads targeted to 5 or fewer channels pay the creator 45% of net directly. Premium revenue for Shorts is also paid at 45% of the allocated net.
  - Source: [YouTube Help 12504220](https://support.google.com/youtube/answer/12504220?hl=en)
- **VERIFIED, 3-minute Shorts:**
  - Videos uploaded on or after 15 Oct 2024 with a square or vertical aspect ratio and up to 3 minutes long are classified as Shorts and monetize in the Shorts revenue-sharing model. You can upload them through the YouTube app and Studio.
  - Older 1-3 minute vertical videos remain long-form. An Official Artist Channel rule change dates to 8 Dec 2025.
  - Any Short over 1 minute with an active copyright claim of any type, including manual claims, is **blocked globally** and cannot monetize.
  - Music from the Shorts library can be used for up to 90 seconds in a 3-minute Short, though some tracks are limited to 60 or 30 seconds.
  - Source: [YouTube Help 15424877 "Understand three-minute YouTube Shorts"](https://support.google.com/youtube/answer/15424877?hl=en)
- **VERIFIED, 3-minute claimed Shorts uploaded before 15 Oct 2024:** these need an active first-party claim to monetize. — [12504220](https://support.google.com/youtube/answer/12504220?hl=en)
- **VERIFIED, long-form share:** 55%. — [YouTube Blog Aug 2026](https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/)

### Inferences
- Using no music, or only Audio Library music with no Content ID claim, keeps the full per-view allocation in the pool instead of splitting it with music partners. It also avoids the "over 1 minute plus claim means blocked" trap.
- Because pool shares are computed per country, Indonesian-audience views earn at Indonesia's (typically low) ad rate. This is an inference; the page states the per-country split but gives no rates.

### Gaps
- I found no official Indonesian Shorts RPM figures. Shorts resolution and bitrate specs beyond "square or vertical, up to 3 minutes" were not checked.

## 3. Inauthentic content, reused content, AI disclosure, auto-labeling, C2PA

### Takeaway
AI and animation are allowed and do not need disclosure when the content is clearly non-realistic. What kills monetization is the "inauthentic content" policy, renamed from "repetitious content" on 15 Jul 2025 and reworded in July 2026. It covers templated or mass-produced ("generic or repetitive") content, "unsatisfying or off-putting" content, and AI personas posing as human experts on health, legal, finance or politics. Enforcement can apply to the whole channel.

### Cited Findings
- **VERIFIED, inauthentic content (body heading "Generic or Repetitive Content"):**
  - The 15 Jul 2025 update renamed "repetitious content" to "inauthentic content" and covers repetitive or mass-produced content.
  - Not allowed: content that "looks like it's made with a template", templated storylines, image slideshows or scrolling text with minimal narrative, and AI content from generic templates that gives an impression of mass production.
  - Allowed: a shared intro or outro when the substance differs, and series in which each episode has a distinct storyline.
  - Source: [YouTube Help 1311392 (channel monetization policies)](https://support.google.com/youtube/answer/1311392?hl=en)
- **VERIFIED, unsatisfying or off-putting content:**
  - Covers emotionally manipulative formulas, formats mimicked until videos feel interchangeable, and shock content.
  - Examples include repeated disturbing themes without a cohesive narrative and deceptive imagery such as a realistic fake celebrity death.
  - Source: [1311392](https://support.google.com/youtube/answer/1311392?hl=en)
- **VERIFIED, AI personas on sensitive topics:** AI-generated personas that present themselves as human experts giving advice on health, legal, financial or political topics are not monetizable. Examples are an AI "doctor" and an AI podcast host giving financial guidance. — [1311392](https://support.google.com/youtube/answer/1311392?hl=en)
- **VERIFIED, reused content:**
  - Covers repurposed content without significant original commentary or modification. This includes compilations, clips with little narrative, and songs altered only in pitch or speed.
  - The rule applies even with the original creator's permission and is separate from copyright.
  - Source: [1311392](https://support.google.com/youtube/answer/1311392?hl=en)
- **VERIFIED, enforcement:** "monetization may be removed from your entire channel". Other possible outcomes are withheld or adjusted earnings, payment delays of up to 90 days, YPP suspension or termination, and limited ads on individual videos. — [1311392](https://support.google.com/youtube/answer/1311392?hl=en)
- **UNVERIFIED (TubeFilter, 13 Jul 2026):**
  - The July 2026 rewrite is a "communications fix", and "The rules themselves haven't changed".
  - It lists three categories: Generic or Repetitive, Unsatisfying or Off-putting (new as a category), and AI Personas on Sensitive Topics.
  - Examples include repetitive animals-in-peril videos, characters facing the same situation with the same outcome, and stitched AI clips without narrative.
  - YouTube is described as generally fine with AI people in videos.
  - Source: [TubeFilter](https://www.tubefilter.com/2026/07/13/youtube-inauthentic-content-monetization-policy-update/)
- **VERIFIED, altered or synthetic disclosure:**
  - Disclosure is required for realistic AI or altered content that makes a real person appear to say or do something they didn't, alters footage of real events or places, generates a realistic scene that didn't happen, or creates music that is the main focus of the video. You disclose it in Studio under "AI use" in the Attributes section.
  - **Exempt:** clearly unrealistic content and **AI-generated animation**, beauty and lighting edits, and production aids. Production aids include AI help with scripts, outlines, thumbnails, titles and infographics, captions, upscaling, and cloning your own voice for voiceover.
  - Label placement: on the player for AI music or photorealistic AI content. In the expanded description for non-music AI audio or non-photorealistic or animated AI content.
  - Disclosure alone does not reduce reach or monetization eligibility.
  - Consistent failure to disclose can bring manual labels, content removal or YPP suspension.
  - Source: [YouTube Help 14328491](https://support.google.com/youtube/answer/14328491?hl=en)
- **VERIFIED, auto-labeling and C2PA:**
  - YouTube may auto-label content made with YouTube GenAI tools, content carrying **C2PA metadata**, or content its systems detect as AI. A notification appears in Studio.
  - A wrong auto-label can usually be removed by answering "No" in the disclosure survey.
  - Labels cannot be changed for content from YouTube's AI tools, content with C2PA metadata, or content labeled after manual review.
  - Source: [14328491](https://support.google.com/youtube/answer/14328491?hl=en)
- **UNVERIFIED, enforcement reports:** a Kapwing analysis is said to have found a shutdown of 16 large AI channels, all faceless (reports dated Jan 2026). Claims of "thousands" of channels demonetized come from secondary aggregation. — [LetsDataScience](https://letsdatascience.com/news/youtube-cracks-down-on-faceless-creators-monetization-e3bb5892), [Medium](https://mateostarcevicfilipovic.medium.com/youtube-quietly-demonetizes-faceless-ai-channels-since-july-2025-30b3d2daaf2e)
- **Dating conflict (UNVERIFIED source):** one blog dates the rename to July 2026. The official page says 15 Jul 2025 for the rename, and July 2026 was the rewording. — [faceless.my](https://faceless.my/youtube/youtube-inauthentic-content-policy-faceless-ai-2026/) vs [1311392](https://support.google.com/youtube/answer/1311392?hl=en)

### Inferences
- For an animated Indonesian tech-explainer channel, the main risks are visual and structural sameness across episodes: the same template, same voice and same pacing with only the topic swapped. A second risk is uploading many near-identical items in bursts, which the ALS Cyborg case shows can trip automated review. Distinct scripts, recurring characters with varied storylines, and real original information or opinion are the mitigations the policy text describes.
- Animated content generally needs no AI disclosure. Photorealistic AI b-roll of real products, places or people would. If the toolchain embeds C2PA, expect an auto-label that cannot be removed. The label itself does not affect monetization.
- "Everyday technology" advice is not on the sensitive list (health, legal, finance, politics). Topics such as online loans, crypto or investment apps would move an AI narrator into the "AI persona, finance" risk zone.

### Gaps
- No official numbers on how many channels were demonetized under the policy, and no official statement on a "November 2026 wave".

## 4. YouTube Shopping affiliate (Indonesia), paid promotion, external links in Shorts

### Takeaway
The Shopping affiliate program is live in Indonesia. It requires YPP (500-sub tier or above), and the channel cannot be made-for-kids or music. Shopee was the launch partner. Commissions are set by each seller and paid through AdSense 60-120 days after purchase, with a temporary 100% commission pass-through. Sponsored content must use the "paid promotion" checkbox.

### Cited Findings
- **VERIFIED, eligibility:**
  - The channel must be in YPP and meet the YPP subscriber threshold (the page gives no number).
  - **Indonesia is on the eligible-country list.**
  - Music channels, Official Artist Channels and music-partner channels are excluded, as are made-for-kids audiences or channels with significant made-for-kids content. Pilot criteria may differ.
  - Products can be tagged in videos and **Shorts**. Participating sellers are listed in the Studio Affiliate hub, and the page names no retailers.
  - Each seller sets its commission rate and attribution window. Commissions pay via AdSense 60-120 days after purchase, and returns reverse them.
  - A temporary incentive gives creators **100% of the commission** from affiliate merchants and will end with at least 30 days' notice.
  - The Shopping Chrome extension is available in the US, India, Indonesia, South Korea, Thailand and Vietnam.
  - Source: [YouTube Help 13376398](https://support.google.com/youtube/answer/13376398?hl=en)
- **VERIFIED, past Indonesia bonus:** eligible Indonesian creators could earn a bonus on tagged-product sales from 15 Feb to 15 Mar 2026, with non-additive tiers: $5 for $120 in sales, $15 for $250, $245 for $3,500 and $400 for $5,000 or more. This program has ended and is shown only as a precedent. — [13376398](https://support.google.com/youtube/answer/13376398?hl=en)
- **VERIFIED, 500-sub tier includes Shopping:** Shopping requires accepting the Commerce Products Module. — [13429240](https://support.google.com/youtube/answer/13429240?hl=en)
- **UNVERIFIED (search snippet of official blog, March 2026):** Shopping affiliate access expanded to all YPP creators with at least 500 subscribers. Older help-page versions said "more than 10,000 subscribers", which is outdated. — [blog.youtube Shopping 500 subs](https://blog.youtube/creator-and-artist-stories/youtube-shopping-expansion-500-subscribers/), [Inc.](https://www.inc.com/annabel-burba/youtube-just-lowered-the-bar-for-affiliate-earnings-now-creators-with-500-subscribers-can-cash-in/91321914)
- **UNVERIFIED (snippets, not opened):** the Indonesian launch named Shopee as the first partner, and a later YouTube x Shopee creator program was reported. I found no Tokopedia-specific confirmation. — [Google Blog ID](https://blog.google/intl/id-id/products/platforms/youtube-memperluas-youtube-shopping-di-indonesia/), [Liputan6](https://www.liputan6.com/lifestyle/read/5712285/youtube-kerja-sama-dengan-shopee-hadirkan-program-menarik-bagi-kreator), [Katadata](https://katadata.co.id/amp/digital/teknologi/66ebd71be4ea3/syarat-dan-cara-daftar-jadi-affiliate-youtube-shopping-komisi-100/)
- **VERIFIED, paid promotion:** if a video features branded content, sponsorships, endorsements or other commercial relationships, you must tick the paid promotion box in video details. That adds a disclosure label at the start of the video. Branded content must also comply with the Community Guidelines and Google Ads policies. — [YouTube Help 154235](https://support.google.com/youtube/answer/154235?hl=en)
- **VERIFIED, future incentive:** YouTube said brand-deal incentives and Shopping bonuses are coming for creators below the 10M Shorts threshold, with details "soon". — [YouTube Blog Aug 2026](https://blog.youtube/news-and-events/youtube-partner-program-updates-2027-new-opportunities-earn/)

### Inferences
- In-platform Shopping product tags are the sanctioned way to monetize affiliate intent in Shorts. They suit the "everyday technology" niche (gadgets and accessories sold on Shopee) and reach the channel at 500 subs, well before ad revenue.

### Gaps
- **External affiliate links in Shorts:** I did not verify the current rule in this session. From prior knowledge (UNVERIFIED here), clickable links in Shorts descriptions and comments were disabled from 31 Aug 2023 to fight spam, and a "related video" link was offered instead. This needs checking against the current Shorts help pages.
- Whether Tokopedia, Lazada or TikTok Shop are current Indonesian affiliate sellers. Studio's Affiliate hub is the only authoritative list.

## 5. Music: Audio Library, Shorts audio, Content ID

### Takeaway
Royalty-free YouTube Audio Library music does not get Content ID claims and is the safe choice. Shorts-library tracks can run up to 90 s (some only 60 or 30 s). Any claimed Short over 1 minute is blocked globally. Music also reduces the pool share, though not the 45% creator rate.

### Cited Findings
- **VERIFIED:** "You may also use royalty-free music from the YouTube Audio Library. The royalty-free music won't receive a Content ID claim." It is available at no charge in Studio. Shorts-library tracks can be used up to 90 seconds in a 3-minute Short, though some are limited to 60 or 30 seconds. — [15424877](https://support.google.com/youtube/answer/15424877?hl=en)
- **VERIFIED:** a Short over one minute with an active copyright claim of any type, including manual, is blocked globally, is not recommended and cannot monetize. The page says there are no penalties beyond the block, and the Short becomes viewable once the claim is resolved. — [15424877](https://support.google.com/youtube/answer/15424877?hl=en)
- **VERIFIED:** Content ID scans every upload. Depending on owner settings, a claim blocks, monetizes (sometimes sharing revenue with the uploader) or tracks the video. — [YouTube Help 2797370](https://support.google.com/youtube/answer/2797370?hl=en)
- **VERIFIED:** music tracks divert part of the Shorts revenue from the Creator Pool to music partners: 1/2 of the revenue with 1 track, 2/3 with 2 tracks. — [12504220](https://support.google.com/youtube/answer/12504220?hl=en)
- **VERIFIED:** AI-generated music that is the main focus of a video requires an AI disclosure. — [14328491](https://support.google.com/youtube/answer/14328491?hl=en)

### Inferences
- Third-party "royalty-free" or AI-generated music registered in Content ID by someone else can still trigger claims. On Shorts over 60 s that means a global block, so 0-60 s Shorts or Audio Library/no-music Shorts are lower risk.

### Gaps
- Shorts-library licensing terms for monetized Shorts outside the pool math were not checked.

## 6. Upload automation: Data API quota, unverified projects, scheduling

### Takeaway
**Changed vs widely repeated older rules.** The current API docs give `videos.insert` its own quota bucket at 1 unit per call and 100 calls per day. They also state that uploads from unverified API projects are NOT restricted to private. The old rule was 1,600 units against the 10,000/day pool, with forced-private uploads for unaudited projects created after 28 Jul 2020. Scheduling uses `status.publishAt`.

### Cited Findings
- **VERIFIED (raw HTML grep, 29 Nov 2026):** "Quota impact: 100 calls per day. A call to this method has a quota cost of 1 unit in the Video Uploads quota bucket." Also: "Videos uploaded from unverified API projects are not restricted to private viewing mode." `privacyStatus` defaults to public if unset. `status.publishAt` schedules publishing, and an invalid time returns `invalidPublishAt`. Maximum file size is 256 GB, with accepted types `video/*` and `application/octet-stream`. — [YouTube Data API videos.insert](https://developers.google.com/youtube/v3/docs/videos/insert)
- **VERIFIED (raw HTML grep):** the default allocation is "100 search.list calls, 100 videos.insert calls, and 10,000 units per day combined for all other endpoints". search.list and videos.insert have their own buckets. — [YouTube Data API quota calculator](https://developers.google.com/youtube/v3/determine_quota_cost)
- **Outdated-rule flag:** many guides and older docs still cite 1,600 units per upload and forced-private uploads for unaudited projects. Treat those as superseded by the current docs above. I did not find the date of the change.

### Inferences
- A daily Shorts pipeline (1-5 uploads/day) fits easily within 100 uploads per day per project. Mass automated uploading still interacts with the inauthentic-content and spam policies, whatever the API allows.
- Studio's native scheduling and the API's `publishAt` both work, and the API now needs no audit for public uploads per the docs.

### Gaps
- Date and announcement of the quota and audit change, and whether the API Services Terms or compliance audits still apply for higher quotas.

## 7. Payments and tax for Indonesian creators

### Takeaway
Payouts go through AdSense for YouTube. Google withholds US tax only on earnings from US viewers. Without tax info, Google may withhold up to 24% of total worldwide earnings. An Indonesian individual files W-8BEN with an NPWP as the foreign TIN to claim treaty benefits. The exact Indonesia treaty rate was not found on an official page.

### Cited Findings
- **VERIFIED:**
  - If no tax info is submitted, Google may be required to deduct up to 24% of total worldwide earnings.
  - Treaty income types are Other Copyright Royalties (YPP), Motion Picture & TV Royalties, and Services (AdSense).
  - Non-US individuals generally use W-8BEN, and a treaty claim needs a foreign TIN. The page's example for Indonesia is NPWP.
  - Check tax info and claim treaty benefits by 10 Dec each year. Forms expire at the end of the third full calendar year after signing.
  - Source: [YouTube Help 10390801](https://support.google.com/youtube/answer/10390801?hl=en)
- **UNVERIFIED:** non-US rates range from 0% to 30% on US-viewer earnings depending on the treaty. The rate shown under AdSense "Manage tax info" is authoritative. — [YouTube Help 10391362 (snippet only)](https://support.google.com/youtube/answer/10391362?hl=en)
- **UNVERIFIED:** Indonesia and the US are treaty partners and Indonesian YouTubers can claim a reduced rate (no percentage given). — [Ortax](https://ortax.org/pajak-adsense-youtube); an Indonesian DDTC guide reportedly claims 0% via W-8BEN, which is unconfirmed and conflicts with the commonly cited 10% royalty rate — [DDTC](https://news.ddtc.co.id/literasi/tips-trik/37224/cara-mengisi-informasi-pajak-pada-google-adsense-bagi-youtuber)
- **UNVERIFIED (background knowledge, not sourced this session):** the US-Indonesia treaty is commonly cited as giving a 10% rate on royalties. Verify it in AdSense or the IRS treaty table.

### Inferences
- The creator should submit W-8BEN with an NPWP and claim the treaty for "Other Copyright Royalties" before 10 Dec 2026. That avoids the 24% worldwide backup rate.

### Gaps
- No official Indonesia-specific withholding percentage was found.
- Indonesian domestic obligations (PPh on foreign income, reporting in the SPT Tahunan, possible PPh 21/26 or final rates for content creators) were not researched in this session, so I found no reliable source here.
- AdSense payment threshold and payment methods for Indonesia were not checked.

## 8. Real creator experiences: November 2026 demonetizations, appeals, reversals, Indonesia

### Takeaway
The best-documented November 2026 case is **ALS Cyborg** (Brad Smith, Neuralink patient using an ElevenLabs clone of his own voice). He was removed from YPP on Thanksgiving for "unsatisfying or off-putting content", posted about it on 26 Nov, and was reinstated on 27 Nov after public pressure and a video appeal. I found no reliable source documenting a broad "November 2026 wave" beyond creator posts.

### Cited Findings
- **UNVERIFIED (Dexerto, 26-28 Nov 2026):**
  - The ALS Cyborg channel was removed from YPP for "unsatisfying or off-putting content".
  - Smith believed automated review misread his AI-recreated voice. He admitted that 13 long videos in one week with similar descriptions "can look automated at first glance".
  - He submitted a video appeal asking for a human second look.
  - On 27 Nov, TeamYouTube said the channel "has been reinstated into the YouTube Partner Program", apologized, and advised him to check monetization per video.
  - Smith said it "should not take getting 500,000 people angry just to get a real human review".
  - Source: [Dexerto](https://www.dexerto.com/youtube/youtube-apologizes-and-restores-monetization-to-neuralink-als-patient-who-speaks-with-ai-voice-3431900/); also [Dexerto on X](https://x.com/Dexerto/status/2126704219239698583)
- **UNVERIFIED (creator post, Nov 2026):** the channel network "onca" (1M subscribers) says YouTube approved its appeals, demonetized the same channels again months later, and removed monetization from all its other channels. — [onca on X](https://x.com/onca_yt/status/2126496894704607234)
- **UNVERIFIED:** coverage describes collateral damage to human faceless creators from the AI-slop crackdown. — [The Next Web](https://thenextweb.com/news/youtube-ai-slop-crackdown-faceless-creators-collateral-damage)
- **VERIFIED, appeal mechanics (application rejection):** you can appeal within 21 days or reapply after 30 days, with a 90-day wait after a repeat rejection. — [72851](https://support.google.com/youtube/answer/72851?hl=en). The channel monetization policy page directs YPP members to Creator Support. — [1311392](https://support.google.com/youtube/answer/1311392?hl=en)

### Inferences
- The ALS Cyborg case shows that automated review can flag AI voices together with bursty, similar-looking uploads under the "off-putting" or "generic" categories. Varying titles and descriptions, spacing uploads, and preparing a video appeal that explains the human creative process are prudent measures. Reversals for ordinary creators without public pressure appear slow or inconsistent (onca's report).

### Gaps
- The appeal flow for demonetization (as opposed to an application rejection), including the requirement for a short explanatory video, was not confirmed on an official page this session. The 21-day window I verified applies to rejected applications.
- No reliable news (Kompas, Tempo) on Indonesian AI or faceless creators demonetized in Nov 2026 was found. Searches returned nothing Indonesia-specific.
- No mainstream outlet (The Verge, TechCrunch) confirming a broad November 2026 wave was found.
