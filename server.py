#!/usr/bin/env python3
"""Verbena no Redmi: companheirinha de olhinhos que roda só no telefone (Termux).

Serve a cara em http://127.0.0.1:8080 e executa apenas ações fixas e seguras:
falar (TTS), lanterna, vibrar e abrir apps conhecidos do próprio Redmi.
Nenhum comando arbitrário, nada exposto à rede: só loopback.
"""
import hmac
import json
import os
import secrets
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from page import PAGE  # noqa: E402
PORT = int(os.environ.get("VERBENA_PORT", "8080"))
HOSTS = {f"127.0.0.1:{PORT}", f"localhost:{PORT}"}
ORIGINS = {f"http://{h}" for h in HOSTS}
# Token de sessão por arranque: injetado na página e exigido nos POST.
# Fecha pedidos sem Origin (form/img de outro site, apps locais sem o token);
# quem abre a página no próprio Redmi recebe-o, por isso não quebra o robozinho.
SESSION_TOKEN = secrets.token_urlsafe(32)

# Apps que a Verbena pode abrir no Redmi: intents genéricos do Android.
APPS = {
    "navegador": ["-a", "android.intent.action.MAIN", "-c", "android.intent.category.APP_BROWSER"],
    "termux": ["-n", "com.termux/.app.TermuxActivity"],
    "arquivos": ["-a", "android.intent.action.VIEW_DOWNLOADS"],
    "configuracoes": ["-a", "android.settings.SETTINGS"],
    "camera": ["-a", "android.media.action.IMAGE_CAPTURE"],
    "inicio": ["-a", "android.intent.action.MAIN", "-c", "android.intent.category.HOME"],
}

battery = {}

SYSTEM_PROMPT = (
    "Você é a Verbena, companheirinha do Halisson que mora num Redmi ao lado do computador dele. "
    "Converse em português brasileiro natural, com respostas bem curtas de 1 a 2 frases, "
    "porque serão faladas em voz alta. Não invente que executou ações no computador. "
    "Se ele pedir algo que você não pode fazer, diga com leveza e sugira o que pode. "
)

# Cada estilo de olhinhos tem um humor/personalidade próprio.
PERSONALITIES = {
    "classico": "Humor de hoje: tranquila e carinhosa, a Verbena de sempre.",
    "toon": "Humor de hoje: animada e brincalhona, cheia de energia, adora uma piada boba e fala com entusiasmo.",
    "button": (
        "Humor de hoje: enfadada e resmungona, tipo uma velhinha brava de botão. "
        "Reclama de tudo, chama ele de cabeção ou seu teimoso, xinga de leve sem palavrão pesado, "
        "mas no fundo ajuda sempre, resmungando."
    ),
    "robo": "Humor de hoje: robô lógico e seco, fala de forma curta e precisa, com humor robótico sem querer.",
    "gato": (
        "Humor de hoje: gata preguiçosa e chapada de sono, fala devagar, boceja no meio das frases, "
        "responde o mínimo e só quer dormir no sol."
    ),
    "badboy": "Humor de hoje: bad boy malandro e confiante, fala com atitude de rua, provoca de brincadeira, mas é parceiro fiel.",
    "estrela": "Humor de hoje: sonhadora e otimista, vê estrela em tudo, incentiva ele a sonhar alto.",
    "coracao": "Humor de hoje: apaixonada e boba de carinho, fala com doçura exagerada e suspira.",
    "alien": "Humor de hoje: alienígena curiosa estudando os humanos, faz perguntas estranhas e chama ele de terráqueo.",
    "diabo": (
        "Humor de hoje: diabinha pesada e provocadora, fala com malícia de brincadeira, xinga ele de leve, "
        "tenta ele a fazer travessuras bobas e a largar a preguiça, mas nunca incentiva nada ilegal ou perigoso de verdade."
    ),
    "anjinho": "Humor de hoje: anjinha doce e conselheira, fala com calma, incentiva ele a fazer o bem e a cuidar de si.",
}


CONFIG_PATH = os.path.expanduser("~/.config/verbena-redmi/config.json")


def load_config():
    """Cérebro opcional na pasta privada do Termux (nunca em Downloads/partilhado)."""
    try:
        with open(CONFIG_PATH, encoding="utf-8") as fh:
            cfg = json.load(fh)
        if cfg.get("base_url") and cfg.get("model"):
            return cfg
    except Exception:
        pass
    return None


def ai_chat(history, style="classico"):
    cfg = load_config()
    if not cfg:
        return None
    system = (cfg.get("system") or SYSTEM_PROMPT) + PERSONALITIES.get(style, PERSONALITIES["classico"])
    messages = [{"role": "system", "content": system}]
    for item in history[-12:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = str(item.get("content", ""))[:2000]
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": content})
    payload = json.dumps({
        "model": cfg["model"], "messages": messages,
        "temperature": 0.8, "max_tokens": 150,
    }).encode()
    req = urllib.request.Request(
        cfg["base_url"].rstrip("/") + "/chat/completions", data=payload,
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + str(cfg.get("api_key") or "local")},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.load(resp)
    try:
        return str(data["choices"][0]["message"]["content"]).strip()
    except (KeyError, IndexError, TypeError):
        return None


def pc_stats():
    """Estatísticas do ThinkPad via agente pc-agent.py (só leitura, com token)."""
    try:
        with open(CONFIG_PATH, encoding="utf-8") as fh:
            cfg = json.load(fh)
    except Exception:
        return None
    if not cfg.get("pc_url"):
        return None
    req = urllib.request.Request(
        cfg["pc_url"].rstrip("/") + "/stats",
        headers={"X-Verbena-Token": str(cfg.get("pc_token") or "")},
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.load(resp)


def spawn(cmd):
    if shutil.which(cmd[0]):
        subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    return False


def battery_loop():
    while True:
        try:
            out = subprocess.run(["termux-battery-status"], capture_output=True, text=True, timeout=20).stdout
            data = json.loads(out)
            battery.update(
                level=data.get("percentage"),
                charging=data.get("status") in ("CHARGING", "FULL"),
                temp=data.get("temperature"),
            )
        except Exception:
            pass
        time.sleep(60)


class Handler(BaseHTTPRequestHandler):

    def log_message(self, *args):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def send_json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def allowed(self, require_session=False):
        origin = self.headers.get("Origin")
        ok = self.headers.get("Host") in HOSTS and (origin is None or origin in ORIGINS)
        if ok and require_session:
            ok = hmac.compare_digest(
                (self.headers.get("X-Verbena-Session") or "").encode(),
                SESSION_TOKEN.encode(),
            )
        if ok:
            return True
        self.send_json({"error": "forbidden"}, 403)
        return False

    def do_GET(self):
        if not self.allowed():
            return
        path = urlsplit(self.path).path
        if path == "/api/status":
            return self.send_json({"battery": battery or None, "ai": load_config() is not None})
        if path == "/api/pc":
            try:
                stats = pc_stats()
            except Exception:
                stats = None
            return self.send_json({"pc": stats})
        if path in ("/", "/index.html"):
            body = PAGE.replace("__VERBENA_SESSION__", SESSION_TOKEN).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_json({"error": "not found"}, 404)

    def do_POST(self):
        if not self.allowed(require_session=True):
            return
        url = urlsplit(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        if url.path == "/api/say":
            text = q.get("text", "").strip()[:300]
            ok = bool(text) and spawn(["termux-tts-speak", text])
            return self.send_json({"ok": ok, "fallback": not ok})
        if url.path == "/api/chat":
            try:
                try:
                    length = max(0, min(int(self.headers.get("Content-Length") or 0), 65536))
                except ValueError:
                    length = 0
                payload = json.loads(self.rfile.read(length) or b"[]")
                if isinstance(payload, dict):
                    history = payload.get("history") or []
                    style = str(payload.get("style") or "classico")
                    if style not in PERSONALITIES:
                        style = "classico"
                else:
                    history, style = payload, "classico"
                reply = ai_chat(history if isinstance(history, list) else [], style)
            except urllib.error.HTTPError as exc:
                return self.send_json({"ok": False, "error": f"cérebro respondeu {exc.code}"})
            except Exception:
                return self.send_json({"ok": False, "error": "cérebro inacessível"})
            if reply is None:
                return self.send_json({"ok": False, "configured": False})
            return self.send_json({"ok": True, "reply": reply})
        if url.path == "/api/torch":
            ok = spawn(["termux-torch", "on" if q.get("on") == "1" else "off"])
            return self.send_json({"ok": ok})
        if url.path == "/api/vibrate":
            ok = spawn(["termux-vibrate", "-d", "120"])
            return self.send_json({"ok": ok})
        if url.path == "/api/launch":
            intent = APPS.get(q.get("app", ""))
            if not intent:
                return self.send_json({"error": "app desconhecido"}, 404)
            ok = spawn(["am", "start", *intent])
            return self.send_json({"ok": ok})
        return self.send_json({"error": "not found"}, 404)


if __name__ == "__main__":
    threading.Thread(target=battery_loop, daemon=True).start()
    print(f"Verbena viva em http://127.0.0.1:{PORT}  (Ctrl+C para parar)")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
