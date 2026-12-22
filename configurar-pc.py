#!/usr/bin/env python3
"""Liga a Verbena do Redmi ao agente de estatísticas do ThinkPad (v3.1).

Diferença para a v3: testa ANTES de gravar. Se o token estiver errado
(403) ou o PC não responder, nada é gravado e a configuração anterior
fica intacta — dá para tentar outra vez na mesma execução, sem
redigitar o IP. Também aceita colar a linha inteira do pc-agent
("Token para colar no Redmi: ...") e limpa espaços/aspas da colagem.
A chave do cérebro nunca é tocada.
"""
import getpass
import json
import os
import re
import urllib.error
import urllib.request

CONFIG = os.path.expanduser("~/.config/verbena-redmi/config.json")
try:
    with open(CONFIG, encoding="utf-8") as fh:
        cfg = json.load(fh)
except Exception:
    cfg = {}

guardado = str(cfg.get("pc_url") or "")
m = re.search(r"http://([^:/]+)", guardado)
ip_padrao = m.group(1) if m else "192.168.1.50"

ip = input(f"IP do ThinkPad na rede de casa [{ip_padrao}]: ").strip() or ip_padrao
ip = re.sub(r"^https?://", "", ip).split("/")[0].split(":")[0].strip()


def limpar_token(bruto):
    """Aceita o token puro ou a linha inteira mostrada pelo pc-agent."""
    texto = bruto.strip().strip(chr(34)).strip(chr(39))
    if ":" in texto:
        texto = texto.rsplit(":", 1)[-1].strip()
    return re.sub(r"\s+", "", texto)


def testar(ip, token):
    req = urllib.request.Request(
        f"http://{ip}:8766/stats",
        headers={"X-Verbena-Token": token},
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.load(resp)


while True:
    token = limpar_token(getpass.getpass("Token do pc-agent (não aparece na tela): "))
    if not token:
        raise SystemExit("Sem token, nada foi gravado. A configuração anterior ficou como estava.")
    if len(token) != 32:
        print(f"Aviso: esse token tem {len(token)} caracteres; o do pc-agent tem 32. "
              "Provavelmente a cópia veio incompleta ou com coisa a mais.")
    try:
        stats = testar(ip, token)
    except urllib.error.HTTPError as exc:
        if exc.code == 403:
            print("403: o Redmi alcançou o ThinkPad, mas esse token não é o do agente "
                  "que está a correr agora. Nada foi gravado.")
            print("Copia o token da janela onde o pc-agent.py está a correr neste momento "
                  "e cola outra vez aqui (Enter vazio para desistir).")
            continue
        print(f"O agente respondeu {exc.code}. Nada foi gravado.")
        continue
    except Exception as exc:
        print(f"Não consegui falar com o ThinkPad em {ip}:8766 ({type(exc).__name__}).")
        print("Confere: pc-agent.py a correr no Windows, mesmo Wi-Fi, firewall só em rede privada. "
              "Nada foi gravado; tenta outra vez ou Enter vazio para desistir.")
        continue
    break

cfg["pc_url"] = f"http://{ip}:8766"
cfg["pc_token"] = token
os.makedirs(os.path.dirname(CONFIG), mode=0o700, exist_ok=True)
with open(CONFIG, "w", encoding="utf-8") as fh:
    json.dump(cfg, fh)
os.chmod(CONFIG, 0o600)
print("Teste do PC:", stats)
print("Ligação ao PC guardada. Arranca com: python server.py")
