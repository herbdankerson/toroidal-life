#!/usr/bin/env python3
"""
narrate_article.py - Pre-render static .m4a audio narration for any toroidal.life Markdown article
using Google Gemini 3.8 Flash TTS (with automatic Flash-Lite fallback) and ffmpeg.

Usage:
  python3 narrate_article.py posts/2027-01-01-wtc-911-engineering-physics-audit.md \
      --voice Kore --out assets/audio/wtc-911-engineering-physics-audit.m4a
"""

import argparse
import base64
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import wave

MODELS = ["gemini-3.8-flash-tts", "gemini-3.8-flash-lite-tts"]
STYLE_PREFIX = (
    "Read the following investigative engineering article aloud in a calm, crisp "
    "documentary narration tone at a steady moderate pace with clear diction. "
    "Do not add any intro or outro commentary; read only the provided text:\n\n"
)


def load_api_key() -> str:
    if os.environ.get("GEMINI_API_KEY"):
        return os.environ["GEMINI_API_KEY"].strip()
    for path in [
        pathlib.Path("/home/george/toroidal/.env"),
        pathlib.Path("/home/george-siha/zeroeffortbooks-backend/.env"),
    ]:
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line and not line.startswith("#") and line.startswith("GEMINI_API_KEY="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("GEMINI_API_KEY not found in environment or .env files.")


def clean_markdown_for_tts(md_text: str) -> tuple[str, list[str]]:
    """Strip frontmatter, images, captions, markdown tables, and download links into clean spoken prose."""
    title = ""
    if md_text.startswith("---"):
        parts = md_text.split("---", 2)
        if len(parts) == 3:
            fm, body = parts[1], parts[2]
            m = re.search(r'^title:\s*"?([^"\n]+)"?', fm, re.M)
            if m:
                title = m.group(1).strip()
        else:
            body = md_text
    else:
        body = md_text

    # Stop before bottom downloads/sources registry or More from Toroidal.life
    body = re.split(r"^##\s+(?:Primary sources|More from Toroidal)", body, maxsplit=1, flags=re.M)[0]

    out_lines: list[str] = []
    if title:
        out_lines.append(f"{title}. By George Siha, toroidal dot life.")

    in_table = False
    for raw_line in body.splitlines():
        line = raw_line.strip()
        if not line:
            in_table = False
            out_lines.append("")
            continue
        # Skip Markdown images and italicized photo credit lines right under them
        if line.startswith("![") or (line.startswith("*") and ("Credit:" in line or "Source:" in line or "Figure" in line or "NIST" in line or "FEMA" in line) and line.endswith("*")):
            continue
        # Skip Markdown tables (scorecard table is summarized in prose)
        if line.startswith("|"):
            if not in_table:
                in_table = True
            continue
        in_table = False
        # Skip headings for the scorecard table itself
        if re.match(r"^##\s+Complete scorecard", line, re.I):
            continue
        # Clean headings into natural spoken transitions
        m_h = re.match(r"^#{1,4}\s+(.*)$", line)
        if m_h:
            heading = m_h.group(1).strip()
            out_lines.append(f"\n{heading}.")
            continue
        # Strip bullet prefixes
        line = re.sub(r"^[-*]\s+", "", line)
        line = re.sub(r"^\d+\.\s+", "", line)
        # Convert Markdown links [text](url) -> text
        line = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", line)
        # Remove bold/italic/code markers
        line = line.replace("**", "").replace("__", "").replace("`", "")
        line = re.sub(r"(?<!\w)\*([^*]+)\*(?!\w)", r"\1", line)
        # Spoken unit & symbol normalizations
        replacements = [
            ("9/11", "September eleventh"),
            ("WTC 1/2", "World Trade Center One and Two"),
            ("WTC 1", "World Trade Center One"),
            ("WTC 2", "World Trade Center Two"),
            ("WTC 7", "World Trade Center Seven"),
            ("m/s²", "meters per second squared"),
            ("m²/s", "square meters per second"),
            ("kg/m³", "kilograms per cubic meter"),
            ("°C", " degrees Celsius"),
            ("°F", " degrees Fahrenheit"),
            ("GJ", "gigajoules"),
            ("CaSO₄", "calcium sulfate"),
            ("10⁻⁵", "ten to the minus five"),
            ("½", "one half"),
            ("×", " times "),
            ("√", "square root of "),
            ("≈", "approximately "),
            ("~", "about "),
            ("§", "Section "),
        ]
        for old, new in replacements:
            line = line.replace(old, new)
        line = re.sub(r"(\d+(?:\.\d+)?)x\b", r"\1 times", line)
        line = re.sub(r"\s{2,}", " ", line).strip()
        if line:
            out_lines.append(line)

    # Group into clean paragraphs
    paras: list[str] = []
    buf: list[str] = []
    for l in out_lines:
        if not l:
            if buf:
                paras.append(" ".join(buf))
                buf = []
        else:
            buf.append(l)
    if buf:
        paras.append(" ".join(buf))
    return title, paras


def chunk_paragraphs(paras: list[str], max_chars: int = 2400) -> list[str]:
    chunks: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for p in paras:
        if cur and cur_len + len(p) + 2 > max_chars:
            chunks.append("\n\n".join(cur))
            cur = [p]
            cur_len = len(p)
        else:
            cur.append(p)
            cur_len += len(p) + 2
    if cur:
        chunks.append("\n\n".join(cur))
    return chunks


def synthesize_chunk(api_key: str, text: str, voice: str) -> bytes:
    payload = {
        "contents": [{"parts": [{"text": STYLE_PREFIX + text}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": voice}
                }
            },
        },
    }
    data_bytes = json.dumps(payload).encode("utf-8")

    last_err = None
    for attempt in range(4):
        for model in MODELS:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
            req = urllib.request.Request(
                url,
                data=data_bytes,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=180) as resp:
                    res = json.loads(resp.read().decode("utf-8"))
                parts = res["candidates"][0]["content"]["parts"]
                for part in parts:
                    inline = part.get("inlineData") or part.get("inline_data")
                    if inline and inline.get("data"):
                        return base64.b64decode(inline["data"])
                raise RuntimeError(f"No audio inlineData returned from {model}")
            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8", errors="ignore")[:300]
                last_err = f"{model} HTTP {e.code}: {err_body}"
                if e.code in (429, 500, 503):
                    print(f"  [retry] {last_err}", flush=True)
                    time.sleep(3 * (attempt + 1))
                    continue
                raise RuntimeError(last_err)
            except Exception as e:
                last_err = f"{model}: {e}"
                print(f"  [retry] {last_err}", flush=True)
                time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"Failed after retries: {last_err}")


def pcm_to_wav(pcm_bytes: bytes, wav_path: pathlib.Path, rate: int = 24000) -> None:
    # If API already returned RIFF WAV header, write directly; otherwise wrap L16 mono PCM
    if pcm_bytes[:4] == b"RIFF":
        wav_path.write_bytes(pcm_bytes)
        return
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(rate)
        wf.writeframes(pcm_bytes)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("markdown_file", help="Path to Markdown post")
    ap.add_argument("--voice", default="Kore", help="Gemini TTS prebuilt voice (default: Kore)")
    ap.add_argument("--out", required=True, help="Output .m4a file path")
    ap.add_argument("--max-chars", type=int, default=2200)
    ap.add_argument("--test", action="store_true", help="Only render first chunk to verify")
    args = ap.parse_args()

    api_key = load_api_key()
    md_path = pathlib.Path(args.markdown_file)
    title, paras = clean_markdown_for_tts(md_path.read_text(encoding="utf-8"))
    chunks = chunk_paragraphs(paras, max_chars=args.max_chars)
    if args.test:
        chunks = chunks[:1]

    print(f"Article: {title}", flush=True)
    print(f"Voice: {args.voice} | Chunks: {len(chunks)}", flush=True)

    out_path = pathlib.Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="toroidal_tts_") as tmpdir:
        tmp = pathlib.Path(tmpdir)
        concat_list = tmp / "concat.txt"
        silence_wav = tmp / "silence.wav"
        # Create 0.45s silence wav (24kHz mono L16)
        pcm_to_wav(b"\x00\x00" * int(24000 * 0.45), silence_wav)

        wav_entries: list[str] = []
        for idx, chunk in enumerate(chunks, 1):
            t0 = time.time()
            print(f"[{idx}/{len(chunks)}] Synthesizing {len(chunk)} chars...", flush=True)
            pcm = synthesize_chunk(api_key, chunk, args.voice)
            wpath = tmp / f"chunk_{idx:03d}.wav"
            pcm_to_wav(pcm, wpath)
            dt = time.time() - t0
            print(f"  -> {wpath.stat().st_size // 1024} KB in {dt:.1f}s", flush=True)
            wav_entries.append(f"file '{wpath}'")
            if idx < len(chunks):
                wav_entries.append(f"file '{silence_wav}'")
            # Gentle pacing for free-tier RPM
            if idx < len(chunks):
                time.sleep(2.5)

        concat_list.write_text("\n".join(wav_entries) + "\n", encoding="utf-8")
        cmd = [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0",
            "-i", str(concat_list),
            "-c:a", "aac", "-b:a", "64k", "-ac", "1", "-ar", "24000",
            "-movflags", "+faststart",
            str(out_path),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    # Probe final duration
    dur = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out_path)],
        text=True,
    ).strip()
    mins = float(dur) / 60.0
    size_mb = out_path.stat().st_size / (1024 * 1024)
    print(f"DONE: {out_path} ({mins:.1f} min, {size_mb:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
