#!/usr/bin/env python3
import json
import os
import socket
import socketserver
import sys
import threading

UPSTREAM_HOST = "127.0.0.1"
UPSTREAM_PORT = int(os.environ.get("API_PORT", "9091"))
PREFIX = os.environ.get("GATEWAY_PREFIX", "/app/singbox").rstrip("/")
SOCKET_PATH = os.environ.get("GATEWAY_SOCKET_PATH") or os.path.join(os.environ.get("TRIM_APPDEST", "."), "app.sock")
TCP_LISTEN = os.environ.get("PROXY_LISTEN", "")
LOCAL_PREFIX = "/manage"
MAX_LOCAL_BODY = 4 * 1024 * 1024
CONFIG_FILE = os.environ.get("CONFIG_FILE", "/vol1/@appshare/sing-box/config.json")
_SECRET_CACHE = {"mtime": None, "secret": ""}


def api_secret():
    """读取当前配置的 services/api.secret（网关内代理自动补齐鉴权，公网直连仍校验 secret）。"""
    try:
        mtime = os.path.getmtime(CONFIG_FILE)
    except OSError:
        return ""
    if _SECRET_CACHE["mtime"] != mtime:
        secret = ""
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as fh:
                cfg = json.load(fh)
            for sv in cfg.get("services") or []:
                if isinstance(sv, dict) and sv.get("type") == "api":
                    secret = str(sv.get("secret") or "")
                    break
        except Exception:
            secret = ""
        _SECRET_CACHE["mtime"] = mtime
        _SECRET_CACHE["secret"] = secret
    return _SECRET_CACHE["secret"]


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import manage
except Exception as _exc:
    manage = None
    sys.stderr.write("manage module unavailable: %r\n" % (_exc,))


def read_headers(sock):
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = sock.recv(65536)
        if not chunk:
            return None, b""
        data += chunk
        if len(data) > 65536:
            return None, b""
    head, _, rest = data.partition(b"\r\n\r\n")
    return head, rest


def read_body(sock, headers, rest):
    try:
        length = int(dict((k.lower(), v) for k, v in headers).get(b"content-length", b"0") or 0)
    except (ValueError, TypeError):
        length = 0
    if length <= 0:
        return b""
    if length > MAX_LOCAL_BODY:
        return None
    body = rest
    while len(body) < length:
        chunk = sock.recv(min(65536, length - len(body)))
        if not chunk:
            break
        body += chunk
    return body[:length]


def send_local(sock, status, headers, body):
    reason = {200: "OK", 302: "Found", 400: "Bad Request", 404: "Not Found",
              405: "Method Not Allowed", 500: "Internal Server Error", 502: "Bad Gateway"}.get(status, "OK")
    head = "HTTP/1.1 %d %s\r\n" % (status, reason)
    out = [(b"Content-Length", str(len(body)).encode()), (b"Connection", b"close"),
           (b"Cache-Control", b"no-store")]
    out.extend(headers)
    for k, v in out:
        head += "%s: %s\r\n" % (k.decode("latin1"), v.decode("latin1"))
    sock.sendall(head.encode("latin1") + b"\r\n" + body)


class Handler(socketserver.BaseRequestHandler):
    def handle(self):
        upstream = None
        try:
            self.request.settimeout(120)
            head, rest = read_headers(self.request)
            if not head:
                return
            lines = head.split(b"\r\n")
            parts = lines[0].decode("latin1").split(" ")
            if len(parts) < 3:
                return
            method, target, version = parts[0], parts[1], parts[2]
            headers = []
            for line in lines[1:]:
                if b":" in line:
                    k, v = line.split(b":", 1)
                    headers.append((k.strip(), v.strip()))
            hmap = {k.lower(): v for k, v in headers}
            upgrade = hmap.get(b"upgrade", b"").lower() == b"websocket"
            path = target
            if path.startswith(PREFIX):
                path = path[len(PREFIX):]
            if path in ("", "/"):
                loc = PREFIX + "/manage/"
                self.request.sendall(
                    ("HTTP/1.1 302 Found\r\nLocation: %s\r\nContent-Length: 0\r\nConnection: close\r\n\r\n" % loc).encode("latin1")
                )
                return
            local_path = path.split("?", 1)[0]
            if manage is not None and (local_path == LOCAL_PREFIX or local_path.startswith(LOCAL_PREFIX + "/")):
                body = read_body(self.request, headers, rest) if method in ("POST", "PUT") else b""
                if body is None:
                    send_local(self.request, 400, [(b"Content-Type", b"text/plain")], b"body too large")
                    return
                result = manage.handle(method, local_path, headers, body)
                if result is None:
                    send_local(self.request, 404, [(b"Content-Type", b"text/plain")], b"not found")
                    return
                status, out_headers, out_body = result
                send_local(self.request, status, out_headers, out_body)
                return
            out_headers = []
            for k, v in headers:
                if k.lower() == b"connection" and not upgrade:
                    continue
                out_headers.append((k, v))
            if not upgrade:
                out_headers.append((b"Connection", b"close"))
            has_auth = any(k.lower() == b"authorization" and v.strip() for k, v in headers)
            if not has_auth:
                secret = api_secret()
                if secret:
                    out_headers.append((b"Authorization", b"Bearer " + secret.encode("utf-8")))
            upstream = socket.create_connection((UPSTREAM_HOST, UPSTREAM_PORT), timeout=10)
            req = ("%s %s %s\r\n" % (method, path, version)).encode("latin1")
            for k, v in out_headers:
                req += k + b": " + v + b"\r\n"
            req += b"\r\n"
            upstream.sendall(req)
            if rest:
                upstream.sendall(rest)
            self.request.settimeout(None)
            upstream.settimeout(60)
            head_buf = b""
            while b"\r\n\r\n" not in head_buf:
                chunk = upstream.recv(65536)
                if not chunk:
                    break
                head_buf += chunk
                if len(head_buf) > 65536:
                    break
            upstream.settimeout(None)
            if b"\r\n\r\n" in head_buf:
                h, _, body_rest = head_buf.partition(b"\r\n\r\n")
                if not upgrade and b"x-accel-buffering" not in h.lower():
                    h += b"\r\nX-Accel-Buffering: no"
                self.request.sendall(h + b"\r\n\r\n")
                if body_rest:
                    self.request.sendall(body_rest)
            elif head_buf:
                self.request.sendall(head_buf)
            stop = threading.Event()

            def pump(src, dst):
                try:
                    while not stop.is_set():
                        data = src.recv(65536)
                        if not data:
                            break
                        dst.sendall(data)
                except Exception:
                    pass
                finally:
                    stop.set()
                    try:
                        dst.shutdown(socket.SHUT_WR)
                    except Exception:
                        pass

            thread = threading.Thread(target=pump, args=(self.request, upstream), daemon=True)
            thread.start()
            pump(upstream, self.request)
        except Exception:
            pass
        finally:
            try:
                if upstream is not None:
                    upstream.close()
            except Exception:
                pass
            try:
                self.request.close()
            except Exception:
                pass


class ThreadingUnixServer(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True

    def get_request(self):
        request, _ = super().get_request()
        return request, ("local", 0)


class ThreadingTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    if os.path.exists(SOCKET_PATH):
        os.unlink(SOCKET_PATH)
    server = ThreadingUnixServer(SOCKET_PATH, Handler)
    os.chmod(SOCKET_PATH, 0o660)
    if TCP_LISTEN:
        host, _, port = TCP_LISTEN.rpartition(":")
        tcp = ThreadingTCPServer((host or "127.0.0.1", int(port)), Handler)
        threading.Thread(target=tcp.serve_forever, daemon=True).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
