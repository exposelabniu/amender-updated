"""Shared helper: call the `claude` CLI and capture token usage.

The AMENDER orchestrator (M3 correct_poc, M4 generate_module, M5 correct_module) routes every
LLM call through `query_claude()` so that input/output token counts are captured per call and
can be logged per CVE per stage into logs/training/amender.jsonl.

`claude -p --output-format json` returns a JSON envelope:
  {"type":"result","result":"<text>","usage":{"input_tokens":N,"output_tokens":M,
   "cache_read_input_tokens":K,...},"total_cost_usd":F,"duration_ms":D, ...}
We parse `result` + `usage`. If the CLI ever emits plain text instead of JSON, we degrade
gracefully (return the raw text with usage=None) rather than failing the pipeline.
"""
from __future__ import annotations

import json
import shutil
import subprocess


def query_claude(prompt: str, system: str | None = None,
                 model: str = "claude-opus-4-5", timeout: int = 180):
    """Run the claude CLI; return (text, usage_dict_or_None).

    usage_dict keys: input_tokens, output_tokens, cache_read_input_tokens, cost_usd, model,
    duration_ms. Raises RuntimeError on CLI absence / non-zero exit (callers already catch this).
    """
    if not shutil.which("claude"):
        raise RuntimeError("`claude` CLI not found in PATH")

    cmd = ["claude", "--model", model, "--output-format", "json"]
    if system:
        cmd += ["--system-prompt", system]
    cmd += ["-p", prompt]

    result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if result.returncode != 0:
        raise RuntimeError(
            f"`claude` CLI exited with code {result.returncode}. "
            f"stderr: {result.stderr.strip()[:300]}"
        )

    out = result.stdout.strip()
    return parse_envelope(out, model)


def parse_envelope(stdout: str, model: str = "claude-opus-4-5"):
    """Parse a claude --output-format json envelope. Returns (text, usage|None)."""
    try:
        obj = json.loads(stdout)
        if not isinstance(obj, dict):
            raise ValueError("not an object")
    except (json.JSONDecodeError, ValueError):
        return stdout, None  # CLI gave plain text; usage not recordable

    text = obj.get("result", stdout)
    u = obj.get("usage") or {}
    usage = {
        "input_tokens": u.get("input_tokens"),
        "output_tokens": u.get("output_tokens"),
        "cache_read_input_tokens": u.get("cache_read_input_tokens"),
        "cost_usd": obj.get("total_cost_usd"),
        "model": model,
        "duration_ms": obj.get("duration_ms"),
    }
    return text, usage


def usage_fields(usage) -> dict:
    """Flatten a usage dict into log-entry kwargs (input_tokens/output_tokens/llm_model/
    llm_cost_usd). When usage is None (e.g. plain-text CLI output), the token fields are
    explicitly None so the record is marked not-recorded rather than fabricated."""
    u = usage or {}
    return {
        "input_tokens": u.get("input_tokens"),
        "output_tokens": u.get("output_tokens"),
        "cache_read_input_tokens": u.get("cache_read_input_tokens"),
        "llm_model": u.get("model"),
        "llm_cost_usd": u.get("cost_usd"),
    }
