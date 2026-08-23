# GUIA NUVEM — STARK Online 24/7 em Qualquer Lugar

Este guia mostra como deixar o ecossistema STARK rodando **na nuvem, sempre online**, para que você o acesse de qualquer lugar do Brasil (ou do mundo) — de outro estado, do celular, de um hotel — usando apenas o navegador ou o terminal.

---

## O conceito: onde o "cérebro" mora

Hoje o STARK roda no seu computador. O limite é simples: **se o computador desliga, o Jarvis desliga**. Para ele "morar na nuvem", o programa precisa rodar em um servidor que fica ligado 24 horas por dia. Existem três caminhos, do mais simples ao mais completo.

| Caminho | Custo aprox. | O que você acessa de fora | Complexidade |
|---|---|---|---|
| **A. Servidor VPS (recomendado)** | R$ 20–80/mês | Terminal web + painel visual pelo navegador, de qualquer lugar | Média |
| **B. Always-on no seu PC** | R$ 0 (energia) | Acesso remoto via VPN/Tailscale ao seu próprio PC | Média |
| **C. Hybrid (VPS + seu PC)** | R$ 20–80/mês | O cérebro na nuvem; o "corpo" (casa, celular) nos seus dispositivos | Alta |

### Caminho A — VPS (servidor virtual privado): o Jarvis na nuvem de verdade

É a solução mais próxima do que você pediu: o ecossistema fica hospedado em um data center e você conversa com ele de qualquer dispositivo com internet.

**Passo 1 — Contrate um VPS.** Boas opções para o Brasil (baixa latência): [Hostinger VPS](https://www.hostinger.com.br/vps), [Locaweb](https://www.locaweb.com.br/), [Contabo](https://contabo.com/pt/) (mais barato, data centers na Europa/EUA). Escolha Ubuntu 24.04, 2 vCPU, 4 GB RAM.

**Passo 2 — Instale o STARK no servidor:**

```bash
ssh root@IP_DO_SEU_VPS
apt update && apt install -y python3-pip git
git clone https://seu-repositorio/stark_ecosystem.git   # ou copie via scp/zip
cd stark_ecosystem
pip install -r requirements.txt
python3 main.py setup                                   # configure DeepSeek/Ollama
```

**Passo 3 — Mantenha rodando 24/7 com systemd ou tmux:**

```bash
# Opção simples (tmux/screen):
tmux new -s stark
python3 main.py           # Ctrl+B, depois D para desacoplar

# Opção profissional (systemd — reinicia sozinho se cair):
# crie /etc/systemd/system/stark.service:
#   [Unit]
#   Description=STARK Ecosystem
#   After=network.target
#   [Service]
#   ExecStart=/usr/bin/python3 /root/stark_ecosystem/main.py
#   WorkingDirectory=/root/stark_ecosystem
#   Restart=always
#   RestartSec=5
sudo systemctl enable --now stark
```

**Passo 4 — Acesse de qualquer lugar.** Instale o **Tailscale** ([tailscale.com](https://tailscale.com)) no VPS **e** no seu PC/celular. Todos os seus dispositivos entram numa "rede privada mágica" — você acessa o Jarvis pelo IP interno dele de qualquer estado, sem expor portas à internet pública:

```bash
# No VPS e em cada dispositivo:
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
```

### Caminho B — Sempre ligado no seu PC (sem custo de servidor)

Se preferir que o STARK continue rodando na sua máquina Windows, o caminho é garantir que o PC nunca "suma" quando você sai:

1. **Tailscale** no PC e no celular — acesso remoto seguro de qualquer lugar, como se estivesse na sua rede local.
2. **Wake-on-LAN** — ligue o PC remotamente antes de usar (roteador + app Wake On Lan no celular).
3. **Configurações de energia** — desative o modo de suspensão (`powercfg /change standby-timeout-ac 0`).
4. **Acesso via celular** — use **Microsoft Remote Desktop** ou **RustDesk** para abrir o Windows de qualquer lugar e ver a interface J.A.R.V.I.S. rodando.

### Caminho C — Hybrid: cérebro na nuvem, corpo na sua casa

O mais poderoso: os **agentes rodam no VPS** (sempre online), e o SysOrchestrator controla sua casa e celular por onde estiver. O Home Assistant já expõe sua casa via internet (use o **Nabu Casa cloud** ou **Tailscale** na mesma rede). O Telegram envia comandos do celular para o Jarvis na nuvem, que age sobre sua casa.

Para comandar o Jarvis pelo celular de qualquer lugar, adicione o **bot de comandos do Telegram** — ele funciona como controle remoto natural:

```
STARK> ligue a luz da sala        (via Home Assistant)
STARK> varra minha rede           (via network_scan na rede do VPS ou VPN)
STARK> resumo do projeto X        (agentes executam e respondem no Telegram)
```

---

## Acesso web com painel visual (nível Tony Stark)

A partir da v4.2 (e refinado na v4.3 com pipeline enxuto de 7 estágios), o STARK roda como **API REST + WebSocket** nativa (`python main.py --web --port 8000`), o que transforma o VPS em um "Jarvis de bolso": do celular, de qualquer estado, você envia tarefas por HTTP e acompanha a execução dos **13 agentes** (Researcher → Architect → DevBuilder → OpsTester → CodeReviewer → DevOps → DocWriter → DataAnalyst → SecMaster → ForensicAnalyzer → MonitorAgent → IoTAgent → SysOrchestrator) em tempo real via WebSocket, com 12 estágios rastreáveis por tarefa, cancelamento e chat direto com agentes.

```bash
# No VPS, sempre online:
tmux new -s stark
python3 main.py --web --port 8000        # via Tailscale: http://IP_VPS:8000

# Do seu celular, em qualquer lugar:
curl -X POST http://IP_VPS:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"task": "auditoria de segurança do meu roteador"}'
```

Para o **painel visual com o círculo animado no navegador** (nível Tony Stark), a evolução natural é uma interface web (React/HTML) servida pelo próprio STARK — projeto adicional que posso construir em seguida, com o círculo animado em Canvas/SVG, chat ao vivo (WebSocket) e painel de agentes. A interface `jarvis_ui.py` continua disponível no PC onde o STARK está instalado.

---

## Limites legais que você precisa conhecer (importante)

Você mencionou fazer **perícia digital e verificar vulnerabilidades de sistemas de clientes**. Isso é trabalho legítimo e valioso, mas a linha entre perícia autorizada e crime é definida pela **autorização**:

| Situação | Legalidade no Brasil |
|---|---|
| Testar sistemas/networks **próprios** | Legal |
| Testar sistemas de **clientes com contrato/autorização por escrito** | Legal (com escopo definido — pentest contratado) |
| Testar sistemas de **terceiros sem autorização** | **Crime** — art. 154-A do Código Penal (Lei 12.737/2012, "Carolina Dieckmann"), agravado pela Lei 14.155/2021 |
| Interceptar comunicações alheias | **Crime** — art. 10, Lei 9.296/1996 |

Por isso o módulo de segurança do STARK **exige confirmação de autorização** antes de qualquer varredura externa, e os prompts dos agentes proíbem acesso a alvos não autorizados. Para seu trabalho com clientes, recomendo sempre um **contrato de pentest com escopo por escrito** — isso te protege legalmente e é o padrão da indústria. O relatório gerado pelos agentes já serve como documentação técnica do que foi feito, o que é excelente para laudos de perícia. Na v4.2, o **ForensicAnalyzer** é o agente dedicado a trabalhos forenses completos: análise de bancos SQLite, timeline de eventos, extração de dados e **laudo em PDF**.

---

*Guia preparado por Manus AI para o ecossistema STARK.*
