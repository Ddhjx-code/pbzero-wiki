#!/usr/bin/env python3
"""通过本地 HTTP 代理（CONNECT 隧道）读 Gmail IMAP 收件箱。

本机直连 imap.gmail.com:993 会超时，必须走 127.0.0.1:7897 的 HTTP CONNECT
隧道再包 TLS。做法：IMAP4_SSL 子类覆盖 _create_socket。

用法：
    python3 scripts/check-inbox.py --query 'FROM "vgsources.com"' --days 30
    python3 scripts/check-inbox.py --subject "Phantom Blade Zero"
"""
import argparse
import base64
import imaplib
import socket
import ssl
import sys
from datetime import datetime, timedelta
from email import message_from_bytes
from email.header import decode_header, make_header
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRETS = ROOT / ".secrets" / "gmail.txt"

PROXY_HOST = "127.0.0.1"
PROXY_PORT = 7897


def load_creds(path: Path):
    conf = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        conf[k.strip().lower()] = v.strip()
    addr = conf.get("address") or conf.get("email") or conf.get("user")
    pwd = (conf.get("app_password") or conf.get("password") or "").replace(" ", "")
    if not addr or not pwd:
        sys.exit("凭据文件缺少 address= 或 app_password=")
    return addr, pwd


class ProxyIMAP4_SSL(imaplib.IMAP4_SSL):
    """先与代理建 TCP，发 CONNECT 建隧道，再在该 socket 上包 TLS。"""

    def __init__(self, host="", port=993, proxy_host=PROXY_HOST, proxy_port=PROXY_PORT, **kw):
        self._proxy = (proxy_host, proxy_port)
        super().__init__(host, port, **kw)

    def _create_socket(self, timeout):
        # IMAP4_SSL.__init__ 会调用 open() -> _create_socket()
        sock = socket.create_connection(self._proxy, timeout)
        target = f"{self.host}:{self.port}"
        req = (
            f"CONNECT {target} HTTP/1.1\r\n"
            f"Host: {target}\r\n"
            f"Proxy-Connection: keep-alive\r\n\r\n"
        )
        sock.sendall(req.encode())
        resp = b""
        while b"\r\n\r\n" not in resp:
            chunk = sock.recv(4096)
            if not chunk:
                raise OSError("代理在 CONNECT 阶段断开")
            resp += chunk
        status = resp.split(b"\r\n", 1)[0].decode("latin-1", "replace")
        if " 200 " not in status:
            raise OSError(f"代理 CONNECT 失败：{status}")
        ctx = ssl.create_default_context()
        return ctx.wrap_socket(sock, server_hostname=self.host)


def dec(raw):
    if raw is None:
        return ""
    try:
        return str(make_header(decode_header(raw)))
    except Exception:
        return str(raw)


def body_snippet(msg, limit=1200):
    text = ""
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain" and "attachment" not in str(
                part.get("Content-Disposition", "")
            ):
                try:
                    text += part.get_payload(decode=True).decode(
                        part.get_content_charset() or "utf-8", "replace"
                    )
                except Exception:
                    pass
    else:
        try:
            text = msg.get_payload(decode=True).decode(
                msg.get_content_charset() or "utf-8", "replace"
            )
        except Exception:
            text = str(msg.get_payload())
    text = " ".join(text.split())
    return text[:limit]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", default=None, help='IMAP SEARCH 条件，如 FROM "vgsources.com"')
    ap.add_argument("--days", type=int, default=30)
    ap.add_argument("--limit", type=int, default=20)
    ap.add_argument("--all-recent", action="store_true", help="不按发件人过滤，列最近邮件")
    a = ap.parse_args()

    addr, pwd = load_creds(SECRETS)
    print(f"登录 {addr} via 代理 {PROXY_HOST}:{PROXY_PORT}")
    M = ProxyIMAP4_SSL("imap.gmail.com", 993, timeout=40)
    try:
        M.login(addr, pwd)
        M.select("INBOX", readonly=True)
        since = (datetime.now() - timedelta(days=a.days)).strftime("%d-%b-%Y")

        if a.query:
            crit = f'(SINCE {since} {a.query})'
        else:
            crit = f"(SINCE {since})"
        typ, data = M.search(None, crit)
        if typ != "OK":
            print("SEARCH 失败:", typ, data)
            return
        ids = data[0].split()
        print(f"\n匹配 {len(ids)} 封（近 {a.days} 天，条件：{crit}）\n" + "=" * 78)

        for mid in ids[-a.limit:][::-1]:
            typ, md = M.fetch(mid, "(RFC822)")
            if typ != "OK":
                continue
            msg = message_from_bytes(md[0][1])
            print(f"日期   : {msg.get('Date')}")
            print(f"发件人 : {dec(msg.get('From'))}")
            print(f"收件人 : {dec(msg.get('To'))}")
            print(f"主题   : {dec(msg.get('Subject'))}")
            print(f"摘要   : {body_snippet(msg)}")
            print("-" * 78)
    finally:
        try:
            M.logout()
        except Exception:
            pass


if __name__ == "__main__":
    main()
