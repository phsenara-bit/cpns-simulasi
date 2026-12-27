#!/usr/bin/env python3
"""Bangun audio Listening Comprehension TOEFL ITP ukuran penuh (50 soal).

Sumber: _src/listening.json (Part A 30 soal, Part B 2 percakapan, Part C 3 kuliah mini).
Keluaran: listening-full-140.ogg + _src/timings.json (waktu mulai tiap soal,
supaya halaman bisa menyorot soal yang sedang dibacakan).

Jalankan: python3 build_audio_full.py
"""
import json
import os
import random
import subprocess
import sys

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "_src", "listening.json")
FINAL_DATA = os.path.join(OUT, "_src", "listening_final.json")
WORK = os.path.join(OUT, "_audio_build_full")
NARRATOR = "en-US-ChristopherNeural"
MALE = "en-US-GuyNeural"
FEMALE = "en-US-JennyNeural"
VOICE = {"N": NARRATOR, "M": MALE, "W": FEMALE}

PAUSE_ANSWER = 12.0
PAUSE_TURN = 0.45
PAUSE_BLOCK = 1.0

DIRECTIONS_A = (
    "Part A. Short conversations. In this part of the test, you will hear short "
    "conversations between two people. After each conversation, you will be asked a "
    "question about what was said. The conversations and questions will be spoken only "
    "one time, so you must answer as you listen."
)
DIRECTIONS_B = (
    "Part B. Extended conversations. In this part of the test, you will hear longer "
    "conversations between two people. After each conversation, you will be asked several "
    "questions. The conversations and questions will be spoken only one time."
)
DIRECTIONS_C = (
    "Part C. Mini-lectures. In this part of the test, you will hear three short talks. "
    "After each talk, you will be asked several questions. The talks and questions will be "
    "spoken only one time."
)


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("GAGAL: %s\n%s" % (" ".join(cmd), r.stderr[-800:]))


def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "default=nw=1:nk=1", path], capture_output=True, text=True)
    return float(r.stdout.strip())


def prepare(inp, outp, seed=777):
    """Acak urutan pilihan A-D (deterministik) lalu simpan sebagai data final.

    Audio membaca pilihan sesuai urutan ini, jadi halaman dan audio selalu sinkron.
    Tanpa pengacakan, kunci jawaban menumpuk di B (26 dari 50 soal).
    """
    groups = json.load(open(inp, encoding="utf-8"))["groups"]
    rnd = random.Random(seed)
    for g in groups:
        for q in g["questions"]:
            order = list(range(len(q["o"])))
            rnd.shuffle(order)
            q["o"] = [q["o"][i] for i in order]
            q["a"] = order.index(q["a"])
    with open(outp, "w", encoding="utf-8") as f:
        json.dump({"groups": groups}, f, ensure_ascii=False, indent=1)
    return groups


def main():
    groups = prepare(SRC, FINAL_DATA)
    os.makedirs(WORK, exist_ok=True)
    parts = []
    clock = [0.0]
    timings = {"questions": {}, "parts": {}}

    def add_silence(seconds):
        p = os.path.join(WORK, "s%04d.wav" % len(parts))
        run(["ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
             "-t", str(seconds), "-c:a", "pcm_s16le", p])
        parts.append(p)
        clock[0] += dur(p)

    def add_speech(text, voice):
        i = len(parts)
        mp3 = os.path.join(WORK, "p%04d.mp3" % i)
        wav = os.path.join(WORK, "p%04d.wav" % i)
        run(["edge-tts", "--voice", voice, "--rate=-4%", "--text", text,
             "--write-media", mp3, "--no-progress"])
        run(["ffmpeg", "-y", "-i", mp3, "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", wav])
        parts.append(wav)
        clock[0] += dur(wav)

    add_speech("Section one. Listening comprehension. In this section, you will "
               "demonstrate your ability to understand spoken English. There are three "
               "parts, with special directions for each part. Answer all questions on the "
               "basis of what is stated or implied by the speakers.", NARRATOR)
    add_silence(1.5)

    current_part = None
    for gi, group in enumerate(groups):
        part = group["part"]
        if part != current_part:
            current_part = part
            add_speech({"A": DIRECTIONS_A, "B": DIRECTIONS_B, "C": DIRECTIONS_C}[part], NARRATOR)
            add_silence(1.2)
            timings["parts"][part] = round(clock[0], 2)

        for speaker, text in group["lines"]:
            add_speech(text, VOICE[speaker])
            add_silence(PAUSE_TURN)
        add_silence(PAUSE_BLOCK)

        for q in group["questions"]:
            timings["questions"][str(q["n"])] = round(clock[0], 2)
            spoken = "Question %d. %s " % (q["n"], q["q"]) + " ".join(
                "%s. %s" % ("ABCD"[i], opt) for i, opt in enumerate(q["o"]))
            add_speech(spoken, NARRATOR)
            add_silence(PAUSE_ANSWER)
        add_silence(PAUSE_BLOCK)

    add_speech("This is the end of listening comprehension.", NARRATOR)

    listfile = os.path.join(WORK, "list.txt")
    with open(listfile, "w") as f:
        for p in parts:
            f.write("file '%s'\n" % p)

    final = os.path.join(OUT, "listening-full-140.ogg")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listfile,
         "-c:a", "libopus", "-b:a", "36k", "-ar", "48000", "-ac", "1", final])

    timings["duration"] = round(dur(final), 2)
    ttpath = os.path.join(OUT, "_src", "timings.json")
    with open(ttpath, "w") as f:
        json.dump(timings, f, indent=1)
    m = int(timings["duration"] // 60)
    print("OK: %s  %.1f MB  %d:%02d" % (final, os.path.getsize(final) / 1e6, m, timings["duration"] % 60))
    print("timings: %s" % ttpath)


if __name__ == "__main__":
    main()
