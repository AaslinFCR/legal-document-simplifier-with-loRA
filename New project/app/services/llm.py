from __future__ import annotations

import os
from functools import lru_cache


class LLMService:
    def __init__(self) -> None:
        self.mode = "local-retrieval"
        self.generator = None
        self.tokenizer = None
        self.model = None
        self._load_optional_lora()

    def _load_optional_lora(self) -> None:
        base_model = os.getenv("LORA_BASE_MODEL")
        adapter_path = os.getenv("LORA_ADAPTER_PATH")
        if not base_model or not adapter_path:
            return

        try:
            from peft import PeftModel
            from transformers import AutoModelForCausalLM, AutoTokenizer, pipeline
            import torch

            self.tokenizer = AutoTokenizer.from_pretrained(base_model)
            base = AutoModelForCausalLM.from_pretrained(
                base_model,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                device_map="auto" if torch.cuda.is_available() else None,
            )
            self.model = PeftModel.from_pretrained(base, adapter_path)
            self.generator = pipeline(
                "text-generation",
                model=self.model,
                tokenizer=self.tokenizer,
                max_new_tokens=256,
                do_sample=False,
            )
            self.mode = "lora-llm"
        except Exception:
            self.mode = "local-retrieval"
            self.generator = None

    def answer(self, question: str, context: str) -> str | None:
        if not self.generator:
            return None

        prompt = (
            "You are an Indian family-law document assistant. "
            "Answer in plain language, use only the context, and include a legal-information disclaimer.\n\n"
            f"Context:\n{context}\n\nQuestion: {question}\nAnswer:"
        )
        result = self.generator(prompt)[0]["generated_text"]
        return result.split("Answer:", 1)[-1].strip()


@lru_cache(maxsize=1)
def get_llm_service() -> LLMService:
    return LLMService()
