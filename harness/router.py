"""
Unified API Dispatcher (CloudAPIRouter)
Handles OpenRouter and Native Provider HTTP API dispatch for Gemini, Anthropic, OpenAI, Mistral, Moonshot.
"""

import os
import json
import time
import urllib.request
import urllib.error
from urllib.parse import urlparse
from typing import List, Dict, Any, Optional

MAX_UPSTREAM_RESPONSE_BYTES = 8 * 1024 * 1024
ALLOWED_API_HOSTS = {"openrouter.ai", "api.openai.com", "api.mistral.ai", "api.moonshot.cn", "api.anthropic.com", "generativelanguage.googleapis.com", "api.runpod.ai", "api.studio.nebius.ai", "api.scaleway.com", "api.genesiscloud.com"}
ALLOWED_API_KEY_ENVS = {
    "OPENROUTER_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY", "OPENAI_API_KEY",
    "MISTRAL_API_KEY", "MOONSHOT_API_KEY", "RUNPOD_API_KEY", "GENESIS_CLOUD_API_KEY",
    "NEBIUS_API_KEY", "SCALEWAY_API_KEY",
}
PROVIDER_KEY_ENVS = {
    "openrouter": "OPENROUTER_API_KEY", "runpod": "RUNPOD_API_KEY", "gemini": "GEMINI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY", "mistral": "MISTRAL_API_KEY",
    "moonshot": "MOONSHOT_API_KEY", "genesis": "GENESIS_CLOUD_API_KEY", "genesis_cloud": "GENESIS_CLOUD_API_KEY",
    "nebius": "NEBIUS_API_KEY", "nebius_ai": "NEBIUS_API_KEY", "scaleway": "SCALEWAY_API_KEY",
    "scaleway_ai": "SCALEWAY_API_KEY",
}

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
        provider_name = provider_name.lower()
        expected_key_env = PROVIDER_KEY_ENVS.get(provider_name)
        if api_key_env not in ALLOWED_API_KEY_ENVS or expected_key_env != api_key_env:
            raise ValueError("API key environment variable is not approved for this provider")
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
        clean_id = model_id.removeprefix("runpod/")
        if not clean_id or "/" in clean_id and not clean_id.startswith("v2/"):
            raise ValueError("RunPod model must be an approved endpoint identifier")
        if clean_id.startswith("v2/"):
            url = f"https://api.runpod.ai/{clean_id}/openai/v1/chat/completions"
        else:
            url = f"https://api.runpod.ai/v2/{clean_id}/openai/v1/chat/completions"
        return self._call_openai_compatible(url, api_key, model_id, messages, system_prompt, temperature, max_tokens)

    def _call_eu_provider(
        self, provider_name: str, api_key: str, model_id: str, messages: List[Dict[str, str]],
        system_prompt: Optional[str], temperature: float, max_tokens: int
    ) -> str:
        configs = {
            "nebius": ("https://api.studio.nebius.ai/v1", "nebius/"),
            "nebius_ai": ("https://api.studio.nebius.ai/v1", "nebius/"),
            "scaleway": ("https://api.scaleway.com/ai/v1", "scaleway/"),
            "scaleway_ai": ("https://api.scaleway.com/ai/v1", "scaleway/"),
            "genesis": ("https://api.genesiscloud.com/v1", "genesis/"),
            "genesis_cloud": ("https://api.genesiscloud.com/v1", "genesis_cloud/"),
        }
        base_url, prefix = configs.get(provider_name.lower(), ("", ""))
        if not base_url:
            raise ValueError("Unknown EU provider")
        clean_model = model_id.removeprefix(prefix).removeprefix(provider_name.lower() + "/")
        if not clean_model or "://" in clean_model:
            raise ValueError("Invalid provider model identifier")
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
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname not in ALLOWED_API_HOSTS or parsed.username or parsed.password:
            raise ValueError("Outbound API endpoint is not allow-listed")
        data_bytes = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data_bytes, headers=headers, method="POST")

        retries = 3
        backoff = 2.0
        last_exception = None

        for attempt in range(retries):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    resp_bytes = resp.read(MAX_UPSTREAM_RESPONSE_BYTES + 1)
                    if len(resp_bytes) > MAX_UPSTREAM_RESPONSE_BYTES:
                        raise ValueError("Upstream response exceeds size limit")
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
