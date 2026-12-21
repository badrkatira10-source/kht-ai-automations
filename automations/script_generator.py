#!/usr/bin/env python3
"""
script_generator.py - Generate video scripts and descriptions with AI.

Built for creators who run (semi-)automated channels: give it a list of topics
and it produces, for each one, a short-form video script, a title, a
description and hashtags, saved as Markdown files ready to review and publish.

Features
--------
* Works with the Anthropic Messages API using only the Python standard library
  (no pip install needed).
* ``--offline`` mode: builds a structured template without calling any API, so
  you can test the pipeline for free or use it as a writing skeleton.
* Reads topics from ``--topic`` (repeatable) or a text file (one per line).
* Retries on temporary API errors (rate limits / 5xx) with exponential backoff.

Usage
-----
    export ANTHROPIC_API_KEY="..."            # or put it in your shell / .env
    python automations/script_generator.py --topic "3 tips to save time with AI"
    python automations/script_generator.py --topics-file automations/examples/topics_sample.txt \
        --platform tiktok --lang es --tone "friendly and direct"
    python automations/script_generator.py --topic "Demo" --offline

Output
------
One ``.md`` file per topic inside ``--output-dir`` (default: ``output/``) plus an
``index.json`` summarising everything generated.

Important: always review AI-generated content before publishing it, and follow
the rules of each platform about AI/synthetic content disclosure.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, asdict
from pathlib import Path

API_URL = "https://api.anthropic.com/v1/messages"
API_VERSION = "2023-06-01"
DEFAULT_MODEL = "claude-sonnet-5-5"

# Target length of the spoken script (seconds) per platform.
PLATFORM_SECONDS = {"tiktok": 45, "shorts": 50, "reels": 40, "youtube": 480}


@dataclass
class GeneratedContent:
    """Everything produced for one topic."""

    topic: str
    platform: str
    lang: str
    title: str
    script: str
    description: str
    hashtags: list[str]
    source: str  # "ai" or "offline"


# --------------------------------------------------------------------------- #
# Prompt building
# --------------------------------------------------------------------------- #
def build_prompt(topic: str, platform: str, lang: str, tone: str) -> str:
    """Return the instruction sent to the model.

    We ask for strict JSON so the answer is easy and safe to parse.
    """
    seconds = PLATFORM_SECONDS.get(platform, 45)
    return f"""You are a senior scriptwriter for {platform} channels.

Write content about this topic: "{topic}"

Requirements:
- Language: {lang}
- Tone: {tone}
- Spoken script of about {seconds} seconds (roughly {seconds * 2.5:.0f} words).
- Structure: a hook in the first 3 seconds, the main value in short beats, and a clear call to action.
- Use only claims you are confident are true. Do not invent statistics, quotes or sources.
- Title: max 70 characters. Description: 2-3 sentences, SEO-friendly. 5-8 hashtags.

Reply with ONLY a JSON object, no markdown fences, with exactly these keys:
{{"title": str, "script": str, "description": str, "hashtags": [str]}}"""


# --------------------------------------------------------------------------- #
# AI call (stdlib only)
# --------------------------------------------------------------------------- #
def call_model(prompt: str, api_key: str, model: str, retries: int = 3) -> str:
    """Call the Messages API and return the text of the first content block."""
    body = json.dumps(
        {
            "model": model,
            "max_tokens": 1500,
            "messages": [{"role": "user", "content": prompt}],
        }
    ).encode("utf-8")
    headers = {
        "content-type": "application/json",
        "x-api-key": api_key,
        "anthropic-version": API_VERSION,
    }

    for attempt in range(1, retries + 1):
        request = urllib.request.Request(API_URL, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                data = json.loads(response.read().decode("utf-8"))
            return data["content"][0]["text"]
        except urllib.error.HTTPError as err:
            # 429 = rate limit, 5xx = temporary server problem -> worth retrying.
            retryable = err.code == 429 or err.code >= 500
            if retryable and attempt < retries:
                wait = 2**attempt
                print(f"  API error {err.code}, retrying in {wait}s...", file=sys.stderr)
                time.sleep(wait)
                continue
            detail = err.read().decode("utf-8", errors="replace")[:300]
            raise RuntimeError(f"API request failed ({err.code}): {detail}") from err
        except urllib.error.URLError as err:
            if attempt < retries:
                time.sleep(2**attempt)
                continue
            raise RuntimeError(f"Network error: {err.reason}") from err
    raise RuntimeError("Unreachable: retries exhausted")


def parse_json_answer(text: str) -> dict:
    """Parse the model answer, tolerating accidental ```json fences."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned)
    data = json.loads(cleaned)
    for key in ("title", "script", "description", "hashtags"):
        if key not in data:
            raise ValueError(f"Model answer is missing the '{key}' field")
    return data


# --------------------------------------------------------------------------- #
# Offline fallback
# --------------------------------------------------------------------------- #
def offline_content(topic: str, platform: str, lang: str) -> GeneratedContent:
    """Build a fill-in-the-blanks skeleton without calling any API."""
    slug_tag = re.sub(r"[^a-z0-9]", "", topic.lower())[:20] or "topic"
    script = (
        f"[HOOK - 3s] A surprising question or claim about: {topic}\n\n"
        "[POINT 1] Explain the main idea in one sentence.\n"
        "[POINT 2] Give a concrete example.\n"
        "[POINT 3] Give a quick, actionable tip.\n\n"
        "[CALL TO ACTION] Ask viewers to follow, comment or visit the link."
    )
    return GeneratedContent(
        topic=topic,
        platform=platform,
        lang=lang,
        title=topic[:70],
        script=script,
        description=f"Everything you need to know about {topic}. Replace this text with your own description.",
        hashtags=[f"#{slug_tag}", "#ai", "#tips"],
        source="offline",
    )


# --------------------------------------------------------------------------- #
# Orchestration
# --------------------------------------------------------------------------- #
def generate(topic: str, args: argparse.Namespace, api_key: str | None) -> GeneratedContent:
    """Generate content for a single topic (AI, or offline when no key)."""
    if args.offline or not api_key:
        return offline_content(topic, args.platform, args.lang)

    prompt = build_prompt(topic, args.platform, args.lang, args.tone)
    answer = parse_json_answer(call_model(prompt, api_key, args.model))
    tags = [t if t.startswith("#") else f"#{t}" for t in answer["hashtags"]]
    return GeneratedContent(
        topic=topic,
        platform=args.platform,
        lang=args.lang,
        title=str(answer["title"])[:100],
        script=str(answer["script"]),
        description=str(answer["description"]),
        hashtags=tags,
        source="ai",
    )


def to_markdown(item: GeneratedContent) -> str:
    """Render one result as a Markdown document."""
    return (
        f"# {item.title}\n\n"
        f"*Topic:* {item.topic} · *Platform:* {item.platform} · *Language:* {item.lang} · *Source:* {item.source}\n\n"
        f"## Script\n\n{item.script}\n\n"
        f"## Description\n\n{item.description}\n\n"
        f"## Hashtags\n\n{' '.join(item.hashtags)}\n"
    )


def slugify(text: str) -> str:
    """File-system friendly name."""
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", text.lower()).strip("-")
    return slug[:60] or "item"


def load_topics(args: argparse.Namespace) -> list[str]:
    """Collect topics from --topic and --topics-file (ignores blanks and # comments)."""
    topics = list(args.topic or [])
    if args.topics_file:
        for line in Path(args.topics_file).read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                topics.append(line)
    return topics


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate video scripts and descriptions with AI.")
    parser.add_argument("--topic", action="append", help="Topic (can be repeated)")
    parser.add_argument("--topics-file", help="Text file with one topic per line")
    parser.add_argument("--platform", choices=sorted(PLATFORM_SECONDS), default="tiktok")
    parser.add_argument("--lang", default="en", help="Output language, e.g. en, es, ca")
    parser.add_argument("--tone", default="clear, energetic and friendly")
    parser.add_argument("--model", default=os.environ.get("AI_MODEL", DEFAULT_MODEL))
    parser.add_argument("--output-dir", default="output")
    parser.add_argument("--offline", action="store_true", help="Do not call any API; build a template")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    topics = load_topics(args)
    if not topics:
        print("Nothing to do: pass --topic or --topics-file.", file=sys.stderr)
        return 1

    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not args.offline and not api_key:
        print("ANTHROPIC_API_KEY not set -> running in offline template mode.", file=sys.stderr)

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    results: list[GeneratedContent] = []
    for number, topic in enumerate(topics, start=1):
        print(f"[{number}/{len(topics)}] {topic}")
        try:
            item = generate(topic, args, api_key)
        except (RuntimeError, ValueError, json.JSONDecodeError) as err:
            # One bad topic must not stop the whole batch.
            print(f"  skipped: {err}", file=sys.stderr)
            continue
        (out_dir / f"{number:02d}-{slugify(topic)}.md").write_text(to_markdown(item), encoding="utf-8")
        results.append(item)

    (out_dir / "index.json").write_text(
        json.dumps([asdict(r) for r in results], ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Done: {len(results)}/{len(topics)} generated in {out_dir}/")
    return 0 if results else 1


if __name__ == "__main__":
    sys.exit(main())
