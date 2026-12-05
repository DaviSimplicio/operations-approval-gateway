import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen


class ProviderFailure(Exception):
    pass


def local_model(prompt, schema):
    base = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
    model = os.environ.get("OLLAMA_MODEL", "qwen3:4b")
    address = urlsplit(base)
    if (address.scheme != "http" or address.hostname not in {"127.0.0.1", "localhost", "::1"}
            or address.username is not None or address.query or address.fragment or address.path not in {"", "/"}):
        raise ProviderFailure("invalid_local_endpoint")
    packet = {
        "model": model, "stream": False, "think": False, "format": schema,
        "messages": [{"role": "system", "content": prompt[0]},
                     {"role": "user", "content": json.dumps(prompt[1], ensure_ascii=False)}],
        "options": {"temperature": 0},
    }
    request = Request(base.rstrip("/") + "/api/chat", json.dumps(packet).encode(),
                      headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(request, timeout=45) as response:
            raw = response.read(262145)
        if len(raw) > 262144:
            raise ProviderFailure("oversize_provider_response")
        decoded = json.loads(raw)
        content = decoded["message"]["content"]
        if not isinstance(content, str):
            raise ProviderFailure("invalid_provider_response")
        return content, {key: decoded[key] for key in ("prompt_eval_count", "eval_count") if key in decoded}
    except TimeoutError:
        raise ProviderFailure("provider_timeout") from None
    except (HTTPError, URLError) as failure:
        if isinstance(getattr(failure, "reason", None), TimeoutError):
            raise ProviderFailure("provider_timeout") from None
        raise ProviderFailure("provider_unavailable") from None
    except (ValueError, KeyError, TypeError):
        raise ProviderFailure("invalid_provider_response") from None
