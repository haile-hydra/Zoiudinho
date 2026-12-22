#!/usr/bin/env python3
"""Diagnóstico do cérebro: mostra a mensagem de erro do Google, sem a chave."""
import json
import os
import urllib.error
import urllib.request

CONFIG = os.path.expanduser("~/.config/verbena-redmi/config.json")
with open(CONFIG, encoding="utf-8") as fh:
    cfg = json.load(fh)

key = cfg.get("api_key", "")
print(f"Modelo: {cfg.get('model')}")
print(f"Chave guardada: {len(key)} caracteres, começa por {key[:4]!r} (não mostro o resto)")

def call(path, payload=None):
    req = urllib.request.Request(
        cfg["base_url"].rstrip("/") + path,
        data=json.dumps(payload).encode() if payload else None,
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + key},
        method="POST" if payload else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, json.load(resp)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        try:
            body = json.dumps(json.loads(body), indent=2, ensure_ascii=False)
        except Exception:
            pass
        return exc.code, body

status, models = call("/models")
print(f"\nGET /models -> {status}")
if status == 200 and isinstance(models, dict):
    ids = [m.get("id", "") for m in models.get("data", [])]
    flash = [i for i in ids if "flash" in i]
    print("Modelos flash disponíveis:", ", ".join(flash[:12]) or "(nenhum)")
else:
    print(models)

status, reply = call("/chat/completions", {
    "model": cfg["model"],
    "messages": [{"role": "user", "content": "Diz oi em uma frase curta."}],
})
print(f"\nPOST /chat/completions -> {status}")
if status == 200 and isinstance(reply, dict):
    print("Resposta:", reply["choices"][0]["message"]["content"])
else:
    print(reply)
