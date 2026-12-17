from __future__ import annotations

import os
from dataclasses import dataclass

from crewai import LLM
from dotenv import load_dotenv

load_dotenv(override=False)


@dataclass(frozen=True)
class LlmSettings:
    provider: str
    model: str
    base_url: str | None
    api_key: str | None
    temperature: float


def _provider_from_model(model: str) -> str:
    value = (model or "").strip().lower()
    if value.startswith("openrouter/"):
        return "openrouter"
    if value.startswith("ollama/"):
        return "ollama"
    if value.startswith("groq/"):
        return "groq"
    if value.startswith("openai/"):
        return "openai"
    return "custom"


def _compose_model(provider: str, model_name: str) -> str:
    clean_provider = provider.strip().lower()
    clean_model = model_name.strip()
    if "/" in clean_model:
        return clean_model
    if clean_provider in {"openrouter", "ollama", "groq", "openai"}:
        return f"{clean_provider}/{clean_model}"
    return clean_model


def get_llm_settings() -> LlmSettings:
    legacy_model = os.getenv("MODEL", "").strip()
    provider = os.getenv("LLM_PROVIDER", "").strip().lower()

    if not provider and legacy_model:
        provider = _provider_from_model(legacy_model)
    if not provider:
        provider = "openrouter"

    model_name = os.getenv("LLM_MODEL", "").strip()
    if not model_name:
        if legacy_model:
            model_name = legacy_model
        elif provider == "openrouter":
            model_name = "google/gemini-2.5-flash-lite"
        elif provider == "ollama":
            model_name = "qwen2.5:3b"
        elif provider == "groq":
            model_name = "llama-3.1-8b-instant"
        else:
            model_name = "gpt-4o-mini"

    model = _compose_model(provider, model_name)

    base_url = os.getenv("LLM_BASE_URL", "").strip() or os.getenv("BASE_URL", "").strip() or None
    if provider == "openrouter" and not base_url:
        base_url = "https://openrouter.ai/api/v1"
    if provider == "ollama" and not base_url:
        base_url = "http://localhost:11434"

    api_key = os.getenv("LLM_API_KEY", "").strip() or None
    if provider == "openrouter" and not api_key:
        api_key = os.getenv("OPENROUTER_API_KEY", "").strip() or None
    if provider == "groq" and not api_key:
        api_key = os.getenv("GROQ_API_KEY", "").strip() or None
    if provider == "openai" and not api_key:
        api_key = os.getenv("OPENAI_API_KEY", "").strip() or None

    temperature = float(os.getenv("LLM_TEMPERATURE", "0"))

    return LlmSettings(
        provider=provider,
        model=model,
        base_url=base_url,
        api_key=api_key,
        temperature=temperature,
    )


def build_llm(model_override: str | None = None) -> LLM:
    cfg = get_llm_settings()

    llm_kwargs = {
        "model": model_override if model_override else cfg.model,
        "temperature": cfg.temperature,
    }

    if cfg.base_url:
        llm_kwargs["base_url"] = cfg.base_url
    if cfg.api_key:
        llm_kwargs["api_key"] = cfg.api_key

    print(f"[DEBUG LLM] model={llm_kwargs['model']} base_url={llm_kwargs.get('base_url')} api_key={'***' if llm_kwargs.get('api_key') else None}")
    return LLM(**llm_kwargs)
