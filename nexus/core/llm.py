"""LLM inference — Gemma 2B via llama-cpp-python."""
from pathlib import Path


def find_model():
    """Find GGUF model in models/ directory."""
    models_dir = Path(__file__).parent.parent.parent / "models"
    if not models_dir.exists():
        return None
    for pattern in ["*gemma*2b*.gguf", "*gemma*4b*.gguf", "*gemma*.gguf"]:
        for f in sorted(models_dir.glob(pattern)):
            if f.stat().st_size > 100_000_000:
                return str(f)
    for f in sorted(models_dir.glob("*.gguf")):
        if f.stat().st_size > 100_000_000:
            return str(f)
    return None


class LLM:
    def __init__(self, model_path: str = None, n_ctx: int = 2048, n_threads: int = 8):
        if model_path is None:
            model_path = find_model()
        if model_path is None:
            raise FileNotFoundError("No GGUF model found in models/")

        from llama_cpp import Llama
        self._llm = Llama(model_path=model_path, n_ctx=n_ctx, n_threads=n_threads, verbose=False)
        self.model_name = Path(model_path).stem

    def chat(self, messages: list[dict], max_tokens: int = 512, temperature: float = 0.7) -> str:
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

        response = self._llm.create_chat_completion(
            messages=processed, max_tokens=max_tokens, temperature=temperature
        )
        return response["choices"][0]["message"]["content"]

    def close(self):
        del self._llm
