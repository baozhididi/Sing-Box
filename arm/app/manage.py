#!/usr/bin/env python3
"""本地管理接口：配置编辑 + 订阅导入（由 proxy.py 在网关前缀下挂载）。"""
import base64
import binascii
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.parse
import urllib.request

APPDEST = os.environ.get("TRIM_APPDEST", ".")
VAR_DIR = os.environ.get("VAR_DIR") or APPDEST
CONFIG_FILE = os.environ.get("CONFIG_FILE", "")
SB_BIN = os.environ.get("SB_BIN", os.path.join(APPDEST, "bin", "sing-box"))
SB_PID = os.environ.get("SB_PID", "")
SB_LOG = os.environ.get("SB_LOG", "")
API_PORT = int(os.environ.get("API_PORT", "9091"))
APP_VER = os.environ.get("APP_VER", "")
PORTS_CONF = os.path.join(VAR_DIR, "ports.conf")
MANAGE_DIR = os.path.join(APPDEST, "manage")
SUBS_FILE = os.path.join(VAR_DIR, "subscriptions.json")
BACKUP_DIR = os.path.join(VAR_DIR, "backup")
MAX_BODY = 4 * 1024 * 1024
MAX_SUB = 4 * 1024 * 1024
RESERVED_TAGS = {"proxy", "auto", "direct", "block", "dns"}

COUNTRIES = [
    ("HK", "香港", "🇭🇰"), ("SG", "新加坡", "🇸🇬"), ("JP", "日本", "🇯🇵"),
    ("US", "美国", "🇺🇸"), ("TW", "台湾", "🇹🇼"), ("DE", "德国", "🇩🇪"),
    ("UK", "英国", "🇬🇧"),
]
GROUP_AUTO = "自动测速"
PROBE_URL = "https://www.gstatic.com/generate_204"
MAX_RATE = 2.0
RATE_RE = re.compile(r"([0-9]+(?:\.[0-9]+)?)\s*倍率")
CC_RE = re.compile(r"^([A-Za-z]{2})[-_]")
FLAG_CC = {
    "\U0001F1ED\U0001F1F0": "HK", "\U0001F1F8\U0001F1EC": "SG", "\U0001F1EF\U0001F1F5": "JP",
    "\U0001F1FA\U0001F1F8": "US", "\U0001F1F9\U0001F1FC": "TW", "\U0001F1E9\U0001F1EA": "DE",
    "\U0001F1EC\U0001F1E7": "UK", "\U0001F1F0\U0001F1F7": "KR", "\U0001F1E8\U0001F1E6": "CA",
    "\U0001F1E6\U0001F1FA": "AU", "\U0001F1EB\U0001F1F7": "FR", "\U0001F1F3\U0001F1F1": "NL",
    "\U0001F1F2\U0001F1FE": "MY", "\U0001F1F9\U0001F1F7": "TR", "\U0001F1F7\U0001F1FA": "RU",
}
ISO_CC = {
    "HKG": "HK", "SGP": "SG", "JPN": "JP", "USA": "US", "TWN": "TW", "DEU": "DE",
    "GBR": "UK", "KOR": "KR", "CAN": "CA", "AUS": "AU", "FRA": "FR", "NLD": "NL",
    "MYS": "MY", "TUR": "TR", "RUS": "RU", "IND": "IN", "ARE": "AE", "SWE": "SE",
    "CHE": "CH", "ITA": "IT", "ESP": "ES", "BRA": "BR", "POL": "PL",
}

AI_DOMAINS = [
    "openai.com", "chatgpt.com", "chat.com", "oaistatic.com", "oaiusercontent.com",
    "sora.com", "anthropic.com", "claude.ai", "claudeusercontent.com",
    "gemini.google.com", "aistudio.google.com", "ai.google.dev",
    "generativelanguage.googleapis.com", "makersuite.google.com",
    "openrouter.ai", "perplexity.ai", "x.ai", "grok.com",
    "huggingface.co", "hf.co", "mistral.ai", "groq.com", "together.ai",
    "replicate.com", "fireworks.ai", "deepinfra.com", "stability.ai",
    "elevenlabs.io", "suno.com", "midjourney.com", "runwayml.com", "poe.com",
    "copilot.microsoft.com", "cursor.com", "api2d.com", "cohere.com",
    "google.com", "googleapis.com", "gstatic.com", "googleusercontent.com",
    "googleusercontent.cn", "googlevideo.com", "googlesyndication.com",
    "googletagmanager.com", "google-analytics.com", "googleadservices.com",
    "1e100.net", "google.co.jp", "google.co.uk", "google.com.hk",
    "google.com.tw", "google.com.sg", "google.com.au", "google.de",
    "google.fr", "google.ca", "google.co.in", "youtube.com", "youtu.be",
    "ytimg.com", "ggpht.com", "goog.com", "withgoogle.com",
    "antigravity.google", "antigravity.google.com", "daily-cloudcode-pa.googleapis.com",
    "cloudcode-pa.googleapis.com", "oauth2.googleapis.com", "accounts.google.com",
]

DOMESTIC_AI_DOMAINS = [
    "deepseek.com", "deepseek.ai", "qianwenaiapi.com",
    "aliyuncs.com", "dashscope.aliyuncs.com", "bailian.aliyun.com", "tongyi.aliyun.com",
    "volces.com", "volcengine.com", "doubao.com", "jimeng.jianying.com",
    "bigmodel.cn", "zhipuai.cn", "chatglm.cn",
    "moonshot.cn", "kimi.com", "moonshot.ai",
    "baidubce.com", "yiyan.baidu.com", "wenxin.baidu.com", "qianfan.baidubce.com",
    "xfyun.cn", "xf-yun.com",
    "minimaxi.com", "hailuoai.com", "hailuoai.video",
    "hunyuan.tencent.com", "yuanbao.tencent.com",
    "stepfun.com", "stepfun.ai",
    "sensetime.com", "sensenova.cn", "sensechat.sensetime.com",
    "lingyiwanwu.com", "01.ai",
    "siliconflow.cn", "siliconflow.com",
    "baichuan-ai.com", "modelscope.cn",
    "coze.cn", "klingai.com", "kling.kuaishou.com",
]


def _rate(tag):
    m = RATE_RE.search(tag or "")
    return float(m.group(1)) if m else None


def _rate_key(tag):
    r = _rate(tag)
    return r if r is not None else 99.0


def _node_cc(tag):
    t = (tag or "").strip()
    for flag in FLAG_CC:
        if t.startswith(flag):
            return FLAG_CC[flag]
    m = CC_RE.match(t)
    if m:
        return m.group(1).upper()
    m = re.match(r"^([A-Za-z]{3})(?=[\s-]|$)", t)
    if m:
        return ISO_CC.get(m.group(1).upper())
    return None


def _ruleset(tag):
    return {"tag": tag, "type": "local", "path": os.path.join(APPDEST, "ruleset", tag + ".srs")}
_restart_lock = threading.Lock()


def _json(status, obj, extra=None):
    body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    headers = [(b"Content-Type", b"application/json; charset=utf-8")]
    if extra:
        headers.extend(extra)
    return status, headers, body


def _text(status, text, ctype=b"text/plain; charset=utf-8"):
    return status, [(b"Content-Type", ctype)], text.encode("utf-8")


def _safe(path):
    full = os.path.normpath(os.path.join(MANAGE_DIR, path))
    return full if full.startswith(MANAGE_DIR + os.sep) else None


def _read_config():
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def _ports():
    data = {}
    try:
        with open(PORTS_CONF, "r", encoding="utf-8") as f:
            for line in f:
                k, _, v = line.strip().partition("=")
                data[k] = v
    except OSError:
        pass
    return {
        "socks": data.get("SAVED_SOCKS_PORT", "2333"),
        "mixed": data.get("SAVED_MIXED_PORT", "2334"),
        "api": data.get("SAVED_API_PORT", str(API_PORT)),
    }



def _proxy_auth():
    """从 ports.conf 读取入站认证凭据，供管理页展示（仅管理员可见）。"""
    out = {"user": "", "password": ""}
    try:
        with open(PORTS_CONF, "r", encoding="utf-8") as f:
            for line in f:
                k, _, v = line.strip().partition("=")
                if k == "PROXY_USER":
                    out["user"] = v
                elif k == "PROXY_PASS":
                    out["password"] = v
    except OSError:
        pass
    return out


def _running():
    try:
        with open(SB_PID, "r", encoding="utf-8") as f:
            pid = int(f.read().strip())
        os.kill(pid, 0)
        return pid
    except (OSError, ValueError):
        return 0


def _sb_env():
    env = dict(os.environ)
    lib = os.path.join(APPDEST, "bin")
    env["LD_LIBRARY_PATH"] = lib + ((":" + env["LD_LIBRARY_PATH"]) if env.get("LD_LIBRARY_PATH") else "")
    return env


def check_config(text):
    """返回 (ok, message)。先做 JSON 解析，再跑 sing-box check。"""
    try:
        json.loads(text)
    except Exception as exc:
        return False, "JSON 格式错误：%s" % exc
    tmp = os.path.join(VAR_DIR, ".check-%d.json" % int(time.time() * 1000))
    try:
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(text)
        proc = subprocess.run(
            [SB_BIN, "check", "-c", tmp],
            env=_sb_env(), capture_output=True, timeout=60,
        )
        err = (proc.stderr or proc.stdout or b"").decode("utf-8", "replace").strip()
        if proc.returncode == 0:
            return True, err or "校验通过"
        return False, err or "sing-box check 失败（退出码 %d）" % proc.returncode
    except Exception as exc:
        return False, "校验执行失败：%s" % exc
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass


def save_config(text):
    os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
    os.makedirs(BACKUP_DIR, exist_ok=True)
    if os.path.exists(CONFIG_FILE):
        stamp = time.strftime("%Y%m%d-%H%M%S")
        try:
            shutil.copy2(CONFIG_FILE, os.path.join(BACKUP_DIR, "config-%s.json" % stamp))
        except OSError:
            pass
        try:
            files = sorted(
                (os.path.join(BACKUP_DIR, n) for n in os.listdir(BACKUP_DIR) if n.startswith("config-")),
                key=os.path.getmtime,
            )
            for old in files[:-20]:
                os.unlink(old)
        except OSError:
            pass
    tmp = CONFIG_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, CONFIG_FILE)


def restart_singbox():
    """重载 sing-box 进程，返回 (ok, message)。"""
    with _restart_lock:
        pid = _running()
        if pid:
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass
            for _ in range(80):
                try:
                    os.kill(pid, 0)
                except OSError:
                    break
                time.sleep(0.25)
            else:
                try:
                    os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass
        try:
            os.unlink(SB_PID)
        except OSError:
            pass
        os.makedirs(VAR_DIR, exist_ok=True)
        log = open(SB_LOG, "ab")
        try:
            proc = subprocess.Popen(
                [SB_BIN, "run", "-c", CONFIG_FILE],
                cwd=os.path.dirname(CONFIG_FILE) or VAR_DIR,
                stdout=log, stderr=log, stdin=subprocess.DEVNULL,
                start_new_session=True, env=_sb_env(),
            )
        finally:
            log.close()
        with open(SB_PID, "w", encoding="utf-8") as f:
            f.write(str(proc.pid))
        for _ in range(60):
            if proc.poll() is not None:
                return False, "sing-box 启动后立即退出，请查看日志"
            try:
                with urllib.request.urlopen("http://127.0.0.1:%d/dashboard/" % API_PORT, timeout=2) as r:
                    if r.status == 200:
                        return True, "已重载，pid %d" % proc.pid
            except Exception:
                pass
            time.sleep(0.5)
        return False, "sing-box 在 30 秒内未就绪"


def log_tail(n=40):
    try:
        with open(SB_LOG, "r", encoding="utf-8", errors="replace") as f:
            return "".join(f.readlines()[-n:])
    except OSError:
        return ""


def _uptime(pid):
    if not pid:
        return 0
    try:
        with open("/proc/%d/stat" % pid, "r") as f:
            fields = f.read().rsplit(")", 1)[-1].split()
        starttime = float(fields[19])
        with open("/proc/uptime", "r") as f:
            up = float(f.read().split()[0])
        return int(max(0, up - starttime / float(os.sysconf("SC_CLK_TCK"))))
    except Exception:
        return 0


def _install_id():
    try:
        with open(os.path.join(APPDEST, ".install-id"), "r", encoding="utf-8") as f:
            return f.read().strip()
    except OSError:
        return ""


def _sb_version():
    try:
        proc = subprocess.run([SB_BIN, "version"], env=_sb_env(), capture_output=True, timeout=10)
        text = (proc.stdout or proc.stderr or b"").decode("utf-8", "replace")
        return re.sub(r"\x1b\[[0-9;]*m", "", text).strip()
    except Exception as exc:
        return "读取失败：%s" % exc

def _b64(text):
    s = re.sub(r"\s+", "", text).replace("-", "+").replace("_", "/")
    s += "=" * (-len(s) % 4)
    return base64.b64decode(s).decode("utf-8", "replace")


def _q(url):
    return urllib.parse.parse_qs(urllib.parse.urlsplit(url).query)


def _first(params, *keys, default=""):
    for k in keys:
        if params.get(k):
            return params[k][0]
    return default


def _truthy(v):
    return str(v).lower() in ("1", "true", "yes", "on")


def _transport(net, path="", host="", sni="", service_name=""):
    net = (net or "").lower()
    if net in ("ws", "websocket"):
        tr = {"type": "ws", "path": path or "/"}
        if host:
            tr["headers"] = {"Host": host}
        return tr
    if net == "grpc":
        return {"type": "grpc", "service_name": service_name or path or host}
    if net in ("h2", "http"):
        tr = {"type": "http", "path": path or "/"}
        if host:
            tr["host"] = [host]
        return tr
    if net in ("httpupgrade",):
        return {"type": "httpupgrade", "path": path or "/", "host": host} if host else {"type": "httpupgrade", "path": path or "/"}
    return None


def _tls(enabled, server_name="", insecure=False, alpn="", fp="", reality_pbk="", reality_sid=""):
    if not enabled and not reality_pbk:
        return None
    t = {"enabled": True}
    if server_name:
        t["server_name"] = server_name
    if insecure:
        t["insecure"] = True
    if alpn:
        t["alpn"] = [a.strip() for a in alpn.split(",") if a.strip()]
    if fp or reality_pbk:
        t["utls"] = {"enabled": True, "fingerprint": fp or "chrome"}
    if reality_pbk:
        r = {"enabled": True, "public_key": reality_pbk}
        if reality_sid:
            r["short_id"] = reality_sid
        t["reality"] = r
    return t


def parse_ss(url, tag):
    rest = url[5:]
    name = ""
    if "#" in rest:
        rest, frag = rest.split("#", 1)
        name = urllib.parse.unquote(frag)
    query = ""
    if "?" in rest:
        rest, query = rest.split("?", 1)
    params = urllib.parse.parse_qs(query)
    if "@" not in rest:
        try:
            rest = _b64(rest)
        except (binascii.Error, ValueError):
            return None
    userinfo, _, hostport = rest.rpartition("@")
    if ":" not in userinfo:
        try:
            userinfo = _b64(userinfo)
        except (binascii.Error, ValueError):
            return None
    method, _, password = userinfo.partition(":")
    host, _, port = hostport.rpartition(":")
    if not host or not port.isdigit():
        return None
    ob = {
        "type": "shadowsocks",
        "tag": tag,
        "server": urllib.parse.unquote(host),
        "server_port": int(port),
        "method": urllib.parse.unquote(method),
        "password": urllib.parse.unquote(password),
    }
    plugin = _first(params, "plugin")
    if plugin:
        parts = plugin.split(";")
        kind = parts[0]
        opts = {}
        for p in parts[1:]:
            k, _, v = p.partition("=")
            opts[k.strip()] = v.strip()
        if kind in ("obfs-local", "simple-obfs", "obfs"):
            ob["plugin"] = "obfs-local"
            ob["plugin_opts"] = "obfs=%s;obfs-host=%s" % (opts.get("obfs", "http"), opts.get("obfs-host", ""))
        else:
            ob["plugin"] = kind
            ob["plugin_opts"] = ";".join(parts[1:])
    return ob, name


def parse_vmess(url):
    raw = url[8:]
    if "#" in raw:
        raw = raw.split("#", 1)[0]
    try:
        cfg = json.loads(_b64(raw))
    except Exception:
        return None
    host = str(cfg.get("add", "")).strip()
    port = str(cfg.get("port", "")).strip()
    if not host or not port.isdigit():
        return None
    net = str(cfg.get("net", "tcp")).lower()
    tls_on = str(cfg.get("tls", "")).lower() in ("tls", "reality", "1", "true")
    sni = str(cfg.get("sni", "") or cfg.get("host", ""))
    ob = {
        "type": "vmess",
        "tag": "",
        "server": host,
        "server_port": int(port),
        "uuid": str(cfg.get("id", "")),
        "security": str(cfg.get("scy", "auto") or "auto"),
        "alter_id": int(cfg.get("aid", 0) or 0),
    }
    tr = _transport(net, str(cfg.get("path", "/")), str(cfg.get("host", "")), sni, str(cfg.get("path", "")))
    if tr:
        ob["transport"] = tr
    t = _tls(tls_on, sni, False, str(cfg.get("alpn", "")), str(cfg.get("fp", "")))
    if t:
        ob["tls"] = t
    return ob, str(cfg.get("ps", ""))


def parse_vless(url, tag):
    sp = urllib.parse.urlsplit(url)
    if not sp.hostname or not sp.port:
        return None
    p = _q(url)
    frag = urllib.parse.unquote(sp.fragment or "")
    security = _first(p, "security", default="none").lower()
    net = _first(p, "type", default="tcp")
    sni = _first(p, "sni", "peer", "host")
    pbk = _first(p, "pbk", "publicKey")
    ob = {
        "type": "vless",
        "tag": tag,
        "server": sp.hostname,
        "server_port": sp.port,
        "uuid": urllib.parse.unquote(sp.username or ""),
    }
    if _first(p, "flow"):
        ob["flow"] = _first(p, "flow")
    tr = _transport(net, _first(p, "path"), _first(p, "host"), sni, _first(p, "serviceName"))
    if tr:
        ob["transport"] = tr
    t = _tls(security in ("tls", "reality", "xtls"), sni, _truthy(_first(p, "allowInsecure", "insecure")),
             _first(p, "alpn"), _first(p, "fp"), pbk, _first(p, "sid"))
    if t:
        ob["tls"] = t
    return ob, frag


def parse_trojan(url, tag):
    sp = urllib.parse.urlsplit(url)
    if not sp.hostname or not sp.port:
        return None
    p = _q(url)
    ob = {
        "type": "trojan",
        "tag": tag,
        "server": sp.hostname,
        "server_port": sp.port,
        "password": urllib.parse.unquote(sp.username or ""),
    }
    tr = _transport(_first(p, "type", default="tcp"), _first(p, "path"), _first(p, "host"),
                    _first(p, "sni", "peer"), _first(p, "serviceName"))
    if tr:
        ob["transport"] = tr
    t = _tls(True, _first(p, "sni", "peer") or sp.hostname, _truthy(_first(p, "allowInsecure", "insecure")),
             _first(p, "alpn"), _first(p, "fp"))
    if t:
        ob["tls"] = t
    return ob, urllib.parse.unquote(sp.fragment or "")


def parse_hysteria2(url, tag):
    sp = urllib.parse.urlsplit(url)
    if not sp.hostname or not sp.port:
        return None
    p = _q(url)
    ob = {
        "type": "hysteria2",
        "tag": tag,
        "server": sp.hostname,
        "server_port": sp.port,
        "password": urllib.parse.unquote(sp.username or ""),
    }
    t = _tls(True, _first(p, "sni", "peer") or sp.hostname, _truthy(_first(p, "insecure", "allowInsecure")))
    if t:
        ob["tls"] = t
    if _first(p, "obfs"):
        obfs = {"type": _first(p, "obfs")}
        if _first(p, "obfs-password"):
            obfs["password"] = _first(p, "obfs-password")
        ob["obfs"] = obfs
    return ob, urllib.parse.unquote(sp.fragment or "")


def parse_tuic(url, tag):
    sp = urllib.parse.urlsplit(url)
    if not sp.hostname or not sp.port:
        return None
    p = _q(url)
    ob = {
        "type": "tuic",
        "tag": tag,
        "server": sp.hostname,
        "server_port": sp.port,
        "uuid": urllib.parse.unquote(sp.username or ""),
        "password": urllib.parse.unquote(sp.password or ""),
    }
    if _first(p, "congestion_control", "congestion-controller"):
        ob["congestion_control"] = _first(p, "congestion_control", "congestion-controller")
    if _first(p, "udp_relay_mode", "udp-relay-mode"):
        ob["udp_relay_mode"] = _first(p, "udp_relay_mode", "udp-relay-mode")
    t = _tls(True, _first(p, "sni"), _truthy(_first(p, "insecure", "allowInsecure")), _first(p, "alpn"))
    if t:
        ob["tls"] = t
    return ob, urllib.parse.unquote(sp.fragment or "")


def parse_socks_http(url, tag):
    sp = urllib.parse.urlsplit(url)
    if not sp.hostname or not sp.port:
        return None
    p = _q(url)
    ob = {
        "type": "socks" if sp.scheme.startswith("socks") else "http",
        "tag": tag,
        "server": sp.hostname,
        "server_port": sp.port,
    }
    if sp.username:
        ob["username"] = urllib.parse.unquote(sp.username)
    if sp.password:
        ob["password"] = urllib.parse.unquote(sp.password)
    return ob, urllib.parse.unquote(sp.fragment or "")


LINK_PARSERS = {
    "ss": parse_ss,
    "vmess": parse_vmess,
    "vless": parse_vless,
    "trojan": parse_trojan,
    "hysteria2": parse_hysteria2,
    "hy2": parse_hysteria2,
    "tuic": parse_tuic,
    "socks": parse_socks_http,
    "socks5": parse_socks_http,
    "http": parse_socks_http,
}


def parse_link(line, idx):
    line = line.strip()
    if "://" not in line:
        return None
    scheme = line.split("://", 1)[0].lower()
    fn = LINK_PARSERS.get(scheme)
    if not fn:
        return None
    try:
        res = parse_vmess(line) if scheme == "vmess" else fn(line, "__TAG__")
    except Exception:
        return None
    if not res:
        return None
    ob, name = res
    ob["tag"] = name or "node-%d" % (idx + 1)
    return ob


def from_clash(proxies):
    nodes = []
    for i, pr in enumerate(proxies):
        if not isinstance(pr, dict):
            continue
        kind = str(pr.get("type", "")).lower()
        net = str(pr.get("network", "tcp") or "tcp")
        sni = str(pr.get("servername") or pr.get("sni") or pr.get("server", ""))
        ob = None
        if kind == "ss":
            ob = {
                "type": "shadowsocks",
                "server": pr.get("server"),
                "server_port": int(pr.get("port", 0) or 0),
                "method": str(pr.get("cipher", "")),
                "password": str(pr.get("password", "")),
            }
            opts = pr.get("plugin-opts") or {}
            if pr.get("plugin") in ("obfs", "simple-obfs"):
                ob["plugin"] = "obfs-local"
                ob["plugin_opts"] = "obfs=%s;obfs-host=%s" % (opts.get("mode", "http"), opts.get("host", ""))
        elif kind == "vmess":
            ob = {
                "type": "vmess",
                "server": pr.get("server"),
                "server_port": int(pr.get("port", 0) or 0),
                "uuid": str(pr.get("uuid", "")),
                "security": str(pr.get("cipher", "auto") or "auto"),
                "alter_id": int(pr.get("alterId", 0) or 0),
            }
            ws = pr.get("ws-opts") or {}
            tr = _transport(net, str(ws.get("path", "/")), str((ws.get("headers") or {}).get("Host", "")),
                            sni, str((pr.get("grpc-opts") or {}).get("grpc-service-name", "")))
            if tr:
                ob["transport"] = tr
            t = _tls(bool(pr.get("tls")) or _truthy(pr.get("skip-cert-verify")) and False,
                     sni, _truthy(pr.get("skip-cert-verify")), str(pr.get("alpn", "") or ""),
                     str(pr.get("client-fingerprint", "")))
            if t:
                ob["tls"] = t
        elif kind == "vless":
            ob = {
                "type": "vless",
                "server": pr.get("server"),
                "server_port": int(pr.get("port", 0) or 0),
                "uuid": str(pr.get("uuid", "")),
            }
            if pr.get("flow"):
                ob["flow"] = str(pr.get("flow"))
            ws = pr.get("ws-opts") or {}
            tr = _transport(net, str(ws.get("path", "/")), str((ws.get("headers") or {}).get("Host", "")),
                            sni, str((pr.get("grpc-opts") or {}).get("grpc-service-name", "")))
            if tr:
                ob["transport"] = tr
            ro = pr.get("reality-opts") or {}
            t = _tls(bool(pr.get("tls")) or bool(ro), sni, _truthy(pr.get("skip-cert-verify")),
                     str(pr.get("alpn", "") or ""), str(pr.get("client-fingerprint", "")),
                     str(ro.get("public-key", "")), str(ro.get("short-id", "")))
            if t:
                ob["tls"] = t
        elif kind == "trojan":
            ob = {
                "type": "trojan",
                "server": pr.get("server"),
                "server_port": int(pr.get("port", 0) or 0),
                "password": str(pr.get("password", "")),
            }
            ws = pr.get("ws-opts") or {}
            tr = _transport(net, str(ws.get("path", "/")), str((ws.get("headers") or {}).get("Host", "")),
                            sni, str((pr.get("grpc-opts") or {}).get("grpc-service-name", "")))
            if tr:
                ob["transport"] = tr
            t = _tls(True, sni, _truthy(pr.get("skip-cert-verify")), str(pr.get("alpn", "") or ""),
                     str(pr.get("client-fingerprint", "")))
            if t:
                ob["tls"] = t
        elif kind in ("hysteria2", "hy2"):
            ob = {
                "type": "hysteria2",
                "server": pr.get("server"),
                "server_port": int(pr.get("port", 0) or 0),
                "password": str(pr.get("password", pr.get("auth", ""))),
            }
            t = _tls(True, sni, _truthy(pr.get("skip-cert-verify")))
            if t:
                ob["tls"] = t
            if pr.get("obfs"):
                obfs = {"type": str(pr.get("obfs"))}
                if pr.get("obfs-password"):
                    obfs["password"] = str(pr.get("obfs-password"))
                ob["obfs"] = obfs
        elif kind == "tuic":
            ob = {
                "type": "tuic",
                "server": pr.get("server"),
                "server_port": int(pr.get("port", 0) or 0),
                "uuid": str(pr.get("uuid", "")),
                "password": str(pr.get("password", "")),
            }
            if pr.get("congestion-controller"):
                ob["congestion_control"] = str(pr.get("congestion-controller"))
            if pr.get("udp-relay-mode"):
                ob["udp_relay_mode"] = str(pr.get("udp-relay-mode"))
            t = _tls(True, sni, _truthy(pr.get("skip-cert-verify")), str(pr.get("alpn", "") or ""))
            if t:
                ob["tls"] = t
        if ob and ob.get("server") and ob.get("server_port"):
            ob["tag"] = str(pr.get("name") or "node-%d" % (i + 1))
            nodes.append(ob)
    return nodes


PROXY_TYPES = {"shadowsocks", "vmess", "vless", "trojan", "hysteria2", "tuic", "socks", "http", "wireguard", "anytls", "shadowtls"}


def parse_subscription(text, name=""):
    """返回 (format, nodes, warning)。"""
    raw = text.strip()
    if not raw:
        return "empty", [], "订阅内容为空"
    obj = None
    try:
        obj = json.loads(raw)
    except Exception:
        obj = None
    if isinstance(obj, dict):
        if isinstance(obj.get("outbounds"), list):
            nodes = [o for o in obj["outbounds"] if isinstance(o, dict) and o.get("type") in PROXY_TYPES]
            for o in nodes:
                if not o.get("tag"):
                    o["tag"] = "node-%d" % (nodes.index(o) + 1)
            return "sing-box", nodes, ""
        if isinstance(obj.get("proxies"), list):
            return "clash", from_clash(obj["proxies"]), ""
    if raw and raw[0] in "{[":
        return "unknown-json", [], "无法识别的 JSON 结构"
    if "://" not in raw:
        try:
            decoded = _b64(raw)
        except (binascii.Error, ValueError):
            return "unknown", [], "无法识别的订阅内容"
        return parse_subscription(decoded, name)
    nodes = []
    idx = 0
    for line in re.split(r"[\r\n]+", raw):
        line = line.strip()
        if not line or "://" not in line:
            continue
        ob = parse_link(line, idx)
        if ob:
            nodes.append(ob)
            idx += 1
    if not nodes:
        return "links", [], "没有可解析的节点链接"
    return "links", nodes, ""


def dedupe_tags(nodes):
    seen = {}
    out = []
    for n in nodes:
        base = str(n.get("tag") or "node")
        base = re.sub(r"\s+", " ", base).strip() or "node"
        if base in RESERVED_TAGS:
            base = "n-" + base
        tag = base
        if tag in seen:
            seen[base] += 1
            tag = "%s-%d" % (base, seen[base])
        seen.setdefault(tag, 0)
        n["tag"] = tag
        out.append(n)
    return out


def fetch_subscription(url, ua=""):
    ua = ua or "sing-box/1.14.6"
    if not re.match(r"^https?://", url, re.I):
        raise ValueError("订阅地址必须是 http(s) 链接")
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=20) as r:
        body = r.read(MAX_SUB + 1)
    if len(body) > MAX_SUB:
        raise ValueError("订阅内容超过 4MB")
    return body.decode("utf-8", "replace")


def build_config(current_text, nodes, selector=True):
    """按拓扑生成配置：每国 urltest 分组 + 自动测速（选国家）+ AI/国内分流。"""
    try:
        cfg = json.loads(current_text) if current_text.strip() else {}
    except Exception:
        cfg = {}
    nodes = dedupe_tags(nodes)

    by_cc = {}
    for n in nodes:
        cc = _node_cc(n["tag"])
        if cc:
            by_cc.setdefault(cc, []).append(n["tag"])

    groups, country_groups = [], {}
    for cc, name, flag in COUNTRIES:
        if cc in by_cc:
            members = sorted(by_cc[cc], key=lambda t: (_rate_key(t), t))
            tag = "%s %s" % (flag, name)
            country_groups[cc] = tag
            groups.append({
                "type": "urltest", "tag": tag, "outbounds": members,
                "url": PROBE_URL, "interval": "1h", "tolerance": 50, "idle_timeout": "2h",
            })

    auto_members = [country_groups[c] for c, _, _ in COUNTRIES if c in country_groups]
    outbounds = list(nodes) + [{"type": "direct", "tag": "direct"}]
    final = "direct"
    if auto_members:
        outbounds.append({
            "type": "selector", "tag": GROUP_AUTO,
            "outbounds": auto_members, "default": auto_members[0],
        })
        outbounds.extend(groups)
        final = GROUP_AUTO
    cfg["outbounds"] = outbounds

    rules = [
        {"action": "sniff"},
        {"protocol": "dns", "action": "hijack-dns"},
        {"domain": ["localhost"], "action": "reject"},
        {"ip_cidr": ["127.0.0.0/8", "::1/128", "0.0.0.0/8"], "action": "reject"},
        {"domain_suffix": DOMESTIC_AI_DOMAINS, "outbound": "direct"},
        {"clash_mode": "关闭代理", "outbound": "direct"},
        {"clash_mode": "全局代理", "outbound": final},
    ]
    if "US" in country_groups:
        rules.append({"domain_suffix": AI_DOMAINS, "outbound": country_groups["US"]})
    rules += [
        {"rule_set": ["geosite-cn", "geoip-cn"], "outbound": "direct"},
        {"ip_is_private": True, "outbound": "direct"},
        {"rule_set": ["category-ads-all"], "action": "reject"},
        {"rule_set": ["geosite-telegram"], "outbound": final},
        {"outbound": final},
    ]
    cfg["route"] = {
        "auto_detect_interface": True,
        "rule_set": [
            _ruleset("geosite-telegram"), _ruleset("geosite-cn"),
            _ruleset("category-ads-all"), _ruleset("geoip-cn"),
        ],
        "default_domain_resolver": "remote",
        "rules": rules,
    }
    cfg["dns"] = {
        "servers": [
            {"type": "udp", "tag": "remote", "server": "1.1.1.1", "server_port": 53, "detour": final if auto_members else None},
            {"type": "https", "tag": "local", "server": "223.5.5.5"},
        ],
        "rules": [
            {"clash_mode": "全局代理", "server": "remote"},
            {"clash_mode": "关闭代理", "server": "local"},
            {"rule_set": ["geosite-cn"], "server": "local"},
            {"rule_set": ["geosite-telegram"], "server": "remote"},
        ],
        "final": "remote",
        "strategy": "ipv4_only",
    }
    return json.dumps(cfg, ensure_ascii=False, indent=2) + "\n"


def load_subs():
    try:
        with open(SUBS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def save_subs(items):
    tmp = SUBS_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(items, f, ensure_ascii=False, indent=2)
    os.replace(tmp, SUBS_FILE)


def collect_nodes(items):
    nodes, notes = [], []
    for it in items:
        try:
            text = fetch_subscription(it.get("url", ""), it.get("ua") or "")
            fmt, got, warn = parse_subscription(text, it.get("name", ""))
            if got:
                kept = [n for n in got if not (_rate(n.get("tag")) is not None and _rate(n.get("tag")) >= MAX_RATE)]
                dropped = len(got) - len(kept)
                nodes.extend(kept)
                note = "%s：%d 个节点（%s）" % (it.get("name") or it.get("url"), len(kept), fmt)
                if dropped:
                    note += "，剔除高倍率 %d 个" % dropped
                notes.append(note)
            else:
                notes.append("%s：%s" % (it.get("name") or it.get("url"), warn or "没有节点"))
        except Exception as exc:
            notes.append("%s：拉取失败 %s" % (it.get("name") or it.get("url"), exc))
    return nodes, notes



def handle(method, path, headers, body):
    """path 已剥掉网关前缀。返回 (status, headers, body) 或 None。"""
    if path == "/manage":
        return 302, [(b"Location", b"./manage/")], b""
    if path.startswith("/manage/"):
        sub = path[len("/manage/"):]
        if sub.startswith("api/"):
            return _api(method, sub[4:], headers, body)
        name = sub or "index.html"
        if ".." in name or name.startswith("/"):
            return _text(404, "not found")
        full = _safe(name)
        if not full or not os.path.isfile(full):
            return _text(404, "not found")
        ctype = b"text/html; charset=utf-8"
        if full.endswith(".css"):
            ctype = b"text/css; charset=utf-8"
        elif full.endswith(".js"):
            ctype = b"application/javascript; charset=utf-8"
        elif full.endswith(".png"):
            ctype = b"image/png"
        elif full.endswith(".svg"):
            ctype = b"image/svg+xml"
        with open(full, "rb") as f:
            return 200, [(b"Content-Type", ctype)], f.read()
    return None


def _payload(body):
    if not body:
        return {}
    try:
        return json.loads(body.decode("utf-8", "replace"))
    except Exception:
        return {}


def _api(method, action, headers, body):
    action = action.split("?")[0].strip("/")

    if action == "status":
        pid = _running()
        cfg = _read_config()
        try:
            node_count = len([o for o in json.loads(cfg).get("outbounds", []) if o.get("type") in PROXY_TYPES])
        except Exception:
            node_count = 0
        dash = os.path.join(VAR_DIR, "dashboard")
        backups = sorted(os.listdir(BACKUP_DIR)) if os.path.isdir(BACKUP_DIR) else []
        return _json(200, {
            "version": APP_VER,
            "running": bool(pid),
            "pid": pid,
            "uptime": _uptime(pid),
            "ports": _ports(),
            "proxyAuth": _proxy_auth(),
            "configFile": CONFIG_FILE,
            "nodeCount": node_count,
            "subsCount": len(load_subs()),
            "backupCount": len(backups),
            "backups": backups[-5:],
            "singboxVersion": _sb_version(),
            "installId": _install_id(),
            "paths": {
                "config": CONFIG_FILE,
                "data": VAR_DIR,
                "dashboard": dash,
                "backup": BACKUP_DIR,
                "cache": os.path.join(VAR_DIR, "cache.db"),
                "subscriptions": SUBS_FILE,
                "log": SB_LOG,
                "socket": os.path.join(APPDEST, "app.sock"),
            },
        })

    if action == "config":
        if method == "GET":
            return _json(200, {"path": CONFIG_FILE, "content": _read_config()})
        if method == "POST":
            data = _payload(body)
            text = data.get("content", "")
            ok, msg = check_config(text)
            if not ok:
                return _json(400, {"ok": False, "error": msg})
            old = _read_config()
            save_config(text)
            if data.get("reload", True):
                rok, rmsg = restart_singbox()
                if not rok:
                    save_config(old)
                    restart_singbox()
                    return _json(500, {"ok": False, "error": rmsg, "log": log_tail(30)})
                return _json(200, {"ok": True, "message": "已保存并重载：" + rmsg})
            return _json(200, {"ok": True, "message": "已保存（未重载）"})
        return _json(405, {"error": "method not allowed"})

    if action == "config/check" and method == "POST":
        text = _payload(body).get("content", "")
        ok, msg = check_config(text)
        return _json(200 if ok else 400, {"ok": ok, "message": msg})

    if action == "config/backups":
        items = []
        if os.path.isdir(BACKUP_DIR):
            for n in sorted(os.listdir(BACKUP_DIR)):
                if n.startswith("config-"):
                    items.append({"name": n, "size": os.path.getsize(os.path.join(BACKUP_DIR, n)),
                                  "mtime": int(os.path.getmtime(os.path.join(BACKUP_DIR, n)))})
        return _json(200, {"items": items[-30:]})

    if action == "config/restore" and method == "POST":
        name = os.path.basename(str(_payload(body).get("name", "")))
        full = os.path.join(BACKUP_DIR, name)
        if not name.startswith("config-") or not os.path.isfile(full):
            return _json(404, {"error": "备份不存在"})
        with open(full, "r", encoding="utf-8") as f:
            text = f.read()
        ok, msg = check_config(text)
        if not ok:
            return _json(400, {"error": "备份内容校验失败：" + msg})
        save_config(text)
        rok, rmsg = restart_singbox()
        return _json(200 if rok else 500, {"ok": rok, "message": rmsg, "content": text})

    if action == "restart" and method == "POST":
        ok, msg = restart_singbox()
        return _json(200 if ok else 500, {"ok": ok, "message": msg, "log": log_tail(30)})

    if action == "log" and method == "GET":
        return _json(200, {"content": log_tail(200)})

    if action == "sub/list" and method == "GET":
        return _json(200, {"items": load_subs()})

    if action == "sub/save" and method == "POST":
        data = _payload(body)
        items = data.get("items")
        if not isinstance(items, list):
            return _json(400, {"error": "items 必须是数组"})
        clean = []
        for it in items:
            if not isinstance(it, dict) or not str(it.get("url", "")).strip():
                continue
            clean.append({
                "name": str(it.get("name") or "")[:64],
                "url": str(it.get("url")).strip(),
                "ua": str(it.get("ua") or "")[:128],
                "enabled": bool(it.get("enabled", True)),
            })
        save_subs(clean)
        return _json(200, {"ok": True, "items": clean})

    if action in ("sub/fetch", "sub/apply") and method == "POST":
        data = _payload(body)
        items = data.get("items")
        if not isinstance(items, list) or not items:
            one = {"url": data.get("url", ""), "ua": data.get("ua", ""), "name": data.get("name", "")}
            items = [one]
        items = [it for it in items if isinstance(it, dict) and str(it.get("enabled", True))
                 and str(it.get("url", "")).strip()]
        if not items:
            return _json(400, {"error": "没有启用中的订阅"})
        nodes, notes = collect_nodes(items)
        if not nodes:
            return _json(400, {"error": "没有解析到节点", "notes": notes})
        if action == "sub/fetch":
            return _json(200, {
                "ok": True,
                "count": len(nodes),
                "notes": notes,
                "nodes": [{"tag": n["tag"], "type": n["type"], "server": n.get("server"),
                           "port": n.get("server_port")} for n in nodes],
            })
        text = build_config(_read_config(), nodes, data.get("selector", True))
        ok, msg = check_config(text)
        if not ok:
            return _json(400, {"ok": False, "error": "生成的配置校验失败：" + msg, "notes": notes})
        old = _read_config()
        save_config(text)
        rok, rmsg = restart_singbox()
        if not rok:
            save_config(old)
            restart_singbox()
            return _json(500, {"ok": False, "error": rmsg, "notes": notes, "log": log_tail(30)})
        return _json(200, {"ok": True, "count": len(nodes), "notes": notes, "message": "已导入并重载：" + rmsg,
                           "preview": [n["tag"] for n in nodes]})

    return _json(404, {"error": "unknown endpoint"})

def sync_ports_cli():
    """把配置里的入站/API 端口对齐到向导端口；有改动就先备份。"""
    targets = {
        "socks-in": os.environ.get("SOCKS_PORT", ""),
        "mixed-in": os.environ.get("MIXED_PORT", ""),
    }
    api_port = os.environ.get("API_PORT", "")
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception as exc:
        print("读取配置失败：%s" % exc)
        return 1
    changed = []
    for ob in cfg.get("inbounds", []) if isinstance(cfg.get("inbounds"), list) else []:
        want = targets.get(ob.get("tag", ""))
        if want and str(ob.get("listen_port")) != str(want):
            changed.append("%s: %s -> %s" % (ob.get("tag"), ob.get("listen_port"), want))
            ob["listen_port"] = int(want)
    services = cfg.get("services")
    if not isinstance(services, list):
        services = []
    api_sv = None
    for sv in services:
        if isinstance(sv, dict) and sv.get("type") == "api":
            api_sv = sv
            break
    if api_sv is None:
        api_sv = {"type": "api", "listen": "127.0.0.1"}
        services.append(api_sv)
        changed.append("新增 services/api")
    if api_port and str(api_sv.get("listen_port")) != str(api_port):
        changed.append("api: %s -> %s" % (api_sv.get("listen_port"), api_port))
        api_sv["listen_port"] = int(api_port)
    # 入站认证与 API 密钥（升级旧配置时自动补齐）
    puser = os.environ.get("PROXY_USER", "")
    ppass = os.environ.get("PROXY_PASS", "")
    asec = os.environ.get("API_SECRET", "")
    if puser and ppass:
        for ob in cfg.get("inbounds", []) if isinstance(cfg.get("inbounds"), list) else []:
            if ob.get("tag") in ("socks-in", "mixed-in"):
                users = ob.get("users")
                if not (isinstance(users, list) and users
                        and users[0].get("username") == puser
                        and users[0].get("password") == ppass):
                    changed.append("%s: 启用入站认证" % ob.get("tag"))
                    ob["users"] = [{"username": puser, "password": ppass}]
    if asec and api_sv.get("secret") != asec:
        changed.append("api: 设置随机密钥")
        api_sv["secret"] = asec
    # 默认路由拒绝访问回环地址（防止局域网设备经代理访问 NAS 本机服务）
    route = cfg.get("route")
    if not isinstance(route, dict):
        route = {}
        cfg["route"] = route
    rules = route.get("rules")
    if not isinstance(rules, list):
        rules = []
        route["rules"] = rules
    has_loop_reject = any(isinstance(r, dict) and r.get("action") == "reject"
                          and isinstance(r.get("ip_cidr"), list)
                          and "127.0.0.0/8" in r["ip_cidr"] for r in rules)
    if not has_loop_reject:
        pos = 0
        for r in rules:
            if isinstance(r, dict) and r.get("action") in ("sniff", "hijack-dns"):
                pos = rules.index(r) + 1
            else:
                break
        rules[pos:pos] = [
            {"domain": ["localhost"], "action": "reject"},
            {"ip_cidr": ["127.0.0.0/8", "::1/128", "0.0.0.0/8"], "action": "reject"},
        ]
        changed.append("route: 拒绝访问回环地址")
    dash = api_sv.get("dashboard")
    if not isinstance(dash, dict):
        dash = {}
        api_sv["dashboard"] = dash
    if dash.get("enabled") is not True:
        dash["enabled"] = True
        changed.append("api: 启用内置面板")
    want_path = os.path.join(VAR_DIR, "dashboard")
    if str(dash.get("path") or "") != want_path:
        dash["path"] = want_path
        changed.append("api: 面板路径 -> %s" % want_path)
    if api_sv.get("access_control_allow_private_network") is not True:
        api_sv["access_control_allow_private_network"] = True
        changed.append("api: 允许私有网络")
    cfg["services"] = services
    exp = cfg.get("experimental") if isinstance(cfg.get("experimental"), dict) else {}
    cache_cfg = exp.get("cache_file") if isinstance(exp.get("cache_file"), dict) else {}
    want_cache = os.path.join(VAR_DIR, "cache.db")
    if cache_cfg and str(cache_cfg.get("path") or "") != want_cache:
        changed.append("cache -> %s" % want_cache)
        cache_cfg["path"] = want_cache
    backend = cfg.get("route") if isinstance(cfg.get("route"), dict) else {}
    for rs in backend.get("rule_set", []) if isinstance(backend.get("rule_set"), list) else []:
        if not isinstance(rs, dict) or rs.get("type") != "local":
            continue
        base = os.path.basename(str(rs.get("path") or ""))
        if not base:
            continue
        target = os.path.join(APPDEST, "ruleset", base)
        if os.path.isfile(target) and str(rs.get("path") or "") != target:
            changed.append("ruleset %s -> %s" % (base, target))
            rs["path"] = target
    if not changed:
        return 0
    try:
        os.makedirs(BACKUP_DIR, exist_ok=True)
        shutil.copy2(CONFIG_FILE, os.path.join(BACKUP_DIR, "config-%s.json" % time.strftime("%Y%m%d-%H%M%S")))
    except OSError:
        pass
    tmp = CONFIG_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n")
    os.replace(tmp, CONFIG_FILE)
    print("端口已同步：" + "；".join(changed))
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "sync-ports":
        sys.exit(sync_ports_cli())
