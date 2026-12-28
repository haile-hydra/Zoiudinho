# Verbena no Redmi (só no celular)

Companheirinha de olhinhos que roda **só no Redmi**, dentro do Termux.
Sem PC, sem ponte, sem conta, sem chave de API.

## O que ela faz

- Olhinhos animados que piscam, seguem o dedo e reagem ao toque
- Relógio, data e bateria/temperatura do Redmi
- Fala em português (TTS do Termux:API, ou voz do Chrome)
- Escuta comandos simples pelo botão de microfone:
  “que horas são”, “bateria”, “lanterna”, “conta uma piada”,
  “abre o Termux”, “abre a câmera”, “boa noite”, “acorda”
- Botões na tela para os comandos principais
- Mantém a tela acesa enquanto estiver aberta

## Segurança

- Servidor só em `127.0.0.1:8080` (loopback): nada exposto à rede
- Só ações fixas: falar, lanterna, vibrar e abrir apps conhecidos
- Nenhum comando arbitrário, nenhuma senha, nenhum dado sai do telefone
  (o reconhecimento de voz do Chrome pode usar o serviço do Google)

## Instalar no Redmi

Pré-requisitos: Termux e Termux:API do F-Droid, Python e termux-api
instalados (`pkg install python termux-api`), bateria do Termux sem
restrições e permissão de microfone para o Chrome.

1. Baixa `verbena-redmi.zip` no Redmi e extrai em Downloads.
2. No Termux:

```bash
cd ~/storage/downloads/verbena-redmi
python server.py
```

Se `~/storage` não existir, roda `termux-setup-storage` uma vez e aceita
a permissão. Se a pasta extraída tiver outro nome, entra nela com `cd`.

3. No Chrome do Redmi abre `http://127.0.0.1:8080`, menu ⋮ →
   **Adicionar ao ecrã principal**, e abre pelo ícone para ficar tela cheia.
4. Para parar: Ctrl+C no Termux.

## Cérebro de conversa (opcional)

Sem cérebro, ela entende comandos simples. Para conversar de verdade,
roda `python configurar-cerebro.py`: ele grava a configuração em
`~/.config/verbena-redmi/config.json`, na pasta privada do Termux
(nunca em Downloads, que é partilhado), com `base_url`, `model` e
`api_key` de um serviço
compatível com a API da OpenAI (por exemplo Gemini, ou Ollama no
ThinkPad em `http://IP_DO_PC:11434/v1`).

- A chave fica só nesse arquivo no Redmi: não mandes a chave no chat,
  não publiques o `config.json`; o script já o grava com `chmod 600`.
- Com cérebro na nuvem, o texto da conversa sai do telefone para esse
  serviço. Com Ollama no ThinkPad, fica em casa, mas o PC tem de estar
  ligado e a ouvir na rede local.

## Limites honestos

- Sem `config.json`, ela não conversa como IA: entende comandos simples.
- Não controla o PC. Isso seria a fase 2, com uma ponte segura.
- Se o Android matar o Termux em segundo plano, ela dorme junto:
  bateria sem restrições ajuda.

## Informações do computador (v3/v3.1, opcional)

A Verbena continua no Redmi; um agente só de leitura (`pc-agent.py`)
roda no Windows do ThinkPad (não na WSL) e mostra CPU, RAM, disco C:
e tempo ligado na rede de casa, porta 8766, com token.

1. No ThinkPad, extrai o ZIP em Downloads e roda no PowerShell:
   `cd $HOME\Downloads\verbena-redmi` e depois
   `& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" pc-agent.py`
   Ele mostra o token; deixa a janela aberta.
   **Firewall (obrigatório):** o agente escuta em `0.0.0.0:8766` em HTTP
   claro, ou seja, o token viaja legível na rede local. Limita a porta
   à rede privada de casa — no PowerShell como administrador, uma vez:

   ```powershell
   New-NetFirewallRule -DisplayName "Verbena pc-agent 8766" -Direction Inbound -Protocol TCP -LocalPort 8766 -Profile Private -RemoteAddress LocalSubnet -Action Allow
   ```

   Se o Windows perguntar ao arrancar o agente, permite só em **redes
   privadas** (desmarca públicas). Nunca abras a porta 8766 no router
   (sem port-forward) nem corras o agente em Wi-Fi público. Opcional,
   para escutar só no IP de casa do PC: `$env:VERBENA_PC_BIND="192.168.x.x"`
   antes de arrancar. Para trocar o token: apaga `pc-agent-token.txt`
   ao lado do script, reinicia o agente e volta a correr o
   `configurar-pc.py` no Redmi.
2. No Redmi, extrai o mesmo ZIP e roda `python configurar-pc.py`:
   Enter aceita o IP guardado, cola o token (pode colar a linha
   inteira "Token para colar no Redmi: ...").
3. A v3.1 testa antes de gravar: se der 403 (token diferente do agente
   a correr), nada é gravado e dá para colar outra vez na mesma
   execução. Só grava quando o teste passa.
4. Depois `python server.py` e recarrega a página: aparece a linha
   verde do computador. PC desligado = a linha some, ela continua viva.


## v4: painel velocímetro

- Desliza o dedo para a esquerda no Redmi (ou toca em **Painel**, ou diz
  "mostra o painel") para ver velocímetros de CPU, GPU, RAM e disco do
  ThinkPad, mais rede, bateria do PC e tempo ligado, ao vivo a cada 2 s.
- Desliza para a direita (ou toca em **Olhinhos**) para voltar à cara.
- A GPU é lida dos contadores do Windows; se o ThinkPad não entregar a
  leitura, o velocímetro mostra `--` com o nome da placa.
- Para a v4 completa, atualiza os dois lados: no Redmi extrai o ZIP e
  roda `python server.py`; no ThinkPad extrai o mesmo ZIP por cima da
  pasta e reinicia o `pc-agent.py` (o token continua o mesmo).
- A voz ficou um pouco mais rápida e as respostas do cérebro mais curtas.
