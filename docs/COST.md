# What it cost, exactly

The video cost **$3.30 of quota**: 18 generations, 132 billed seconds of `MiniMax-H3-Lite` 480P at the
list price of $0.025 per second. On the Explore plan that is 26 % of one week's allowance and 6 % of
the month. No cash left the account and no Credits were used.

```mermaid
flowchart LR
  A["18 generations<br/>132 billed seconds"] --> B["list price<br/>H3-Lite 480P<br/>$0.025 per second"]
  B --> C["$3.30 of quota"]
  C --> D["Explore weekly pool<br/>about $12.69 at list price"]
  D --> E["26 % of the week<br/>6 % of the month"]
  F["text turns in the same window<br/>about 8 points, $1.06"] --> D
```

## What is measured, what is documented, what is estimated

| | |
|---|---|
| Measured | billed seconds and tokens of every generation (the task records), the quota readings of the run |
| Documented | an M Plan key deducts pay-as-you-go priced calls from the included quota at the endpoint's list price (M Plan FAQ, "Can the M Plan API key and the standard API Key be used interchangeably?") |
| Documented | the price list: `MiniMax-H3-Lite` 480P output is $0.025 per second, input audio is free, the first 5 input images per task are free (pricing overview, 3 December 2026) |
| Estimated | the weekly pool in dollars. The plan does not publish it. We use the monthly price divided by 4.333 weeks, and the batch readings below agree with it |
| Estimated | the share of the text turns. The quota endpoint returns whole percent only and has no usage history; the console usage page does |

## 1. Every generation (measured)

| UTC | Take | Billed s | Tokens | Audio in | Images in |
|---|---|---:|---:|---:|---:|
| 13:51:32 | test-01-diner-phone | 4 | 41,664 | 0 | 0 |
| 14:04:17 | S00 | 4 | 41,664 | 0 | 0 |
| 14:26:09 | LIPSYNC-a1 | 4 | 50,447 | 4 | 1 |
| 15:21:05 | LIPSYNC-e1 | 4 | 50,447 | 4 | 1 |
| 15:34:01 | S08 | 4 | 50,447 | 4 | 1 |
| 15:36:17 | S09 | 4 | 50,447 | 4 | 1 |
| 15:36:49 | S10 | 5 | 60,943 | 5 | 1 |
| 15:37:28 | S11 | 5 | 60,943 | 5 | 1 |
| 15:38:00 | S12 | 5 | 60,943 | 5 | 1 |
| 15:39:54 | S13 | 10 | 113,423 | 10 | 1 |
| 15:47:04 | S04 | 10 | 113,423 | 10 | 1 |
| 15:48:28 | S05 | 10 | 113,423 | 10 | 1 |
| 15:50:24 | S06 | 9 | 102,927 | 9 | 1 |
| 15:52:59 | S07 | 14 | 155,407 | 14 | 1 |
| 15:55:08 | S14 | 10 | 113,423 | 10 | 1 |
| 15:55:50 | S01 | 10 | 112,623 | 0 | 1 |
| 15:56:33 | S02 | 10 | 112,623 | 0 | 1 |
| 15:58:07 | S03 | 10 | 112,623 | 0 | 1 |
| | **18 generations** | **132** | **1,517,840** | | |

The times are the file times of the task records, in UTC, on 5 December 2026. The tokens follow one
formula: 10,416 per second of 480P video, plus 8,463 per input image, plus 80 per second of input
audio. Tokens are the model's own accounting; the price list bills seconds.

## 2. The price list (MiniMax pricing overview, 3 December 2026)

| Item | Price |
|---|---|
| `MiniMax-H3-Lite` 480P, output video | $0.025 per second |
| `MiniMax-H3-Lite` 480P, input video | $0.025 per second (not used) |
| Input images | first 5 per task free, then $0.02 each |
| Input audio | free |
| `MiniMax-M4` text | $0.80 input, $3.10 output, $0.05 cache read, per million tokens |

## 3. The video

| | Seconds | Cost |
|---|---:|---:|
| The 15 film takes (S00 to S14) | 120 | $3.00 |
| Three test takes | 12 | $0.30 |
| **All generations** | **132** | **$3.30** |

Input charges: none. Every task carried one image (the first five are free) and the sung takes
carried a vocal clip (audio input is free).

## 4. The quota log (weekly remaining, 5 December 2026)

| UTC | Remaining | What happened before the reading |
|---|---:|---|
| 14:40:43 | 66 % | test-01, S00 and LIPSYNC-a1 (12 s) and the session so far |
| 15:22:28 | 60 % | LIPSYNC-e1 (4 s) and about ten chat turns |
| 15:27:40 | 59 % | one short answer |
| 15:28:44 | 58 % | one short answer |
| about 15:39 | 52 % | S08 to S13 (33 s) and one answer |
| about 15:59 | 34 % | S04 to S07, S14, S01 to S03 (83 s) |

The endpoint (`GET /v1/token_plan/remains`) returns whole percent, so every reading carries about one
point of rounding. The 5-hour window stayed at 100 % the whole time: image and video calls do not
count against it.

## 5. From quota to money

The weekly pool in dollars is not published. With the Explore price of $55 per month and 4.333 weeks
per month, one week of quota is worth $12.69 at list price; with yearly billing ($550) it is $10.58.

| | Monthly ($55) | Yearly ($550) |
|---|---:|---:|
| Weekly pool at list price | $12.69 | $10.58 |
| Video, $3.30 | 26.0 % of the week, 6.0 % of the month | 31.2 % of the week |
| Video inside the logged window, 120 s, $3.00 | 23.6 points | 28.4 points |
| Text turns inside the window, about 8.4 points | $1.06 | $0.88 |
| Whole window, 32 points | $4.06, 7.4 % of the month | $3.39 |

Cross-check against the three batches inside the window (video points predicted at the monthly rate):

| Batch | Seconds | Predicted | Measured drop |
|---|---:|---:|---:|
| LIPSYNC-e1 | 4 | 0.79 points | 6 points |
| S08 to S13 | 33 | 6.50 points | 6 points |
| S04 to S07, S14, S01 to S03 | 83 | 16.35 points | 18 points |
| Sum | 120 | 23.6 points | 32 points |

The difference, about 8 points, is the text: the turns that wrote the scripts and the prompts, each
one re-reading a long conversation. The text turns before 14:40 are not in the log.

Cash: nothing. An M Plan key spends the included quota first; the account balance is charged only
with a pay-as-you-go key, and the quota never reached zero, so no Credits were used.

## 6. What one week of Explore buys if it goes into video only

| Model and resolution | List price | Seconds per week | An 8 s clip | 100 clips |
|---|---:|---:|---:|---:|
| `MiniMax-H3-NC` 480P (Nunchux AI) | $0.022 | 577 | $0.18 | $18 |
| `MiniMax-H3-Lite` 480P (this run) | $0.025 | 508 | $0.20 | $20 |
| `MiniMax-H3-Lite` 768P | $0.040 | 317 | $0.32 | $32 |
| `MiniMax-H3-Highspeed` 480P | $0.040 | 317 | $0.32 | $32 |
| `MiniMax-H3-Highspeed` 768P | $0.060 | 212 | $0.48 | $48 |
| `MiniMax-H3` 768P | $0.080 | 159 | $0.64 | $64 |
| `MiniMax-H3` 2K | $0.130 | 98 | $1.04 | $104 |

## 7. Other hosts, per second of output (read 6 December 2026)

| Route | Price | 8 s clip | Note |
|---|---:|---:|---|
| fal `H3 Max Turbo` image-to-video 480P | $0.025 | $0.20 | one start image; `target_audio_url` pins the soundtrack |
| fal `H3 Max Turbo` reference 480P | $0.050 | $0.40 | image, video and audio references |
| fal `H3 Max` reference 480P | $0.050 | $0.40 | same, plus 4,096 reference tokens included |
| fal `Seedance 2.0 Mini` 480p | about $0.072 | $0.58 | $0.007 per 1,000 tokens; native audio |
| fal `H3 Max Lip Sync` 768P | $0.080 | $0.64 | photo plus audio, the same job as this pipeline |
| fal `Veo 3.1 Fast` 720p with audio | $0.150 | $1.20 | the model invents the voice from the prompt |
| fal `Kling LipSync` | $0.014 per input second | $0.11 | a second pass on finished footage, not a generator |

For the job this pipeline does (one portrait plus a voice clip, lip-synced), the plan is already the
cheapest branded route: fal's Turbo at 480P costs the same, everything with references costs twice as
much, and the only cheaper variant is `H3-NC` at $0.022 on a third-party host. What is cheaper is
another kind of model: text-to-video with native speech, such as Veo 3.1 Fast, where the voice is
invented per clip and the face is not locked to a reference.

## 8. Reproduce the numbers

```bash
python3 scripts/cost_figures.py
```

It prints the tables above from the measured seconds, the readings and the price list. The exact
split between video and text is on the console usage page
(`https://platform.minimax.io/console/usage`); the API has no usage-history endpoint.
