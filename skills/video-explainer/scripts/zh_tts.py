#!/usr/bin/env python3
"""Speech with Qwen3-TTS 0.6B CustomVoice (Qwen team, Apache 2.0): Chinese, or English with an English speaker.
Runs in its own venv.

usage: zh_tts.py jobs.json
jobs.json: {"speaker": "Serena", "language": "Chinese", "jobs": [{"text": "...", "out": "/path/file.f32"}]}
Writes mono float32 at 24 kHz (raw) per job; build.py trims and caches it.
"""

import importlib
import json
import sys

np = importlib.import_module("numpy")
torch = importlib.import_module("torch")
Qwen3TTSModel = importlib.import_module("qwen_tts").Qwen3TTSModel

RATE = 24000
with open(sys.argv[1], encoding="utf8") as f:
    spec = json.load(f)
dev = "mps" if torch.backends.mps.is_available() else "cpu"
model = Qwen3TTSModel.from_pretrained(
    "Qwen/Qwen3-TTS-12Hz-0.6B-CustomVoice", device_map=dev, dtype=torch.float32
)
for i, job in enumerate(spec["jobs"]):
    torch.manual_seed(1234 + job.get("attempt", 0))
    wavs, sr = model.generate_custom_voice(
        text=job["text"],
        language=spec.get("language", "Chinese"),
        speaker=spec.get("speaker", "Serena"),
        instruct=spec.get("instruct") or None,
    )
    a = np.asarray(wavs[0], dtype=np.float32)
    if sr != RATE:
        x = np.linspace(0, len(a) - 1, int(len(a) * RATE / sr))
        a = np.interp(x, np.arange(len(a)), a).astype(np.float32)
    a.tofile(job["out"])
    print(f"{i + 1}/{len(spec['jobs'])}", flush=True)
