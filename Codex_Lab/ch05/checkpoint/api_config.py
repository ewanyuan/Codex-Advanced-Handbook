"""Book labs: shared local API configuration. No API key in the project or config file."""
import json
import http.client
import os
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

SERVICE = "Codex-Advanced-Handbook/API"
API_BASE = "https://api.openai.com/v1"
CONFIG = Path.home() / ".codex-handbook" / "api.json"


class ConfigError(RuntimeError):
    pass


def _native_backend():
    # Deliberately select a native credential manager, never a plaintext fallback.
    try:
        if sys.platform == "win32":
            from keyring.backends.Windows import WinVaultKeyring
            candidates = [WinVaultKeyring]
        elif sys.platform == "darwin":
            from keyring.backends.macOS import Keyring
            candidates = [Keyring]
        elif sys.platform.startswith("linux"):
            from keyring.backends.SecretService import Keyring
            candidates = [Keyring]
            # KWallet is also native, but may require additional system packages.
            try:
                from keyring.backends.kwallet import Keyring as KWallet
                candidates.append(KWallet)
            except ImportError:
                pass
        else:
            raise ConfigError("当前系统不支持本书的凭据管理器；可使用 --offline。")
        for cls in candidates:
            try:
                if cls.priority > 0:
                    return cls()
            except Exception:
                continue
    except ImportError:
        raise ConfigError("缺少系统凭据管理依赖，请按附录 D.2安装 requirements-api.txt。") from None
    raise ConfigError("无法连接系统凭据管理器。请在本机登录桌面并解锁凭据库，或使用 --offline。")


def _meta():
    if not CONFIG.exists():
        return None
    try:
        doc = json.loads(CONFIG.read_text(encoding="utf-8"))
        if (set(doc) != {"model", "credential_id"} or
                not isinstance(doc["model"], str) or not doc["model"].strip() or
                str(uuid.UUID(doc["credential_id"])) != doc["credential_id"]):
            raise ValueError()
        return doc
    except (OSError, ValueError, TypeError, AttributeError, KeyError):
        raise ConfigError("本机API配置损坏，请重新运行 configure_api.py。") from None


def load_config():
    """The same local user's saved configuration wins; no key/model mixing."""
    meta = _meta()
    if meta:
        try:
            key = _native_backend().get_password(SERVICE, meta["credential_id"])
        except ConfigError:
            raise
        except Exception:
            raise ConfigError("无法读取系统凭据，请解锁凭据库或重新运行 configure_api.py。") from None
        if not key:
            raise ConfigError("系统凭据已丢失，请重新运行 configure_api.py。")
        return key, meta["model"], "系统凭据管理器"
    # Advanced compatibility for existing users, only when both variables exist.
    key, model = os.getenv("OPENAI_API_KEY", "").strip(), os.getenv("OPENAI_MODEL", "").strip()
    if key and model:
        return key, model, "进程环境变量"
    raise ConfigError("尚未配置API。请在 Codex_Lab 运行 configure_api.py（附录 D.2），或使用 --offline。")


def require_config():
    try:
        load_config()
    except ConfigError as exc:
        raise SystemExit(str(exc)) from None


def save_config(key, model):
    # Keep old working config until the new native credential is stored and readable.
    try:
        old = _meta()
    except ConfigError:
        old = None
    account = str(uuid.uuid4())
    vault = _native_backend()
    tmp = None
    committed = False
    try:
        vault.set_password(SERVICE, account, key)
        if vault.get_password(SERVICE, account) != key:
            raise ConfigError("系统凭据回读失败，未保存新配置。")
        CONFIG.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(prefix=".api-", dir=CONFIG.parent)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"model": model, "credential_id": account}, f, ensure_ascii=False)
        os.replace(tmp, CONFIG)
        committed = True
    except ConfigError:
        raise
    except Exception:
        raise ConfigError("无法保存系统凭据或模型配置；原有配置未被替换。") from None
    finally:
        if tmp and os.path.exists(tmp):
            os.unlink(tmp)
        if not committed:
            try:
                vault.delete_password(SERVICE, account)
            except Exception:
                pass
    if old:
        try:
            vault.delete_password(SERVICE, old["credential_id"])
        except Exception:
            # New config is valid. Any old credential can be removed in OS key manager.
            pass


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # Never forward the authorization header to a redirect target.


class APIHTTPError(ConfigError):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status


def _explain_429(exc):
    # Only use allowlisted structured codes, never raw error messages or headers.
    try:
        doc = json.loads(exc.read(65536))
        error = doc.get("error", {}) if isinstance(doc, dict) else {}
        code = error.get("code") if isinstance(error, dict) else None
        kind = error.get("type") if isinstance(error, dict) else None
    except (OSError, ValueError, http.client.HTTPException):
        code = kind = None
    billing = "https://platform.openai.com/settings/organization/billing/"
    limits = "https://platform.openai.com/settings/organization/limits"
    hints = {
        "credit_balance_exhausted": "本次请求使用的API余额已用完。打开 " + billing + "，核对密钥所属组织、API余额及到期日；符合条件的ChatGPT Pro用户可先领取订阅附带的API额度。",
        "insufficient_quota": "API额度或计费受到限制（不一定是余额为零）。打开 " + billing + " 核对密钥所属组织的余额、有效期及计费，再检查 " + limits + "；符合条件的Pro用户可先领取API额度。",
        "organization_spend_limit_exceeded": "API组织已达到支出上限。请组织所有者核对组织并查看 " + limits + "，处理上限后再试。",
        "project_spend_limit_exceeded": "API项目已达到支出上限。请项目管理员检查该项目的支出限制，处理后再试。",
        "api_key_spend_limit_exceeded": "该API密钥已达到支出上限。请在 https://platform.openai.com/api-keys 检查密钥的限制，或等待额度重置。",
        "organization_usage_limit_exceeded": "API组织已达到获准的使用额度。请查看 " + limits + "，由组织管理员申请提升或联系支持。",
    }
    if isinstance(code, str) and code in hints:
        return "[" + code + "] " + hints[code]
    if code in ("rate_limit_exceeded", "slow_down") or kind == "rate_limit_error":
        delay = exc.headers.get("Retry-After", "") if exc.headers else ""
        wait = "按服务返回的Retry-After等待" if delay else "稍等后再试"
        if isinstance(delay, str) and delay.isascii() and delay.isdecimal() and len(delay) <= 8:
            wait = "等待至少" + str(int(delay)) + "秒后再试"
        return "请求频率或速率达到限制，不代表余额用完。" + wait + "，减少请求频率或并发；查看 " + limits + "。"
    if kind == "insufficient_quota":
        return "[insufficient_quota] " + hints["insufficient_quota"]
    return "未能从服务返回的错误代码确定原因。先在 " + billing + " 核对密钥所属组织的API余额、有效期及计费，再查看 " + limits + "；若是速率限制，等待后降低请求频率。不要仅凭429判断需要充值。"


def request_json(key, path, payload=None, timeout=120):
    url = API_BASE + path
    req = urllib.request.Request(url, data=None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
                                 method="GET" if payload is None else "POST")
    try:
        with urllib.request.build_opener(_NoRedirect()).open(req, timeout=timeout) as f:
            return json.load(f)
    except urllib.error.HTTPError as exc:
        hints = {400: "模型或请求不支持该功能", 401: "密钥无效或已撤销", 403: "检查项目及密钥权限",
                 404: "模型不可用或无权限"}
        # Never print raw API error bodies: they may include pieces of a credential.
        try:
            hint = _explain_429(exc) if exc.code == 429 else hints.get(exc.code, "请稍后重试或检查官方服务状态")
        finally:
            exc.close()
        raise APIHTTPError(exc.code, f"API HTTP {exc.code}：{hint.rstrip('。')}。") from None
    except (OSError, ValueError):
        raise ConfigError("API连接或返回格式异常，请检查网络后重试。") from None


def model_ids(key):
    ids, cursors = set(), set()
    path = "/models"
    while True:
        doc = request_json(key, path)
        try:
            ids.update(m["id"] for m in doc["data"] if isinstance(m["id"], str) and m["id"])
            if not doc.get("has_more"):
                break
            cursor = doc["last_id"]
            if cursor in cursors:
                raise ValueError()
            cursors.add(cursor)
            path = "/models?" + urllib.parse.urlencode({"after": cursor})
        except (KeyError, TypeError, ValueError):
            raise ConfigError("模型列表返回异常。") from None
    if not ids:
        raise ConfigError("此API凭据没有可见模型，请检查项目权限。")
    return sorted(ids)


def probe(key, model):
    # Probe the same two-round Responses function-tool flow used by the book labs.
    tool = {"type": "function", "name": "api_setup_check", "description": "Check the local API connection.",
            "strict": True, "parameters": {"type": "object", "properties": {}, "required": [], "additionalProperties": False}}
    items = [{"role": "user", "content": "Call api_setup_check once, then reply OK after seeing its result."}]
    base = {"model": model, "store": False, "include": ["reasoning.encrypted_content"], "tools": [tool],
            "parallel_tool_calls": False}
    first = request_json(key, "/responses", {**base, "input": items, "tool_choice": {"type": "function", "name": tool["name"]}})
    outputs = first.get("output", [])
    calls = [x for x in outputs if x.get("type") == "function_call"]
    if first.get("status") != "completed" or len(calls) != 1 or calls[0].get("name") != tool["name"] or not calls[0].get("call_id"):
        raise ConfigError("模型未完成预期的函数工具调用，请选择其他模型。")
    second = request_json(key, "/responses", {**base, "input": items + outputs + [
        {"type": "function_call_output", "call_id": calls[0]["call_id"], "output": '{"ok":true}'}], "tool_choice": "none"})
    text = "".join(t.get("text", "") for x in second.get("output", []) if x.get("type") == "message"
                   for t in x.get("content", []) if t.get("type") == "output_text")
    if second.get("status") != "completed" or not text.strip():
        raise ConfigError("模型取得工具结果后未返回文本，请选择其他模型。")
