#!/usr/bin/env python3
"""Liga o cérebro Gemini à Verbena do Redmi.

Pede a chave sem mostrá-la na tela, grava config.json com permissão 600
e faz uma pergunta de teste. A chave nunca sai deste aparelho, exceto
nas chamadas à API do Google.
"""
import getpass
import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
# Pasta privada do Termux: Downloads é armazenamento partilhado do Android,
# onde chmod 600 não protege e outras apps com acesso a ficheiros podem ler.
CONFIG_DIR = os.path.expanduser("~/.config/verbena-redmi")
CONFIG = os.path.join(CONFIG_DIR, "config.json")
LEGACY = os.path.join(ROOT, "config.json")

print("Cola a tua chave do Google AI Studio (não aparece na tela):")
key = getpass.getpass("Chave: ").strip()
if not key:
    raise SystemExit("Sem chave, sem cérebro. Nada foi gravado.")

cfg = {
    "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
    "model": "gemini-3.5-flash-lite",
    "api_key": key,
}
os.makedirs(CONFIG_DIR, mode=0o700, exist_ok=True)
with open(CONFIG, "w", encoding="utf-8") as fh:
    json.dump(cfg, fh)
os.chmod(CONFIG, 0o600)
print("Chave gravada na pasta privada do Termux (~/.config/verbena-redmi, chmod 600).")
if os.path.exists(LEGACY):
    os.remove(LEGACY)
    print("Apaguei o config.json antigo de Downloads (partilhado) por segurança.")

import server  # noqa: E402

try:
    reply = server.ai_chat([{"role": "user", "content": "Diz oi pro Halisson em uma frase curta."}])
    print("Teste do cérebro:", reply)
    print("Funcionou. Arranca com: python server.py")
except Exception as exc:
    print("O teste falhou:", type(exc).__name__, exc)
    print("Confere se a chave está certa e se o projeto tem nível grátis ativo.")
