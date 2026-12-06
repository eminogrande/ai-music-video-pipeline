"""Cost accounting for the music video: billed seconds, list prices, quota shares, cheaper routes.

Usage: python3 scripts/cost_figures.py
Pure standard library. Inputs are the task records of the run of 5 December 2026 (billed seconds per
generation), the quota readings of that day, and the public price lists (MiniMax pricing overview,
last changed 3 December 2026; fal.ai model pages, read 6 December 2026).
"""
WEEKS_PER_MONTH = 52 / 12

# --- measured: every generation of the run, (name, billed seconds, tokens, audio seconds in, images in)
GENERATIONS = [
    ("test-01-diner-phone", 4, 41664, 0, 0),
    ("S00", 4, 41664, 0, 0),
    ("LIPSYNC-a1", 4, 50447, 4, 1),
    ("LIPSYNC-e1", 4, 50447, 4, 1),
    ("S08", 4, 50447, 4, 1),
    ("S09", 4, 50447, 4, 1),
    ("S10", 5, 60943, 5, 1),
    ("S11", 5, 60943, 5, 1),
    ("S12", 5, 60943, 5, 1),
    ("S13", 10, 113423, 10, 1),
    ("S04", 10, 113423, 10, 1),
    ("S05", 10, 113423, 10, 1),
    ("S06", 9, 102927, 9, 1),
    ("S07", 14, 155407, 14, 1),
    ("S14", 10, 113423, 10, 1),
    ("S01", 10, 112623, 0, 1),
    ("S02", 10, 112623, 0, 1),
    ("S03", 10, 112623, 0, 1),
]
TESTS = {"test-01-diner-phone", "LIPSYNC-a1", "LIPSYNC-e1"}

# --- measured: weekly quota remaining, (UTC, percent, what happened before the reading)
READINGS = [
    ("14:40:43", 66, "after test-01, S00 and LIPSYNC-a1 (12 s) and the session so far"),
    ("15:22:28", 60, "after LIPSYNC-e1 (4 s) and about ten chat turns"),
    ("15:27:40", 59, "one short answer later"),
    ("15:28:44", 58, "one short answer later"),
    ("about 15:39", 52, "after S08 to S13 (33 s) and one answer"),
    ("about 15:59", 34, "after S04 to S07, S14, S01 to S03 (83 s)"),
]

# --- price list: MiniMax, output video per second, input audio free, first 5 input images per task free
MINIMAX = {
    "MiniMax-H3-Lite 480P (used)": 0.025,
    "MiniMax-H3-NC 480P (Nunchux AI)": 0.022,
    "MiniMax-H3-Lite 768P": 0.04,
    "MiniMax-H3-Highspeed 480P": 0.04,
    "MiniMax-H3-Highspeed 768P": 0.06,
    "MiniMax-H3 768P": 0.08,
    "MiniMax-H3 2K": 0.13,
}
# --- other hosts: per second of output unless noted; source is each model's own fal.ai page
OTHERS = {
    "fal H3 Max Turbo i2v/t2v 480P": 0.025,
    "fal H3 Max Turbo reference 480P": 0.05,
    "fal H3 Max reference 480P": 0.05,
    "fal Seedance 2.0 Mini 480p (about, per 1,000 tokens)": 0.0721,
    "fal H3 Max Lip Sync 768P": 0.08,
    "fal Veo 3.1 Fast 720p with audio": 0.15,
    "fal Kling LipSync (per second of input video)": 0.014,
}
M4_INPUT, M4_OUTPUT, M4_CACHE = 0.80, 3.10, 0.05      # $ per million tokens
PLAN_MONTHLY, PLAN_YEARLY = 55, 550                   # Explore, USD
CLIP_S = 8                                            # one short vertical marketing clip


def main():
    total_s = sum(g[1] for g in GENERATIONS)
    film_s = sum(g[1] for g in GENERATIONS if g[0] not in TESTS)
    test_s = total_s - film_s
    tokens = sum(g[2] for g in GENERATIONS)
    rate = MINIMAX["MiniMax-H3-Lite 480P (used)"]
    video_usd = total_s * rate
    drop = READINGS[0][1] - READINGS[-1][1]
    weekly_m, weekly_y = PLAN_MONTHLY / WEEKS_PER_MONTH, PLAN_YEARLY / 52
    video_points = 100 * video_usd / weekly_m

    print(f"generations {len(GENERATIONS)}  billed seconds {total_s} (film {film_s}, tests {test_s})  tokens {tokens:,}")
    print(f"video at list price: {total_s} s x ${rate} = ${video_usd:.2f} "
          f"(film ${film_s * rate:.2f}, tests ${test_s * rate:.2f})")
    print(f"input charges: 0 (one image per task, first 5 free; audio input free)")
    print()
    for when, percent, note in READINGS:
        print(f"  {when:>12}  {percent:3d} %  {note}")
    print(f"quota drop over the run: {drop} points (whole percent readings, so about +-1 per reading)")
    print()
    print(f"Explore monthly ${PLAN_MONTHLY}: ${weekly_m:.2f} per week at list price")
    print(f"  video ${video_usd:.2f} = {video_points:.1f} % of the week = {100 * video_usd / PLAN_MONTHLY:.1f} % of the month")
    print(f"Explore yearly ${PLAN_YEARLY}: ${weekly_y:.2f} per week at list price")
    print(f"  video ${video_usd:.2f} = {100 * video_usd / weekly_y:.1f} % of the week")
    print()
    print("inside the logged window (first to last reading):")
    window_s = 120                      # LIPSYNC-e1 4 s, S08-S13 33 s, the 8 takes 83 s
    window_video = 100 * window_s * rate / weekly_m
    print(f"  video {window_s} s = ${window_s * rate:.2f} = {window_video:.1f} points")
    print(f"  text turns: about {drop - window_video:.1f} points = ${weekly_m * (drop - window_video) / 100:.2f} "
          f"(monthly) or ${weekly_y * (drop - window_video) / 100:.2f} (yearly)")
    print(f"  whole window: {drop} points = ${weekly_m * drop / 100:.2f} = "
          f"{100 * weekly_m * drop / 100 / PLAN_MONTHLY:.1f} % of the month (monthly)")
    print()
    print("batch cross-check (video points predicted at the monthly rate):")
    for label, seconds, measured in (("LIPSYNC-e1", 4, 66 - 60), ("6 chorus takes", 33, 58 - 52),
                                     ("8 takes", 83, 52 - 34)):
        predicted = 100 * seconds * rate / weekly_m
        print(f"  {label:15s} {seconds:3d} s  predicted {predicted:5.2f} points  measured drop {measured} points "
              f"(includes the text turns in between)")
    print()
    print("one full week of Explore spent on video only (monthly billing):")
    for name, price in MINIMAX.items():
        print(f"  {name:36s} ${price:.3f}/s  {weekly_m / price:6.0f} s per week  "
              f"{CLIP_S} s clip ${CLIP_S * price:.2f}  100 clips ${100 * CLIP_S * price:.0f}")
    print("other hosts:")
    for name, price in OTHERS.items():
        print(f"  {name:52s} ${price:.4f}/s  {CLIP_S} s clip ${CLIP_S * price:.2f}")
    print()
    print(f"MiniMax-M4 text: ${M4_INPUT} per M input tokens, ${M4_OUTPUT} per M output, ${M4_CACHE} per M cache reads")


if __name__ == "__main__":
    main()
