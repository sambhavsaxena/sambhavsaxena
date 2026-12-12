#!/usr/bin/env python3
"""
Vox Documentary Audio Pipeline:
  1. Broadcast-paces & EQs narration (--pace 1.15)
  2. Runs ffmpeg silencedetect with exact intro delay to output exact phrase timestamps (--analyze)
  3. Synthesizes a 102 BPM warm Rhodes/marimba editorial music bed + beat-synced foley & mixes cleanly.

Usage:
  python3 scripts/mix_vox_audio.py --vo raw_vo.mp3 --out ./out --pace 1.15 --analyze
  python3 scripts/mix_vox_audio.py --vo raw_vo.mp3 --out ./out --pace 1.15 --events events.json
"""
import argparse, json, math, os, random, shutil, struct, subprocess, wave

FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"
FFPROBE = shutil.which("ffprobe") or "/opt/homebrew/bin/ffprobe"
SR = 44100

def pace_vo(src, dst, tempo):
    subprocess.run([
        FFMPEG, "-y", "-v", "error", "-i", src,
        "-af", f"atempo={tempo},highpass=f=75,equalizer=f=3200:t=q:w=1.2:g=2.2,"
               f"acompressor=threshold=-18dB:ratio=2.5:attack=10:release=120,loudnorm=I=-15:TP=-1.5:LRA=9",
        dst
    ], check=True)
    dur = float(subprocess.check_output([
        FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", dst
    ]).decode().strip())
    return dur

def analyze_silences(wav_path, delay_ms=180):
    p = subprocess.run([
        FFMPEG, "-i", wav_path,
        "-af", f"adelay={delay_ms}|{delay_ms},silencedetect=n=-32dB:d=0.14",
        "-f", "null", "-"
    ], stderr=subprocess.PIPE, text=True)
    for line in p.stderr.splitlines():
        if "silence_" in line:
            print(line.split("] ", 1)[-1])

def synth_bed_and_mix(vo_wav, out_dir, duration, events):
    N = int(SR * duration)
    bed = [0.0] * N

    def add_note(t0, dur, freq, amp, attack=0.015):
        i0, i1 = max(0, int(t0*SR)), min(N, int((t0+dur)*SR))
        for i in range(i0, i1):
            u = (i - i0) / max(1, i1 - i0)
            t = (i - i0) / SR
            env = min(1.0, (i - i0) / max(1, int(attack*SR))) * math.exp(-u * 2.8)
            s = math.sin(2*math.pi*freq*t)*0.72 + math.sin(4*math.pi*freq*t)*0.20 + math.sin(6*math.pi*freq*t)*0.08
            bed[i] += s * amp * env

    def add_tick(t0, amp=0.08, freq=2200):
        i0, L = max(0, int(t0*SR)), int(0.022*SR)
        for k in range(L):
            if i0 + k >= N: break
            u = k / L
            bed[i0 + k] += (math.sin(2*math.pi*freq*(k/SR))*0.45 + random.uniform(-1,1)*0.55) * amp * math.exp(-u*18.0)

    def add_paper(t0, dur=0.22, amp=0.14):
        i0, i1 = max(0, int(t0*SR)), min(N, int((t0+dur)*SR))
        hp, prev = 0.0, 0.0
        for i in range(i0, i1):
            u = (i - i0) / max(1, i1 - i0)
            r = random.uniform(-1, 1)
            hp = 0.72 * (hp + r - prev); prev = r
            bed[i] += hp * amp * (math.sin(math.pi * u) ** 1.3)

    def add_boom(t0, dur=1.8, f0=104.0, f1=36.0, amp=0.42):
        i0, i1 = max(0, int(t0*SR)), min(N, int((t0+dur)*SR))
        ph = 0.0
        for i in range(i0, i1):
            u = (i - i0) / max(1, i1 - i0)
            ph += 2*math.pi*(f0 + (f1 - f0)*u)/SR
            env = min(1.0, (i - i0)/max(1, int(0.01*SR))) * ((1.0 - u) ** 2.0)
            bed[i] += math.sin(ph) * amp * env

    step = 60.0 / 102.0
    chords = [
        [146.83, 220.00, 261.63, 329.63],
        [116.54, 174.61, 220.00, 293.66],
        [130.81, 196.00, 261.63, 329.63],
        [110.00, 164.81, 220.00, 261.63],
    ]
    b = 0
    while b * step < duration - 0.8:
        t = b * step
        ch = chords[(b // 4) % len(chords)]
        if b % 4 == 0:
            for f in ch: add_note(t, step*4.2, f, 0.042, attack=0.08)
            add_note(t, step*1.8, ch[0]*0.5, 0.13, attack=0.015)
        if b % 2 == 1:
            add_note(t, 0.18, ch[(b % 3) + 1]*2.0, 0.028, attack=0.004)
        add_tick(t, amp=0.032 if b % 2 == 0 else 0.018, freq=2600 if b % 2 == 0 else 3400)
        b += 1

    for ev in events:
        kind, t0 = ev["type"], float(ev["t"])
        if kind == "paper": add_paper(t0, ev.get("dur", 0.22), ev.get("amp", 0.15))
        elif kind == "tick": add_tick(t0, ev.get("amp", 0.12), ev.get("freq", 1700))
        elif kind == "boom": add_boom(t0, ev.get("dur", 1.8), ev.get("f0", 104.0), ev.get("f1", 36.0), ev.get("amp", 0.42))

    for i in range(N):
        t = i / SR
        bed[i] *= min(1.0, t / 0.5) * min(1.0, (duration - t) / 1.2)

    bed_wav = os.path.join(out_dir, "vox_bed.wav")
    with wave.open(bed_wav, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", int(math.tanh(x*1.1)*0.9*32767)) for x in bed))

    final_wav = os.path.join(out_dir, "vox_mix.wav")
    subprocess.run([
        FFMPEG, "-y", "-v", "error", "-i", vo_wav, "-i", bed_wav,
        "-filter_complex", "[0:a]adelay=180|180,volume=1.08[vo];[1:a]volume=0.34[bed];"
                           "[vo][bed]amix=inputs=2:duration=longest:dropout_transition=2,alimiter=limit=0.95[out]",
        "-map", "[out]", "-ar", "44100", "-ac", "2", final_wav
    ], check=True)
    print("MIXED FINAL AUDIO ->", final_wav)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--vo", required=True)
    ap.add_argument("--out", default="./out")
    ap.add_argument("--pace", type=float, default=1.15)
    ap.add_argument("--pad", type=float, default=0.8)
    ap.add_argument("--analyze", action="store_true")
    ap.add_argument("--events", help="Optional JSON array of {type: paper|tick|boom, t: seconds}")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    paced = os.path.join(args.out, "vo_paced.wav")
    dur = pace_vo(args.vo, paced, args.pace)
    print(f"Paced VO duration: {dur:.3f}s (total video target: {dur + args.pad:.2f}s)")
    if args.analyze:
        analyze_silences(paced)
    events = json.load(open(args.events)) if args.events else []
    synth_bed_and_mix(paced, args.out, dur + args.pad, events)
