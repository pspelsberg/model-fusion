"""
Unified API Dispatcher (CloudAPIRouter)
Handles OpenRouter and Native Provider HTTP API dispatch for Gemini, Anthropic, OpenAI, Mistral, Moonshot.
"""

import os
import json
import time
import urllib.request
import urllib.error
from typing import List, Dict, Any, Optional

NATIVE_ENDPOINTS = {
    "openai": "https://api.openai.com/v1/chat/completions",
    "mistral": "https://api.mistral.ai/v1/chat/completions",
    "moonshot": "https://api.moonshot.cn/v1/chat/completions",
    "anthropic": "https://api.anthropic.com/v1/messages"
}

class CloudAPIRouter:
    def __init__(self, timeout: int = 120):
        self.timeout = timeout

    def completion(
        self,
        provider_route: str,
        provider_name: str,
        model_id: str,
        api_key_env: str,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096
    ) -> str:
        """
        Dispatches chat completion request to Cloud API provider and returns text response.
        """
        api_key = os.environ.get(api_key_env, "").strip()
        if not api_key:
            raise ValueError(
                f"Missing API key! Environment variable '{api_key_env}' is not set. "
                f"Please set export {api_key_env}='your-key' or re-run setup."
            )

        if provider_route == "openrouter":
            return self._call_openrouter(api_key, model_id, messages, system_prompt, temperature, max_tokens)
        elif provider_route == "runpod" or provider_name == "runpod":
            return self._call_runpod(api_key, model_id, messages, system_prompt, temperature, max_tokens)
        elif provider_route in ["genesis_cloud", "genesis", "nebius", "scaleway"] or provider_name in ["genesis_cloud", "genesis", "nebius", "scaleway"]:
            return self._call_eu_provider(provider_name or provider_route, api_key, model_id, messages, system_prompt, temperature, max_tokens)
        elif provider_route == "native":
            m_lower = model_id.lower()
            if "gemini" in m_lower or provider_name == "gemini":
                return self._call_gemini_native(api_key, model_id, messages, system_prompt, temperature, max_tokens)
            elif "claude" in m_lower or "fable" in m_lower or provider_name == "anthropic":
                return self._call_anthropic_native(api_key, model_id, messages, system_prompt, temperature, max_tokens)
            elif "mistral" in m_lower or "devstral" in m_lower or "codestral" in m_lower or provider_name == "mistral":
                endpoint = NATIVE_ENDPOINTS.get("mistral", "https://api.mistral.ai/v1/chat/completions")
                return self._call_openai_compatible(endpoint, api_key, model_id, messages, system_prompt, temperature, max_tokens)
            elif "gpt" in m_lower or "sol" in m_lower or "terra" in m_lower or "luna" in m_lower or provider_name == "openai":
                endpoint = NATIVE_ENDPOINTS.get("openai", "https://api.openai.com/v1/chat/completions")
                return self._call_openai_compatible(endpoint, api_key, model_id, messages, system_prompt, temperature, max_tokens)
            elif provider_name in NATIVE_ENDPOINTS:
                endpoint = NATIVE_ENDPOINTS[provider_name]
                return self._call_openai_compatible(endpoint, api_key, model_id, messages, system_prompt, temperature, max_tokens)
            else:
                endpoint = NATIVE_ENDPOINTS.get("openai", "https://api.openai.com/v1/chat/completions")
                return self._call_openai_compatible(endpoint, api_key, model_id, messages, system_prompt, temperature, max_tokens)
        else:
            raise ValueError(f"Unknown provider route: {provider_route}")

    def _call_runpod(
        self, api_key: str, model_id: str, messages: List[Dict[str, str]],
        system_prompt: Optional[str], temperature: float, max_tokens: int
    ) -> str:
        base_url = os.environ.get("RUNPOD_BASE_URL", "").strip()
        if base_url:
            base_url = base_url.rstrip("/")
            if base_url.endswith("/chat/completions"):
                url = base_url
            elif base_url.endswith("/v1") or base_url.endswith("/openai"):
                url = f"{base_url}/chat/completions"
            else:
                url = f"{base_url}/chat/completions"
        elif model_id.startswith("http://") or model_id.startswith("https://"):
            url = model_id
            if not url.endswith("/chat/completions"):
                url = f"{url.rstrip('/')}/chat/completions"
        else:
            clean_id = model_id.replace("runpod/", "")
            if clean_id.startswith("v2/"):
                url = f"https://api.runpod.ai/{clean_id}/openai/v1/chat/completions"
            elif clean_id and not clean_id.startswith("v1") and "/" not in clean_id:
                # If clean_id looks like a serverless endpoint ID (e.g. "abc123xyz")
                url = f"https://api.runpod.ai/v2/{clean_id}/openai/v1/chat/completions"
            else:
                url = "https://api.runpod.ai/v1/chat/completions"

        return self._call_openai_compatible(url, api_key, model_id, messages, system_prompt, temperature, max_tokens)

    def _call_eu_provider(
        self, provider_name: str, api_key: str, model_id: str, messages: List[Dict[str, str]],
        system_prompt: Optional[str], temperature: float, max_tokens: int
    ) -> str:
        p_clean = provider_name.lower()
        if p_clean in ["nebius", "nebius_ai"]:
            base_url = os.environ.get("NEBIUS_BASE_URL", "").strip() or "https://api.studio.nebius.ai/v1"
            clean_model = model_id.replace("nebius/", "")
        elif p_clean in ["scaleway", "scaleway_ai"]:
            base_url = os.environ.get("SCALEWAY_BASE_URL", "").strip() or "https://api.scaleway.com/ai/v1"
            clean_model = model_id.replace("scaleway/", "")
        elif p_clean in ["genesis", "genesis_cloud"]:
            base_url = os.environ.get("GENESIS_CLOUD_BASE_URL", "").strip() or "https://api.genesiscloud.com/v1"
            clean_model = model_id.replace("genesis/", "").replace("genesis_cloud/", "")
        else:
            base_url = "https://api.openai.com/v1"
            clean_model = model_id

        base_url = base_url.rstrip("/")
        if base_url.endswith("/chat/completions"):
            url = base_url
        else:
            url = f"{base_url}/chat/completions"

        return self._call_openai_compatible(url, api_key, clean_model, messages, system_prompt, temperature, max_tokens)

    def _call_openrouter(
        self, api_key: str, model_id: str, messages: List[Dict[str, str]],
        system_prompt: Optional[str], temperature: float, max_tokens: int
    ) -> str:
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/model-fusion-harness",
            "X-Title": "Model Fusion Master Harness"
        }
        
        full_messages = []
        if system_prompt:
            full_messages.append({"role": "system", "content": system_prompt})
        full_messages.extend(messages)

        payload = {
            "model": model_id,
            "messages": full_messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        return self._post_json(url, headers, payload, response_extractor=lambda data: data["choices"][0]["message"]["content"])

    def _call_gemini_native(
        self, api_key: str, model_id: str, messages: List[Dict[str, str]],
        system_prompt: Optional[str], temperature: float, max_tokens: int
    ) -> str:
        # Standardize model string
        clean_model = model_id.replace("models/", "")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{clean_model}:generateContent"
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": api_key
        }

        contents = []
        for msg in messages:
            role = "user" if msg.get("role") == "user" else "model"
            contents.append({
                "role": role,
                "parts": [{"text": msg.get("content", "")}]
            })

        payload: Dict[str, Any] = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens
            }
        }

        if system_prompt:
            payload["systemInstruction"] = {
                "parts": [{"text": system_prompt}]
            }

        def extract_gemini(data):
            try:
                candidates = data.get("candidates", [])
                if not candidates:
                    return f"[Error: Gemini response contained no candidates. Full output: {json.dumps(data)}]"
                parts = candidates[0].get("content", {}).get("parts", [])
                if parts:
                    return parts[0].get("text", "")
                return ""
            except Exception as ex:
                raise ValueError(f"Failed to parse Gemini response: {ex}")

        return self._post_json(url, headers, payload, response_extractor=extract_gemini)

    def _call_anthropic_native(
        self, api_key: str, model_id: str, messages: List[Dict[str, str]],
        system_prompt: Optional[str], temperature: float, max_tokens: int
    ) -> str:
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }

        anth_messages = []
        for msg in messages:
            role = "user" if msg.get("role") in ["user", "system"] else "assistant"
            anth_messages.append({"role": role, "content": msg.get("content", "")})

        payload: Dict[str, Any] = {
            "model": model_id,
            "messages": anth_messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }

        if system_prompt:
            payload["system"] = system_prompt

        def extract_anthropic(data):
            content_blocks = data.get("content", [])
            for block in content_blocks:
                if block.get("type") == "text":
                    return block.get("text", "")
            return ""

        return self._post_json(url, headers, payload, response_extractor=extract_anthropic)

    def _call_openai_compatible(
        self, url: str, api_key: str, model_id: str, messages: List[Dict[str, str]],
        system_prompt: Optional[str], temperature: float, max_tokens: int
    ) -> str:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }

        full_messages = []
        if system_prompt:
            full_messages.append({"role": "system", "content": system_prompt})
        full_messages.extend(messages)

        payload = {
            "model": model_id,
            "messages": full_messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }

        return self._post_json(url, headers, payload, response_extractor=lambda data: data["choices"][0]["message"]["content"])

    def _post_json(self, url: str, headers: Dict[str, str], payload: Dict[str, Any], response_extractor) -> str:
        data_bytes = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data_bytes, headers=headers, method="POST")

        retries = 3
        backoff = 2.0
        last_exception = None

        for attempt in range(retries):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    resp_bytes = resp.read()
                    data = json.loads(resp_bytes.decode("utf-8"))
                    return response_extractor(data)
            except urllib.error.HTTPError as e:
                err_body = e.read().decode("utf-8", errors="replace")
                last_exception = RuntimeError(f"HTTP {e.code} Error from {url}: {err_body}")
                if e.code in [429, 500, 502, 503, 504] and attempt < retries - 1:
                    time.sleep(backoff)
                    backoff *= 2.0
                else:
                    raise last_exception
            except Exception as e:
                last_exception = e
                if attempt < retries - 1:
                    time.sleep(backoff)
                    backoff *= 2.0
                else:
                    raise last_exception

        raise last_exception or RuntimeError(f"Failed API call to {url}")
