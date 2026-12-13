import math
import os
import struct
import subprocess
import wave

SAMPLE_RATE = 44100

NOTES = [
    ("---", 0.0),
    ("C3", 130.81), ("C#3", 138.59), ("D3", 146.83), ("D#3", 155.56),
    ("E3", 164.81), ("F3", 174.61), ("F#3", 185.00), ("G3", 196.00),
    ("G#3", 207.65), ("A3", 220.00), ("A#3", 233.08), ("B3", 246.94),
    ("C4", 261.63), ("C#4", 277.18), ("D4", 293.66), ("D#4", 311.13),
    ("E4", 329.63), ("F4", 349.23), ("F#4", 369.99), ("G4", 392.00),
    ("G#4", 415.30), ("A4", 440.00), ("A#4", 466.16), ("B4", 493.88),
    ("C5", 523.25), ("C#5", 554.37), ("D5", 587.33), ("D#5", 622.25),
    ("E5", 659.25),
]

INST_NAMES = {
    1: "SQUARE",
    2: "SAW",
    3: "TRIANGLE",
    4: "SINE",
}

# Preloaded with a starter G#m motif (i - bVII - bVI - bVII)
_pattern = [
    10, 0, 14, 0,   # G#3 . C4 .
    8,  0, 12, 0,   # F#3 . A#3 .
    6,  0, 10, 0,   # E3  . G#3 .
    8,  0, 12, 0,   # F#3 . A#3 .
]

def _osc(phase, inst):
    if inst == 1:  # Square
        return 0.6 if phase < 0.5 else -0.6
    elif inst == 2:  # Sawtooth
        return 0.7 * (2.0 * phase - 1.0)
    elif inst == 3:  # Triangle
        return 0.85 * (1.0 - 4.0 * abs(round(phase - 0.25) - (phase - 0.25)))
    else:  # Sine
        return 0.85 * math.sin(2.0 * math.pi * phase)

def _render_samples(seq_indices, bpm, inst):
    step_sec = (60.0 / bpm) / 2.0  # 8th-note steps
    frames_per_step = int(SAMPLE_RATE * step_sec)
    out = bytearray()
    for note_idx in seq_indices:
        _, freq = NOTES[note_idx % len(NOTES)]
        for n in range(frames_per_step):
            if freq <= 0.0:
                sample = 0
            else:
                t = n / SAMPLE_RATE
                phase = (t * freq) % 1.0
                # Smooth attack/decay envelope to avoid clicks
                env = min(1.0, n / 300.0) * max(0.0, 1.0 - (n / frames_per_step) * 0.65)
                val = _osc(phase, inst) * env
                sample = int(max(-32767, min(32767, val * 28000)))
            out += struct.pack("<h", sample)
    return out

def _write_wav(path, pcm_bytes):
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm_bytes)

def _sync_vars(interp):
    cur = int(interp.vars.get("cursor", 0)) % 16
    inst = int(interp.vars.get("inst", 1))
    interp.vars["cursor"] = cur
    interp.vars["inst_name"] = INST_NAMES.get(inst, "SQUARE")
    row1 = ""
    row2 = ""
    for i in range(16):
        label = NOTES[_pattern[i]][0].ljust(3)
        if i == cur:
            row1 += f"[{i+1:02d}] "
            row2 += f"[{label}]"
        else:
            row1 += f" {i+1:02d}  "
            row2 += f" {label} "
    interp.vars["grid_top"] = row1
    interp.vars["grid_notes"] = row2

def init_cmd(interp, stmt):
    _sync_vars(interp)

def move_cmd(interp, stmt):
    inner = stmt[len("tone.move("):-1].strip()
    delta = int(interp.val(inner))
    cur = (int(interp.vars.get("cursor", 0)) + delta) % 16
    interp.vars["cursor"] = cur
    _sync_vars(interp)

def pitch_cmd(interp, stmt):
    inner = stmt[len("tone.pitch("):-1].strip()
    delta = int(interp.val(inner))
    cur = int(interp.vars.get("cursor", 0)) % 16
    _pattern[cur] = (_pattern[cur] + delta) % len(NOTES)
    _sync_vars(interp)

def preview_cmd(interp, stmt):
    cur = int(interp.vars.get("cursor", 0)) % 16
    inst = int(interp.vars.get("inst", 1))
    note_idx = _pattern[cur]
    if note_idx == 0:
        # Toggle rest to G#3 (10) on Enter if currently empty
        _pattern[cur] = 10
        note_idx = 10
        _sync_vars(interp)
    pcm = _render_samples([note_idx], 220.0, inst)
    tmp = "/tmp/esynth_prev.wav"
    _write_wav(tmp, pcm)
    subprocess.Popen(
        ["ffplay", "-nodisp", "-autoexit", tmp],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

def play_cmd(interp, stmt):
    bpm = float(interp.vars.get("bpm", 157))
    inst = int(interp.vars.get("inst", 1))
    pcm = _render_samples(_pattern, bpm, inst)
    tmp = "/tmp/esynth_seq.wav"
    _write_wav(tmp, pcm)
    subprocess.Popen(
        ["ffplay", "-nodisp", "-autoexit", tmp],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

def save_cmd(interp, stmt):
    inner = stmt[len("tone.save("):-1].strip()
    fname = str(interp.val(inner)).strip() or "song.wav"
    if not fname.endswith(".wav"):
        fname += ".wav"
    bpm = float(interp.vars.get("bpm", 157))
    inst = int(interp.vars.get("inst", 1))
    pcm = _render_samples(_pattern, bpm, inst)
    _write_wav(fname, pcm)
    interp.vars["saved_path"] = os.path.abspath(fname)

def register(interp):
    interp.extensions["tone.init("] = init_cmd
    interp.extensions["tone.move("] = move_cmd
    interp.extensions["tone.pitch("] = pitch_cmd
    interp.extensions["tone.preview("] = preview_cmd
    interp.extensions["tone.play("] = play_cmd
    interp.extensions["tone.save("] = save_cmd
