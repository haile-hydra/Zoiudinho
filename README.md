![Zoiudinho](capa.png)

# Zoiudinho 👀

Um celular Android antigo transformado em companheirinho de bancada:
olhinhos animados que piscam, seguem o dedo, reagem ao toque, falam
português e conversam — tudo rodando **dentro do próprio celular**,
no Termux, sem servidor na nuvem.

Nasceu de um Redmi Note 8 encostado na gaveta. Em vez de virar lixo
eletrônico, virou o Zoiudinho: relógio, companhia e painel do PC ao
lado do setup.

## O que ele faz

- **Olhinhos trocáveis**: 11 estilos em 7 cores — botão na tela ou
  comando de voz ("troca os olhinhos", "troca a cor"). A escolha
  fica guardada no aparelho.
- **Cada olhinho tem um humor**: clássico tranquilo, Toon animado,
  Button enfadado, robô lógico, gato preguiçoso, Bad Boy malandro,
  estrela sonhadora, coração apaixonado, alien curioso, diabo
  provocador e anjinho doce. A personalidade muda junto com os
  olhos na conversa com a IA.
- Olhos que piscam, seguem o dedo e mudam com o humor (feliz,
  sonolenta à noite, ouvindo você).
- Relógio, data, bateria e temperatura do celular.
- Voz em português e comandos simples: "que horas são", "bateria",
  "lanterna", "conta uma piada", "abre o Termux", "boa noite".
- **Cérebro opcional**: conversa de verdade com qualquer API
  compatível com OpenAI (ex.: Gemini ou Ollama local). A chave fica
  só na pasta privada do Termux, nunca no repositório.
- **Painel do PC opcional**: velocímetros de CPU, GPU, RAM e disco
  do computador, via um agente só de leitura com token na rede de
  casa. Desliza o dedo para trocar entre olhinhos e painel. Quatro
  temas tecnológicos: neon, corrida, terminal hacker e holograma,
  trocáveis por botão ou voz ("troca o painel").

## Como rodar

Pré-requisitos no celular: Termux e Termux:API (F-Droid),
`pkg install python termux-api`, bateria do Termux sem restrições.

```bash
cd Zoiudinho
python server.py
```

Depois abre `http://127.0.0.1:8080` no Chrome do celular.
Guia completo, incluindo cérebro e painel do PC, em
[COMO-USAR.md](COMO-USAR.md).

## Segurança

- O servidor escuta só em `127.0.0.1:8080` (loopback): nada exposto
  à rede.
- Só ações fixas: falar, lanterna, vibrar e abrir apps conhecidos.
  Nenhum comando arbitrário.
- Chave de API e token do PC ficam em
  `~/.config/verbena-redmi/config.json` (pasta privada do Termux,
  `chmod 600`), fora do repositório — o `.gitignore` protege isso.
- Os POST do servidor exigem um token de sessão gerado a cada
  arranque e injetado na página: pedidos sem `Origin` (formulário ou
  imagem de outro site) levam 403.
- O agente do PC (`pc-agent.py`) é só de leitura e exige token
  (comparado com `hmac.compare_digest`), mas escuta em `0.0.0.0:8766`
  em HTTP claro — o token viaja legível na rede local. Só rede de
  casa: firewall do Windows apenas no perfil **privado**, limitado à
  sub-rede local (regra pronta no [COMO-USAR.md](COMO-USAR.md)),
  nunca port-forward no router nem rede pública. Para apertar mais,
  `VERBENA_PC_BIND=<IP LAN do PC>` escuta só nessa interface.

## Arquivos

| Arquivo | O que é |
|---|---|
| `server.py` | Servidor local no Termux (só biblioteca padrão) |
| `page.py` | A cara: olhinhos, painel, voz e comandos |
| `configurar-cerebro.py` | Liga o cérebro de conversa (opcional) |
| `testar-cerebro.py` | Testa a configuração do cérebro |
| `pc-agent.py` | Agente só de leitura no PC Windows (opcional) |
| `configurar-pc.py` | Liga o celular ao agente do PC |
| `config.example.json` | Exemplo de configuração, sem segredos |

Feito pelo Halisson ([@haile-hydra](https://github.com/haile-hydra))
com a Verbena, sua assistente e supervisora de segurança. 🐉
