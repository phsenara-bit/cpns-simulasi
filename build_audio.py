#!/usr/bin/env python3
"""Bangun ulang listening-full.ogg dengan suara US English (dua speaker + narator).

Gaya TOEFL: setelah tiap percakapan, narator membacakan pertanyaan + pilihan A-D,
lalu ada jeda 11 detik untuk menjawab.

Jalankan: python3 build_audio.py
"""
import os
import subprocess
import sys

OUT = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(OUT, "_audio_build")
NARRATOR = "en-US-ChristopherNeural"
MALE = "en-US-GuyNeural"
FEMALE = "en-US-JennyNeural"

# (speaker, text). speaker: "N" narator, "M" pria, "W" wanita
GROUPS = [
    {
        "lines": [
            ("M", "Have the sales figures come in yet?"),
            ("W", "I'm still waiting for them. They should be here by noon."),
        ],
        "questions": [
            (1, "What is the woman waiting for?",
             ["The sales figures.", "The manager's approval.", "A phone call.",
              "The report to be printed."]),
        ],
    },
    {
        "lines": [
            ("W", "The printer on this floor is out of toner again."),
            ("M", "I'll order some this afternoon."),
        ],
        "questions": [
            (2, "What will the man probably do?",
             ["Order toner.", "Fix the printer himself.",
              "Call the supplier to complain.", "Borrow toner from another floor."]),
        ],
    },
    {
        "lines": [
            ("M", "Should we take a taxi to the airport?"),
            ("W", "At this hour? The train is much faster."),
        ],
        "questions": [
            (3, "What does the woman suggest?",
             ["Taking a taxi.", "Leaving later to avoid traffic.", "Taking the train.",
              "Driving to the airport."]),
        ],
    },
    {
        "lines": [
            ("W", "Have you heard? Daniel was promoted to head of the finance department."),
            ("M", "News travels fast, doesn't it?"),
        ],
        "questions": [
            (4, "What does the man imply?",
             ["He does not believe her.", "He is surprised she heard so quickly.",
              "He was promoted by her department.", "He has not been promoted."]),
        ],
    },
    {
        "lines": [
            ("M", "I can't log in to the portal. It keeps saying my password is wrong."),
            ("W", "Try logging out and then logging back in."),
        ],
        "questions": [
            (5, "What does the woman advise the man to do?",
             ["Restart his computer.", "Log out and log back in.",
              "Contact the IT department.", "Change his password."]),
        ],
    },
    {
        "lines": [
            ("W", "This room is too small for twelve people."),
            ("M", "We could use the conference room on the third floor."),
        ],
        "questions": [
            (6, "What does the man suggest?",
             ["Booking a larger room.", "Using the conference room on the third floor.",
              "Postponing the meeting.", "Reducing the number of attendees."]),
        ],
    },
    {
        "lines": [
            ("M", "Has the client approved the budget?"),
            ("W", "Not yet. She wants to review it again."),
        ],
        "questions": [
            (7, "What does the woman say about the budget?",
             ["It has been approved.", "It has been rejected.",
              "The client wants to review it again.", "The client has not received it yet."]),
        ],
    },
    {
        "lines": [
            ("W", "Are you coming to the office party tonight?"),
            ("M", "I'd rather finish this report first."),
        ],
        "questions": [
            (8, "What does the man mean?",
             ["He will attend the party.", "He prefers to finish his work first.",
              "He does not like parties.", "He has already finished the report."]),
        ],
    },
    {
        "lines": [
            ("M", "I'm worried about the vendor evaluation. Two vendors didn't submit their price lists."),
            ("W", "That's a problem. We can't compare all the offers."),
            ("M", "Right. My suggestion is that we extend the deadline by a week, instead of choosing based on incomplete data."),
            ("W", "All right. Let's email the committee today, so they know before Friday's meeting."),
        ],
        "questions": [
            (9, "What is the man's problem?",
             ["Two vendors did not send their price lists.", "Sarah missed the meeting.",
              "The report was rejected by the committee.", "The deadline is today."]),
            (10, "What does the man suggest?",
             ["Choosing the cheapest vendor.", "Extending the deadline by a week.",
              "Cancelling the evaluation.", "Calling the vendors a third time."]),
            (11, "What will they probably do next?",
             ["Email the committee today.", "Meet the vendors.",
              "Postpone the meeting to Monday.", "Rewrite the report."]),
        ],
    },
    {
        "lines": [
            ("N", "Before we finish, a note on backups. A single daily backup is better than nothing, but it has one serious weakness. If a system fails in the afternoon, an entire day of work may be lost. For that reason, we recommend that departments combine a nightly full backup with incremental backups every four hours, and test the recovery procedure at least twice a year. Testing matters as much as the backup itself, because a backup that cannot be restored is not a backup."),
        ],
        "questions": [
            (12, "What is the main weakness of a single daily backup?",
             ["It is too expensive.", "Work done after the backup may be lost.",
              "It requires extra staff.", "It slows down the system."]),
            (13, "What does the speaker recommend?",
             ["Backing up once a week.", "Daily full backups only.",
              "A nightly full backup with incremental backups every four hours, and testing recovery.",
              "Storing backups offsite only."]),
        ],
    },
]

VOICE = {"N": NARRATOR, "M": MALE, "W": FEMALE}
PAUSE_AFTER_QUESTION = 11  # detik
PAUSE_BETWEEN = 0.6


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"GAGAL: {' '.join(cmd)}\n{r.stderr[-800:]}")


def tts(text, voice, path_mp3):
    run(["edge-tts", "--voice", voice, "--rate=-4%", "--text", text,
         "--write-media", path_mp3, "--no-progress"])


def main():
    os.makedirs(WORK, exist_ok=True)
    parts = []
    idx = 0

    def add_silence(seconds):
        nonlocal idx
        p = os.path.join(WORK, f"p{idx:03d}.wav")
        idx += 1
        run(["ffmpeg", "-y", "-f", "lavfi", "-i",
             f"anullsrc=r=24000:cl=mono", "-t", str(seconds), "-c:a", "pcm_s16le", p])
        parts.append(p)

    def add_speech(text, voice):
        nonlocal idx
        mp3 = os.path.join(WORK, f"p{idx:03d}.mp3")
        wav = os.path.join(WORK, f"p{idx:03d}.wav")
        idx += 1
        tts(text, voice, mp3)
        run(["ffmpeg", "-y", "-i", mp3, "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", wav])
        parts.append(wav)

    add_speech("Section One. Listening Comprehension.", NARRATOR)
    add_silence(1.0)

    for gi, group in enumerate(GROUPS, start=1):
        for speaker, text in group["lines"]:
            add_speech(text, VOICE[speaker])
            add_silence(0.45)
        add_silence(1.0)
        for (num, qtext, options) in group["questions"]:
            spoken = f"Question {num}. {qtext} " + " ".join(
                f"{'ABCD'[i]}. {opt}" for i, opt in enumerate(options))
            add_speech(spoken, NARRATOR)
            add_silence(PAUSE_AFTER_QUESTION)
        add_silence(PAUSE_BETWEEN)

    add_speech("This is the end of Listening Comprehension.", NARRATOR)

    listfile = os.path.join(WORK, "list.txt")
    with open(listfile, "w") as f:
        for p in parts:
            f.write(f"file '{p}'\n")

    final = os.path.join(OUT, "listening-full.ogg")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", listfile,
         "-c:a", "libopus", "-b:a", "36k", "-ar", "48000", "-ac", "1", final])
    print("OK:", final, os.path.getsize(final), "bytes")


if __name__ == "__main__":
    main()
