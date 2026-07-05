"""LLM inference — Qwen2.5 via llama-cpp-python with function calling."""
import json
import re
from pathlib import Path


def find_model():
    """Find GGUF model in models/ directory. Prefer Qwen over Gemma."""
    models_dir = Path(__file__).parent.parent.parent / "models"
    if not models_dir.exists():
        return None
    # Prefer Qwen models
    for pattern in ["*qwen*3b*.gguf", "*qwen*7b*.gguf", "*qwen*.gguf"]:
        for f in sorted(models_dir.glob(pattern)):
            if f.stat().st_size > 100_000_000:
                return str(f)
    # Fallback to Gemma
    for pattern in ["*gemma*2b*.gguf", "*gemma*4b*.gguf", "*gemma*.gguf"]:
        for f in sorted(models_dir.glob(pattern)):
            if f.stat().st_size > 100_000_000:
                return str(f)
    # Any large GGUF
    for f in sorted(models_dir.glob("*.gguf")):
        if f.stat().st_size > 100_000_000:
            return str(f)
    return None


class LLM:
    def __init__(self, model_path: str = None, n_ctx: int = 4096, n_threads: int = 8):
        if model_path is None:
            model_path = find_model()
        if model_path is None:
            raise FileNotFoundError("No GGUF model found in models/")

        from llama_cpp import Llama
        self._llm = Llama(model_path=model_path, n_ctx=n_ctx, n_threads=n_threads, verbose=False)
        self.model_name = Path(model_path).stem

    def chat(self, messages: list[dict], max_tokens: int = 1024, temperature: float = 0.7,
             tools: list[dict] = None) -> dict:
        """Chat with optional tool definitions. Returns dict with content and tool_calls."""
        # Build messages
        processed = []
        system_text = ""
        for msg in messages:
            if msg["role"] == "system":
                system_text += msg["content"] + "\n"
            else:
                processed.append(msg)
        if system_text and processed:
            processed[0] = {"role": "user", "content": system_text + processed[0]["content"]}
        if not processed:
            processed = [{"role": "user", "content": ""}]

        # Build completion params
        params = {
            "messages": processed,
            "max_tokens": max_tokens,
            "temperature": temperature,
        }

        # Add tools if provided (Qwen2.5 supports this)
        if tools:
            params["tools"] = tools
            params["tool_choice"] = "auto"

        response = self._llm.create_chat_completion(**params)
        msg = response["choices"][0]["message"]

        result = {"content": msg.get("content", "")}

        # Parse tool calls if present
        if "tool_calls" in msg and msg["tool_calls"]:
            result["tool_calls"] = []
            for tc in msg["tool_calls"]:
                func = tc.get("function", {})
                args = func.get("arguments", "{}")
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except json.JSONDecodeError:
                        args = {}
                result["tool_calls"].append({
                    "name": func.get("name", ""),
                    "arguments": args,
                })

        return result

    def close(self):
        del self._llm
