"""Fixes the times of script words that align.py had to interpolate (words Whisper spells differently, such as
foreign words written phonetically). For each run of such words it takes the words Whisper heard in the same stretch
and shares their time out by letter count.
usage: python refine_align.py <narration.wav> <words.json> [--lang de]"""
import sys, os, json, re, subprocess, difflib
import numpy as np, imageio_ffmpeg
from faster_whisper import WhisperModel
args = sys.argv[1:]; lang = "en"
if "--lang" in args: i = args.index("--lang"); lang = args[i + 1]; del args[i:i + 2]
wav, wj = args
raw = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", wav, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True, check=True).stdout
audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0
segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(audio, word_timestamps=True, vad_filter=False, language=lang)
heard = [w for s in segs for w in s.words]
norm = lambda s: re.sub(r"[^\w']", "", s.lower())
d = json.load(open(wj, encoding="utf-8")); W = d["words"]
a, b = [norm(w["w"]) for w in W], [norm(h.word) for h in heard]
matched = [False] * len(W)
for tag, i0, i1, j0, j1 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
    if tag == "equal" or (tag == "replace" and i1 - i0 == j1 - j0):
        for k in range(i1 - i0): matched[i0 + k] = True
fixed = 0; i = 0
while i < len(W):
    if matched[i]: i += 1; continue
    j = i
    while j < len(W) and not matched[j]: j += 1
    t0 = W[i - 1]["end"] if i > 0 else 0.0; t1 = W[j]["t"] if j < len(W) else d["speech_end"]
    hw = [h for h in heard if h.start >= t0 - 0.05 and h.end <= t1 + 0.05 and norm(h.word)]
    if hw:
        # letter timeline of what was heard, then script words take their share of letters
        marks = []
        for h in hw:
            n = max(1, len(norm(h.word)))
            marks += [h.start + (h.end - h.start) * (k + 0.5) / n for k in range(n)]
        lens = [max(1, len(a[k])) for k in range(i, j)]; tot = sum(lens); c = 0
        for k, L in zip(range(i, j), lens):
            s0 = marks[min(len(marks) - 1, int(c / tot * len(marks)))]; c += L
            s1 = marks[min(len(marks) - 1, int(c / tot * len(marks)) - 1)]
            W[k]["t"], W[k]["end"] = round(s0 - 0.03, 3), round(max(s1 + 0.03, s0 + 0.05), 3); fixed += 1
    i = j
for k in range(1, len(W)):  # keep onsets increasing
    if W[k]["t"] <= W[k - 1]["t"]: W[k]["t"] = round(W[k - 1]["t"] + 0.04, 3)
json.dump(d, open(wj, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(f"{fixed} interpolated words re-timed from what was heard")
