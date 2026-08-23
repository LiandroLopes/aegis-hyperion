# STARK ECOSYSTEM v4 — J.A.R.V.I.S. Pessoal

Ecossistema autônomo de **13 agentes de inteligência artificial** estilo **J.A.R.V.I.S.** do Tony Stark, projetado para operar diretamente no seu computador (Windows). Inclui **interface visual animada** (círculo que pulsa e vibra ao falar com você), **suporte a QUALQUER API de IA** (DeepSeek, Ollama, OpenAI, Groq, Gemini, ou qualquer endpoint customizado), **módulo de perícia e segurança digital** com agente dedicado, e **API REST + WebSocket** para controle remoto pelo navegador ou celular.

A versão **4.2** traz a equipe completa de **13 agentes especialistas** — do pesquisador web ao perito forense digital — além de **function calling nativo**, **human-in-the-loop**, **gestão automática de contexto**, **três motores de voz** (sistema, neural gratuita edge-tts ou API externa), **Web API com fila de tarefas e WebSocket**, **memória de longo prazo** e **dois modos de navegação web** (isolado ou com seu navegador real).

---

## A Equipe

| Agente | Papel | Principais responsabilidades |
|---|---|---|
| **Researcher** | Pesquisador Web | Acionado antes de decisões: investiga documentações, compara alternativas em tabelas, levanta CVEs públicos e boas práticas, compila `PESQUISA.md` com fontes citadas |
| **Architect** | Projetista de Soluções | Acionado antes do código: requisitos, arquitetura (SOLID, patterns), estrutura de pastas, fluxos de dados e critérios de aceitação em `ARQUITETURA.md` |
| **DevBuilder** | Mestre Engenheiro (nível NASA/MIT) | Constrói o código com engenharia de elite: código limpo, documentado e testável, execução via terminal |
| **OpsTester** | Testador e Gerenciador de Workspace | Suítes de testes (pytest etc.), organização de arquivos, monitoramento de logs e bugs, commits semânticos, loop de correção até aprovação |
| **SecMaster** | Segurança, Cripto e Perícia Digital | Chamado **sob demanda**: análise estática de código, criptografia AES-256, hashing forense, metadados/EXIF, varreduras e file carving |
| **CodeReviewer** | Revisor de Código | Revisa código linha a linha, checa dependências vulneráveis, sugere melhorias de segurança e desempenho |
| **DocWriter** | Redator de Documentação | Redige README, manuais, relatórios executivos e documentação técnica a partir do trabalho da equipe |
| **DataAnalyst** | Analista de Dados | Processa CSV/JSON/planilhas, gera estatísticas, gráficos e insights executivos |
| **DevOpsAgent** | Engenheiro de DevOps | Pipelines CI/CD, builds, empacotamento, Docker e deploy automatizado |
| **ForensicAnalyzer** | Perito Forense Digital | Análise de evidências digitais: SQLite e bancos de dados, timeline de eventos, extração de dados e laudo em PDF |
| **MonitorAgent** | Monitor Proativo | Inspeções agendadas de recursos, processos, portas e serviços — avisa antes dos problemas |
| **IoTAgent** | Integrador Casa/Celular | Home Assistant, Telegram e ADB (celular Android) — automação residencial e notificações |
| **SysOrchestrator** | Validador e Hub de Dispositivos | Valida o trabalho da equipe, executa comandos finais, navega na web, controla a casa inteligente e notifica seu celular |

O fluxo autônomo padrão para tarefas de construção é: **você dá a ordem → Architect projeta a solução → DevBuilder desenvolve → OpsTester testa (e devolve ao DevBuilder em caso de falha, em loop até aprovação) → SysOrchestrator valida e apresenta o resumo executivo**. Quando a tarefa envolve levantamento de informações, o **Researcher** investiga a web antes do Architect. Os agentes especialistas entram **sob demanda** quando o orquestrador detecta palavras-chave (ex.: *auditoria/vulnerabilidade/pentest/perícia* → SecMaster; *forense/timeline/evidência* → ForensicAnalyzer; *monitorar/agendar* → MonitorAgent; *casa/luz/telegram/celular* → IoTAgent) — ou podem ser acionados manualmente: `auditoria <alvo>`, `forense <arquivo>`, `monitor <recursos>`, `iot <dispositivo>` ou `agente <devops|doc|data|review|forensic|monitor|iot|sec> <tarefa>`.

---

## O que há de novo na v4.2

| Recurso | O que mudou |
|---|---|
| **Function calling nativo** | Agentes usam o schema de ferramentas nativo da API (OpenAI Tools) quando o modelo suporta — menos erros de parsing e mais eficiência. Fallback automático para o método JSON em modelos que não suportam. |
| **Human-in-the-loop (HITL)** | Ações sensíveis — exclusão de arquivos, comandos destrutivos (`rm -rf`, `del /f`), varreduras externas sem confirmação de autorização — exigem sua aprovação antes de executar. Ative/desative com `ativar hitl` / `desativar hitl`. |
| **Gestão de contexto** | Histórico limitado a uma janela deslizante (40 mensagens) com sumarização automática dos resultados longos — evita estourar o contexto em modelos locais menores (7B/8B). |
| **SecMaster** | Agente dedicado a segurança, criptografia (AES-256-CBC) e perícia digital (hashes, metadados, análise estática de vulnerabilidades de código). |
| **DevBuilder nível NASA/MIT** | Prompt elevado a engenharia de software de elite: SOLID, patterns, validações, documentação e testes obrigatórios. |
| **API REST + WebSocket (fila)** | `python main.py --web` expõe o orquestrador em `http://localhost:8000` com fila de tarefas em background, 12 estágios rastreáveis por tarefa, cancelamento, endpoint de chat, relatório de tokens e eventos em tempo real via WebSocket. |
| **Três motores de voz** | Voz do sistema (SAPI Windows / espeak, grátis), voz neural gratuita do edge-tts (pt-BR-AntonioNeural, qualidade de estúdio, sem API) ou qualquer API TTS externa compatível com OpenAI (`tts_engine = auto/edge/sapi/custom`). |
| **Tolerância a Rate Limit** | Retry automático com backoff exponencial (3 tentativas) quando o provedor atinge o limite — mensagens de erro claras em português. |
| **Memória de longo prazo** | SQLite (`.stark_memory.db`): os agentes registram decisões passadas e as recuperam em tarefas futuras (`memória` / `esquecer`). |
| **4 agentes novos** | CodeReviewer, DocWriter, DataAnalyst e DevOpsAgent complementam a equipe de construção de software. |
| **3 agentes especialistas** | ForensicAnalyzer (perícia digital com laudo em PDF), MonitorAgent (monitoramento agendado) e IoTAgent (casa inteligente, Telegram e Android/ADB). |
| **Relatórios padronizados** | `PESQUISA.md` (Researcher) e `ARQUITETURA.md` (Architect) seguem formato profissional: objetivo, decisões, riscos e critérios de validação. |
| **Contador de tokens** | Consumo exibido a cada rodada (`[TOKENS]`) + comando `tokens` com total por agente e total geral da sessão. |
| **Navegação em 2 modos** | Navegador isolado (padrão, limpo) ou seu Chrome real com logins salvos — alterne com `navegar com meu navegador` / `navegar isolado`. |

---

## O que há de novo na v4.3

| Recurso | O que mudou |
|---|---|
| **"Prompt Perfeito" (refinamento automático)** | Antes de qualquer tarefa, o SysOrchestrator expande seu pedido em linguagem natural em uma **Especificação Refinada** com 4 seções: Objetivo Principal, Requisitos Técnicos e Funcionais (Clean Code, SOLID, tratamento de erros), Entradas e Saídas Esperadas e Critérios de Aceitação para Testes. Essa especificação é entregue ao Architect e ao DevBuilder — menos ambiguidade, resultados mais precisos. |
| **Pipeline enxuto padrão** | Tarefas de programação agora rodam apenas 7 estágios: SysOrchestrator (refina) → Architect (ARQUITETURA.md) → DevBuilder (código) → OpsTester (pytest com loop de correção até aprovar) → CodeReviewer (qualidade, REVIEW.md) → SecMaster (static_code_analysis + parecer de segurança) → SysOrchestrator (resumo final). |
| **Execução sob demanda** | Researcher, DevOpsAgent, DocWriter, DataAnalyst, ForensicAnalyzer, MonitorAgent e IoTAgent **não rodam no fluxo padrão** — economia de tokens. Acione pelo prefixo `agente research <tarefa>`, `agente devops <tarefa>`, `agente doc <tarefa>`, `agente data <tarefa>`, `agente forensic <tarefa>`, `agente monitor <tarefa>` ou `agente iot <tarefa>` (CLI), ou pelo parâmetro `agent=` na API web. |
| **Robustez extra de provedor** | Detecção de créditos esgotados / requisições recusadas pelo gateway, respostas vazias (sem escolhas) e provedores sem suporte a function calling — com mensagens claras em português e fallback automático para o modo JSON via prompt. |

---

## Instalação (Windows)

### 1. Pré-requisitos

- **Python 3.10+** instalado ([python.org](https://www.python.org/downloads/)) — marque "Add to PATH" na instalação.
- **Git** instalado ([git-scm.com](https://git-scm.com/)) — necessário para commits semânticos.
- **Um provedor de IA** (veja a seção abaixo).

### 2. Baixar e instalar as dependências

```bat
cd C:\Users\SeuNome\stark_ecosystem
pip install -r requirements.txt
```

### 3. Escolher o cérebro dos agentes

O sistema funciona com **qualquer API de IA**, com atalhos prontos e modo customizado:

| Opção | Como funciona | Custo |
|---|---|---|
| **DeepSeek (online)** | Crie uma chave em [platform.deepseek.com](https://platform.deepseek.com/) | Pago por uso (barato) |
| **Ollama (offline)** | Baixe o [Ollama](https://ollama.com/), depois `ollama pull qwen2.5:7b` | Gratuito |
| **OpenAI (online)** | ChatGPT via API | Pago por uso |
| **Groq (online)** | Ultrarrápido (Llama, Mixtral, DeepSeek) | Gratuito com limites |
| **Gemini (online)** | Google AI Studio | Gratuito com limites |
| **Qualquer outra** | Basta a URL do endpoint + chave + nome do modelo | Varia |

Para configurar rapidamente, rode:

```bat
python main.py setup
```

O assistente pergunta qual provedor usar (incluindo "qualquer outra API"), pede a chave e o modelo, se você quer a voz J.A.R.V.I.S., o **human-in-the-loop** e se deseja configurar o IoT.

Para trocar o cérebro **na hora, sem reiniciar**, use no terminal:

```
STARK> trocar-api groq
STARK> trocar-api ollama
STARK> trocar-api custom
```

No modo `custom`, aponte para qualquer endpoint OpenAI-compatível no `stark_config.json`:

```json
{
  "llm_provider": "custom",
  "custom_base_url": "https://api.do-seu-provedor.com/v1",
  "custom_model": "nome-do-modelo",
  "custom_api_key": "sua-chave"
}
```

### 4. Iniciar o sistema

```bat
python main.py              :: terminal interativo
python main.py --ui         :: interface visual (círculo animado + voz)
python main.py --web        :: API REST + WebSocket em http://localhost:8000
```

---

## Usando o terminal dos agentes

Digite qualquer tarefa em português e o time inteiro trabalha para você:

```
STARK> crie uma calculadora em Python com interface de terminal
STARK> organize a pasta Downloads, separando imagens, vídeos e documentos
STARK> faça uma auditoria de segurança do arquivo app.py
STARK> criptografe o documento secreto.pdf
```

### Comandos especiais

| Comando | O que faz |
|---|---|
| `ajuda` | Mostra todos os comandos |
| `agente res <tarefa>` | Envia direto só ao Researcher |
| `agente arc <tarefa>` | Envia direto só ao Architect |
| `agente dev <tarefa>` | Envia direto só ao DevBuilder |
| `agente ops <tarefa>` | Envia direto só ao OpsTester |
| `agente sec <tarefa>` | Envia direto só ao SecMaster |
| `agente review <tarefa>` | Envia direto só ao CodeReviewer |
| `agente doc <tarefa>` | Envia direto só ao DocWriter |
| `agente data <tarefa>` | Envia direto só ao DataAnalyst |
| `agente devops <tarefa>` | Envia direto só ao DevOpsAgent |
| `agente forensic <tarefa>` | Envia direto só ao ForensicAnalyzer |
| `agente monitor <tarefa>` | Envia direto só ao MonitorAgent |
| `agente iot <tarefa>` | Envia direto só ao IoTAgent |
| `agente sys <tarefa>` | Envia direto só ao SysOrchestrator |
| `pesquisa <tarefa>` | Aciona o Researcher (levantar dados na web) |
| `arquitetura <tarefa>` | Aciona o Architect (projetar a solução) |
| `auditoria <arquivo/pasta>` | Aciona o SecMaster para auditoria completa |
| `criptografia <arquivo>` | Aciona o SecMaster para cifrar/decifrar (AES-256) |
| `navegar com meu navegador` | Agentes usam seu Chrome real (logins salvos) |
| `navegar isolado` | Volta ao navegador limpo (padrão) |
| `tokens` | Consumo de tokens por agente e total geral da sessão |
| `ativar iot / voz / hitl` | Liga módulos opcionais |
| `desativar iot / voz / hitl` | Desliga módulos |
| `status` | Resumo do IoT e canais móveis configurados |
| `trocar-api <provedor>` | Troca o cérebro na hora (deepseek, ollama, openai, groq, gemini, custom) |
| `vozes` | Lista as vozes disponíveis no Windows |
| `sair` | Encerra o programa |

### Teste rápido

```bat
python main.py test
```

Executa o fluxo completo (Architect → Dev → Ops → Sys) em uma tarefa de demonstração.

---

## API REST + WebSocket (controle remoto)

Inicie com `python main.py --web --port 8000` e você ganha uma API completa:

| Endpoint | Função |
|---|---|
| `GET /api/status` | Estado do sistema, provedor e agentes |
| `POST /api/tasks` | Envia uma tarefa (corpo: `{"task": "...", "agent": "dev"\|"forensic"\|null, "hitl": true}`) |
| `GET /api/tasks` | Lista tarefas recentes |
| `GET /api/tasks/{id}` | Detalhes, resultado e status por estágio (12 estágios rastreáveis) |
| `POST /api/tasks/{id}/cancel` | Cancela tarefa em execução ou na fila |
| `POST /api/chat` | Chat direto com um agente (corpo: `{"message": "...", "agent": "sys"}`) |
| `WS /ws/events` | Eventos em tempo real (pensamentos, ações, conclusão) |

Exemplo:

```bash
curl -X POST http://localhost:8000/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"task": "crie um script que renomeie fotos pela data"}'
```

Com isso você pode montar um painel web ou app no celular que controla o STARK — veja o guia em `GUIA_NUVEM.md` para expor isso com segurança (Tailscale/HTTPS) e deixar o sistema acessível de qualquer lugar.

---

## Voz J.A.R.V.I.S. (masculina e feminina)

O módulo de voz funciona com **três motores** (configurável em `tts_engine` no `stark_config.json` ou no setup `python main.py setup`):

| Motor | O que usa | Custo |
|---|---|---|
| **sapi** | Vozes do sistema: SAPI5 no Windows (Daniel, David, Mark, Zira, Maria) ou espeak no Linux | Grátis, já instalado |
| **edge** | Vozes neurais da Microsoft via edge-tts (`pt-BR-AntonioNeural`, `pt-BR-FranciscaNeural` etc.) | Grátis, sem API key |
| **custom** | Qualquer API TTS externa compatível com OpenAI (`/audio/speech`): OpenAI, ElevenLabs etc. | Depende do provedor |

O modo padrão (`auto`) usa a voz neural gratuita quando disponível e recai para a voz do sistema. Mais vozes SAPI podem ser baixadas em *Configurações → Hora e idioma → Fala → Adicionar vozes*.

Para escolher uma voz, edite no `stark_config.json` ou peça direto no terminal:

```
STARK> vozes
```

O sistema lista todas as vozes disponíveis; os nomes podem ser adicionados à configuração de voz. A velocidade da fala é ajustável em `voice_speed`.

> No Linux o módulo usa o `espeak-ng` como fallback automático — não há erro, apenas outro timbre.

---

## IoT: Casa Inteligente (Home Assistant)

O módulo vem **desativado por padrão**. Para ativá-lo:

1. No Home Assistant: *Perfil → Tokens de longa duração → Criar token*.
2. Cole a URL (`http://homeassistant.local:8123`) e o token no `stark_config.json` (ou no `setup`).
3. Diga no terminal dos agentes: `ativar iot`.

Depois disso, os agentes podem executar comandos como "ligue a luz da sala", "aumente o ar-condicionado para 23 graus" ou "pisque a luz verde quando o build terminar". Você também pode usar os gatilhos automáticos: o SysOrchestrator liga/desliga dispositivos como parte de um processo (ex.: alerta no celular se um deploy falhar).

Entidades (luzes, tomadas, sensores) são listadas automaticamente com a ferramenta `ha_list_entities`.

---

## Notificações no celular

Três canais são suportados — escolha o que preferir, todos opcionais:

| Canal | Como configurar |
|---|---|
| **Telegram** | Crie um bot em [@BotFather](https://t.me/BotFather), cole o token e seu chat ID em `stark_config.json` |
| **Pushover** | App com alertas sonoros; cole `pushover_token` e `pushover_user` na config |
| **ADB (Android)** | Ative a depuração USB/sem fio no celular e defina `adb_device` (ex.: `192.168.1.50:5555`) |

Com qualquer canal configurado, o SysOrchestrator envia automaticamente alertas em erros críticos e avisos de conclusão de tarefas longas ("Seu build terminou, senhor").

---

## Interface Visual J.A.R.V.I.S. (nível Tony Stark)

Além do modo terminal, o STARK possui uma interface visual em `jarvis_ui.py`:

```bat
python main.py --ui
```

A janela exibe um **círculo azul que imita (pulsa) e vibra suavemente enquanto os agentes pensam e trabalham**, muda de cor conforme o agente ativo (DevBuilder=azul, OpsTester=verde, SecMaster=vermelho, SysOrchestrator=dourado), mostra os pensamentos em tempo real e o resumo executivo ao final. A execução dos agentes roda em thread separada, então a animação nunca congela.

---

## Perícia e Segurança Digital (uso legítimo)

O **SecMaster** é o agente dedicado à segurança, criptografia e perícia digital, com ferramentas para trabalhos legítimos em **seus próprios dispositivos ou alvos com autorização expressa**:

| Ferramenta | Função |
|---|---|
| `static_code_analysis` | Análise estática: SQL injection, shell injection, secrets expostos, HTTPS ausente |
| `network_scan` | Varredura Nmap (ping/standard/detailed/vuln) |
| `zap_quick_scan` | Teste de vulnerabilidades web com OWASP ZAP |
| `encrypt_file` / `decrypt_file` | Criptografia AES-256-CBC com senha (PBKDF2) |
| `hash_file` / `hash_directory` | Hashes de integridade forense (md5/sha1/sha256/sha512) |
| `metadata_scan` | Metadados/EXIF de imagens e documentos (GPS, software, datas) |
| `file_carve` | File carving — recuperação de arquivos de dados brutos |
| `sec_tools_status` | Verifica nmap, exiftool, ZAP e strings instalados |

> **Atenção legal:** varreduras contra alvos sem autorização são crime no Brasil (art. 154-A do Código Penal, Lei 12.737/2012 "Carolina Dieckmann", agravada pela Lei 14.155/2021). O sistema exige confirmação de autorização (`authorization_ok=True`) em toda varredura externa, e com o **human-in-the-loop** ativado (padrão) ações destrutivas pedem sua aprovação antes de executar. Para trabalhos com clientes, firme sempre um contrato de pentest com escopo definido por escrito — os relatórios dos agentes servem como documentação técnica do laudo.

Requisitos opcionais: instale [Nmap](https://nmap.org/), [OWASP ZAP](https://www.zaproxy.org/) e [ExifTool](https://exiftool.org/) para habilitar as ferramentas correspondentes. Veja também o `GUIA_NUVEM.md` para os limites legais detalhados e como hospedar o STARK 24/7 na nuvem.

---

## Ferramentas integradas ao time

| Categoria | Ferramentas |
|---|---|
| Terminal | Execução de comandos (cmd/PowerShell), com timeout, cwd e captura de logs |
| Arquivos | Criar, ler, listar, renomear e deletar — **toda exclusão gera backup automático em `.backup`** |
| Git | Status e commits semânticos automáticos (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`) |
| Hardware | Monitoramento de CPU e RAM antes/durante tarefas pesadas |
| Segurança | Análise estática, Nmap, OWASP ZAP, criptografia AES-256, hashing forense, metadados, file carving |
| IoT | Home Assistant: toggle, qualquer serviço, lista de entidades |
| Celular | Telegram, Pushover e ADB |

> **Segurança:** nenhuma tarefa termina sem a validação do SysOrchestrator, nenhum arquivo é deletado sem cópia de segurança em `.backup`, e com o HITL ativado (padrão) toda ação sensível exige sua confirmação.

---

## Estrutura do projeto

```
stark_ecosystem/
├── main.py                  # Programa principal (terminal + setup + modos --web/--ui)
├── web_api.py               # API REST + WebSocket (FastAPI)
├── jarvis_ui.py             # Interface visual (círculo animado + voz)
├── GUIA_NUVEM.md            # Hospedagem na nuvem 24/7 e limites legais
├── requirements.txt         # Dependências
├── core/
│   ├── config.py            # Configuração central (qualquer provedor, hitl, native tools)
│   ├── llm_client.py        # Cliente de IA unificado
│   ├── agent_base.py        # Base dos agentes: function calling nativo + HITL + contexto
│   └── voice.py             # Voz J.A.R.V.I.S. (SAPI Windows)
├── agents/
│   ├── devbuilder.py        # Mestre Engenheiro (nível NASA/MIT)
│   ├── opstester.py         # Testador e Gerenciador
│   ├── secmaster.py         # Segurança, Cripto e Perícia Digital
│   └── sysorchestrator.py   # Validador e Hub de Dispositivos
└── tools/
    ├── system_tools.py      # Terminal, arquivos, Git, CPU/RAM
    ├── security_tools.py    # Análise estática, Nmap, ZAP, cripto, hashes, metadados, carving
    └── iot_tools.py         # Home Assistant, Telegram, Pushover, ADB
```

---

## Personalizando o nível "Tony Stark"

- **Trocar modelo Ollama:** `ollama pull llama3.1` e ajuste `"ollama_model": "llama3.1"`.
- **Trocar o cérebro na hora:** `STARK> trocar-api groq` (ou openai, gemini, ollama, custom).
- **Apontar para qualquer API:** `llm_provider: "custom"` + `custom_base_url`, `custom_model`, `custom_api_key`.
- **Desativar function calling nativo** (para modelos locais antigos): `"use_native_tools": false`.
- **Ajustar janela de contexto:** edite `MAX_HISTORY` e `MAX_RESULT_CHARS` em `core/agent_base.py`.
- **Mudar velocidade da fala:** ajuste `"voice_speed"` na config.
- **Trocar IDE de trabalho:** os agentes aceitam comandos como `code projeto` (VS Code) ou `cursor .` (Cursor) via `run_command`.
- **Novas ferramentas:** adicione entradas no dicionário `tools` do agente desejado — a base `agent_base.py` já sabe listar, chamar com tolerância a argumentos e executar.
- **Logs em outro idioma ou tom:** edite os `SYSTEM_PROMPT` de cada agente em `agents/`.

---

*Projeto criado por Manus AI — ecossistema de agentes autônomos estilo J.A.R.V.I.S.*
