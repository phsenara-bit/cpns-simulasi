#!/usr/bin/env python3
"""Bangun simulasi-full.html dari _src/*.json (Listening 50, Structure 40, Reading 50).

Jalankan: python3 build_full.py
"""
import json
import os
import random
import re

OUT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(OUT, "_src")


def load(name):
    with open(os.path.join(SRC, name), encoding="utf-8") as f:
        return json.load(f)


def tidy(text):
    """Rapikan spasi ganda hasil generate supaya enak dibaca di blok passage."""
    return re.sub(r"[ \t]{2,}", " ", text).strip()


def shuffle_key(items, seed):
    """Acak urutan pilihan (A-D) supaya kunci jawaban tidak menumpuk di satu huruf.
    Hanya untuk soal yang pilihannya tidak punya makna posisi (reading, structure completion)."""
    rnd = random.Random(seed)
    for it in items:
        order = list(range(len(it["o"])))
        rnd.shuffle(order)
        it["o"] = [it["o"][i] for i in order]
        it["a"] = order.index(it["a"])
    return items


def norm_structure(items):
    """Normalisasi dua gaya penulisan: '{{...}}' atau '<u>...</u>' sebagai bagian bergaris."""
    out = []
    for it in items:
        text = it.get("sentence") or it.get("q") or ""
        parts = re.split(r"\{\{(.+?)\}\}|</?u>", text) if ("{{" in text or "<u>" in text) else None
        opts, rendered, spans = [], "", 0
        if parts:
            open_tag = False
            buf = []
            for chunk in parts:
                if chunk is None:
                    continue
                if chunk in ("<u>",):
                    open_tag = True
                    continue
                if chunk in ("</u>",):
                    open_tag = False
                    continue
                # re.split with alternation returns groups only for the first pattern
                buf.append(chunk)
            # ulang parsing manual: ambil isi {{...}} atau <u>...</u> berurutan
            opts, rendered, spans = [], "", 0
            pos = 0
            for m in re.finditer(r"\{\{(.+?)\}\}|<u>(.*?)</u>", text):
                rendered += text[pos:m.start()]
                label = "ABCD"[spans]
                body = m.group(1) if m.group(1) is not None else m.group(2)
                opts.append(body)
                rendered += '<span class="ul" data-p="%s">%s</span>' % (label, body)
                spans += 1
                pos = m.end()
            rendered += text[pos:]
        out.append({
            "n": it["n"],
            "type": it.get("type", "completion"),
            "stem": rendered or text,
            "o": it.get("o") or opts,
            "a": it["a"],
            "e": it.get("e", ""),
        })
    return out


def main():
    _lf = os.path.join(SRC, "listening_final.json")
    listening = load("listening_final.json" if os.path.exists(_lf) else "listening.json")["groups"]
    structure = norm_structure(load("structure.json"))
    reading = load("reading.json")["passages"]
    timings = load("timings.json")

    # Section 2 & 3 tidak memakai audio, jadi urutan pilihan boleh diacak
    # supaya kunci jawaban tidak menumpuk di huruf yang sama.
    shuffle_key([it for it in structure if it["type"] == "completion"], 4242)
    for i, p in enumerate(reading):
        p["text"] = tidy(p["text"])
        shuffle_key(p["questions"], 1000 + i)

    listen_flat = []
    for g in listening:
        for q in g["questions"]:
            listen_flat.append({"n": q["n"], "q": q["q"], "o": q["o"], "a": q["a"], "e": q["e"],
                                "part": g["part"],
                                "transcript": " ".join(
                                    ("Narrator: " if s == "N" else "") + t for s, t in g["lines"])})

    data = {
        "listening": listen_flat,
        "structure": structure,
        "reading": [{"id": p.get("id") or ("P%d" % (i + 1)), "title": p.get("title", ""),
                     "text": p["text"], "questions": p["questions"]}
                    for i, p in enumerate(reading)],
        "timings": timings,
    }

    total_q = len(listen_flat) + len(structure) + sum(len(p["questions"]) for p in data["reading"])
    assert total_q == 140, total_q

    tpl = open(os.path.join(OUT, "_src", "template_full.html"), encoding="utf-8").read()
    html = tpl.replace("/*__DATA__*/", json.dumps(data, ensure_ascii=False))
    path = os.path.join(OUT, "simulasi-full.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)
    print("OK:", path, len(html), "chars,", total_q, "soal")


if __name__ == "__main__":
    main()
