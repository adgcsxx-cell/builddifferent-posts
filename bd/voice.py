"""Narration for story Reels: Kokoro-82M (Apache-2.0) running locally, so there is no per-video cost.

The weights come from npm (pinned version, checked against a SHA-256) and are cached outside the repo.

    say("Ten losses in a row.")  -> mono float32 at 48 kHz, silence trimmed
"""
import hashlib
import json
import os
import re
import subprocess

import numpy as np
from scipy import signal

CACHE = os.environ.get("BD_VOICE_CACHE", os.path.expanduser("~/.cache/bd-voice"))
PKGS = ["kokoro-q8-shards@1.0.0", "kokoro-js@1.2.1"]
SHA = "fbae9257e1e05ffc727e951ef9b9c98418e6d79f1c9b6b13bd59f5c9028a1478"
VOICE, SPEED = "am_onyx", 0.94
VOCAB = json.load(open(os.path.join(os.path.dirname(__file__), "voice_vocab.json"), encoding="utf-8"))
# espeak IPA -> the phoneme set the model was trained on (American English)
MAP = [("ʲ", ""), ("eɪ", "A"), ("aɪ", "I"), ("ɔɪ", "Y"), ("oʊ", "O"), ("aʊ", "W"), ("tʃ", "ʧ"), ("dʒ", "ʤ"),
       ("ɜːɹ", "ɜɹ"), ("ɜː", "ɜɹ"), ("ɚ", "əɹ"), ("əl", "ᵊl"), ("ɐ", "ə"), ("r", "ɹ"), ("x", "k"), ("ɬ", "l"),
       ("ː", ""), ("ɹɹ", "ɹ"), ("\u0329", ""), ("\u032a", ""), ("o", "ɔ"), ("e", "A")]
# Names the American phonemizer gets wrong, in the model's own phonemes
PRON = {"Abhimanyu": "ˌʌbɪmˈʌnju", "Arjuna": "ˈɑɹʤʊnə", "Arjun": "ˈɑɹʤʊn", "Krishna": "kɹˈɪʃnə", "Karna": "kˈɑɹnə",
        "Mahabharata": "məhˌɑbˈɑɹətə", "Chakravyuh": "ʧˌʌkɹəvjˈu", "Bhishma": "bˈiʃmə", "Drona": "dɹˈOnə",
        "Yudhishthira": "jʊdˈɪʃtɪɹə", "Duryodhana": "dʊɹjˈOdənə", "Ekalavya": "ˌAkəlˈʌvjə", "Bhima": "bˈimə",
        "Draupadi": "dɹˈWpədi", "Shakuni": "ʃəkˈuni", "Kurukshetra": "kˌʊɹʊkʃˈAtɹə"}
_state = {}


def _setup():
    if _state:
        return
    import espeakng_loader
    import onnxruntime as ort
    from phonemizer.backend import EspeakBackend
    from phonemizer.backend.espeak.wrapper import EspeakWrapper
    onnx = os.path.join(CACHE, "kokoro-q8.onnx")
    nm = os.path.join(CACHE, "node_modules")
    if not os.path.exists(onnx):
        os.makedirs(CACHE, exist_ok=True)
        subprocess.run(["npm", "i", "--prefix", CACHE, "--ignore-scripts", "--no-audit", "--no-fund"] + PKGS,
                       check=True, capture_output=True)
        blob = b"".join(open(os.path.join(nm, "kokoro-q8-shards", f"kokoro-q8.part{i}.bin"), "rb").read()
                        for i in range(6))
        if hashlib.sha256(blob).hexdigest() != SHA:
            raise RuntimeError("voice model checksum does not match; not using it")
        with open(onnx, "wb") as f:
            f.write(blob)
    EspeakWrapper.set_library(espeakng_loader.get_library_path())
    EspeakWrapper.set_data_path(espeakng_loader.get_data_path())
    _state["g2p"] = EspeakBackend("en-us", preserve_punctuation=True, with_stress=True)
    _state["ort"] = ort.InferenceSession(onnx, providers=["CPUExecutionProvider"])
    _state["voices"] = os.path.join(nm, "kokoro-js", "voices")


def _plain(text):
    ps = _state["g2p"].phonemize([text], strip=True)[0] if text.strip(" .,?!;:'") else text
    for a, b in MAP:
        ps = ps.replace(a, b)
    return ps


def phonemes(text):
    _setup()
    parts = re.split(r"\b(" + "|".join(sorted(PRON, key=len, reverse=True)) + r")\b", text)
    ps = ""
    for i, p in enumerate(parts):
        if i % 2:
            ps += PRON[p]
        elif p:                                             # keep the spaces that touch a name
            ps += " " * p[0].isspace() + _plain(p).strip() + " " * p[-1].isspace()
    return re.sub(r"\s+", " ", "".join(c for c in ps if c in VOCAB)).strip()


def say(text, voice=VOICE, speed=SPEED):
    """Narration is cached by text, so rebuilding a story after a drawing fix is quick."""
    key = hashlib.sha256(f"{voice}|{speed}|{text}|{MAP}{[v for k, v in PRON.items() if k in text]}".encode()).hexdigest()[:20]
    path = os.path.join(CACHE, "clips", key + ".npy")
    if os.path.exists(path):
        return np.load(path)
    y = _say(text, voice, speed)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.save(path, y)
    return y


def _say(text, voice, speed):
    _setup()
    ids = [VOCAB[c] for c in phonemes(text)]
    style = np.fromfile(os.path.join(_state["voices"], voice + ".bin"), np.float32).reshape(-1, 1, 256)
    out = _state["ort"].run(None, {"input_ids": np.array([[0, *ids, 0]], np.int64),
                                   "style": style[min(len(ids), len(style) - 1)],
                                   "speed": np.array([speed], np.float32)})[0].ravel()
    y = signal.resample_poly(out, 2, 1).astype(np.float32)          # 24 -> 48 kHz
    loud = np.where(np.abs(y) > 0.012)[0]
    if len(loud):
        y = y[max(0, loud[0] - 1200): loud[-1] + 3600].copy()
    k = 480
    y[:k] *= np.linspace(0, 1, k)
    y[-k:] *= np.linspace(1, 0, k)
    return y / (np.max(np.abs(y)) + 1e-9) * 0.8
