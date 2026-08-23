# STARK ECOSYSTEM — J.A.R.V.I.S. Pessoal

Ecossistema autônomo de 3 agentes de inteligência artificial estilo **J.A.R.V.I.S.** do Tony Stark, projetado para operar diretamente no seu computador (Windows). Agora com **interface visual animada** (círculo que pulsa e vibra ao falar com você), **suporte a QUALQUER API de IA** (DeepSeek, Ollama, OpenAI, Groq, Gemini, ou qualquer endpoint customizado) e **módulo de perícia e segurança digital** para trabalhos legítimos.

---

## A Equipe

| Agente | Papel | Principais responsabilidades |
|---|---|---|
| **DevBuilder** | Arquiteto e Desenvolvedor | Cria código limpo, define arquitetura e padrões de design, implementa funcionalidades via terminal e delega testes ao OpsTester |
| **OpsTester** | Testador e Gerenciador de Workspace | Cria e executa suítes de testes (pytest etc.), organiza pastas e arquivos, monitora logs e bugs, faz commits semânticos |
| **SysOrchestrator** | Validador e Hub de Dispositivos | Valida o trabalho da equipe, executa comandos finais, controla a casa inteligente e notifica seu celular |

O fluxo autônomo padrão é: **você dá a ordem → DevBuilder desenvolve → OpsTester testa (e devolve ao DevBuilder em caso de falha, em loop até aprovação) → SysOrchestrator valida e apresenta o resumo executivo**.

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

O assistente pergunta qual provedor usar (incluindo "qualquer outra API"), pede a chave e o modelo, se você quer a voz J.A.R.V.I.S. e se deseja configurar o IoT.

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

Você também pode editar manualmente o arquivo `stark_config.json` que será criado na pasta:

```json
{
  "llm_provider": "deepseek",
  "deepseek_api_key": "sk-sua-chave-aqui",
  "ollama_model": "qwen2.5:7b",
  "use_voice": true,
  "shell": "cmd"
}
```

### 4. Iniciar o sistema

```bat
python main.py
```

Você verá o banner estilo J.A.R.V.I.S., o status do cérebro e da voz, e o prompt `STARK>`.

---

## Usando o terminal dos agentes

Digite qualquer tarefa em português e o time inteiro trabalha para você:

```
STARK> crie uma calculadora em Python com interface de terminal
STARK> organize a pasta Downloads, separando imagens, vídeos e documentos
STARK> monte uma API REST de cadastro de produtos com FastAPI
```

### Comandos especiais

| Comando | O que faz |
|---|---|
| `ajuda` | Mostra todos os comandos |
| `agente dev <tarefa>` | Envia direto só ao DevBuilder |
| `agente ops <tarefa>` | Envia direto só ao OpsTester |
| `agente sys <tarefa>` | Envia direto só ao SysOrchestrator |
| `ativar iot` | Liga o módulo Home Assistant |
| `desativar iot` | Desliga o módulo IoT |
| `ativar voz` / `desativar voz` | Liga/desliga a fala |
| `status` | Resumo do IoT e canais móveis configurados |
| `trocar-api <provedor>` | Troca o cérebro dos agentes na hora (deepseek, ollama, openai, groq, gemini, custom) |
| `vozes` | Lista as vozes disponíveis no Windows |
| `sair` | Encerra o programa |

### Teste rápido

```bat
python main.py test
```

Executa o fluxo completo (Dev → Ops → Sys) em uma tarefa de demonstração.

---

## Voz J.A.R.V.I.S. (masculina e feminina)

O módulo de voz usa o **SAPI do Windows**, que já vem com várias vozes instaladas (Daniel, David, Mark — masculinas; Zira, Maria — femininas). Mais vozes podem ser baixadas em *Configurações → Hora e idioma → Fala → Adicionar vozes*.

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

A janela exibe um **círculo azul que imita (pulsa) e vibra suavemente enquanto os agentes pensam e trabalham**, muda de cor conforme o agente ativo (DevBuilder=azul, OpsTester=verde, SysOrchestrator=dourado), mostra os pensamentos em tempo real e o resumo executivo ao final. A execução dos agentes roda em thread separada, então a animação nunca congela.

As vozes disponíveis no Windows (masculinas e femininas, via SAPI) são usadas na fala — escolha com `vozes` no terminal.

## Perícia e Segurança Digital (uso legítimo)

O SysOrchestrator traz ferramentas forenses e de pentest para trabalhos legítimos em **seus próprios dispositivos ou alvos com autorização expressa**:

| Ferramenta | Função |
|---|---|
| `network_scan` | Varredura Nmap (ping/standard/detailed/vuln) |
| `zap_quick_scan` | Teste de vulnerabilidades web com OWASP ZAP |
| `hash_file` / `hash_directory` | Hashes de integridade forense (md5/sha1/sha256/sha512) |
| `metadata_scan` | Metadados/EXIF de imagens e documentos (GPS, software, datas) |
| `file_carve` | File carving — recuperação de arquivos de dados brutos |
| `sec_tools_status` | Verifica nmap, exiftool, ZAP e strings instalados |

> **Atenção legal:** varreduras contra alvos sem autorização são crime no Brasil (art. 154-A do Código Penal, Lei 12.737/2012 "Carolina Dieckmann", agravada pela Lei 14.155/2021). O sistema exige confirmação de autorização (`authorization_ok=True`) em toda varredura externa. Para trabalhos com clientes, firme sempre um contrato de pentest com escopo definido por escrito — os relatórios dos agentes servem como documentação técnica do laudo.

Requisitos opcionais: instale [Nmap](https://nmap.org/), [OWASP ZAP](https://www.zaproxy.org/) e [ExifTool](https://exiftool.org/) para habilitar as ferramentas correspondentes. Veja também o `GUIA_NUVEM.md` para os limites legais detalhados e como hospedar o STARK 24/7 na nuvem.

## Ferramentas integradas ao time

Os três agentes compartilham ferramentas que agem de verdade no seu sistema:

| Categoria | Ferramentas |
|---|---|
| Terminal | Execução de comandos (cmd/PowerShell), com timeout e captura de logs |
| Arquivos | Criar, ler, listar, renomear e deletar — **toda exclusão gera backup automático em `.backup`** (regra de segurança do ecossistema) |
| Git | Status e commits semânticos automáticos (`feat:`, `fix:`, `refactor:`, `docs:`, `test:`, `chore:`) |
| Hardware | Monitoramento de CPU e RAM antes/durante tarefas pesadas |
| Segurança | Nmap, OWASP ZAP, hashing forense, metadados, file carving |
| IoT | Home Assistant: toggle, qualquer serviço, lista de entidades |
| Celular | Telegram, Pushover e ADB |

> **Segurança:** nenhuma tarefa termina sem a validação do SysOrchestrator, e nenhum arquivo é deletado sem cópia de segurança em `.backup`.

---

## Estrutura do projeto

```
stark_ecosystem/
├── main.py                  # Programa principal (terminal interativo + setup)
├── stark_config.json        # Sua configuração (gerado automaticamente)
├── requirements.txt         # Dependências
├── README.md                # Este arquivo
├── test_e2e.py              # Teste de ponta a ponta (opcional)
├── main.py                  # Programa principal (terminal interativo + setup)
├── jarvis_ui.py             # Interface visual (círculo animado + voz)
├── GUIA_NUVEM.md            # Hospedagem na nuvem 24/7 e limites legais
├── stark_config.json        # Sua configuração (gerado automaticamente)
├── requirements.txt         # Dependências
├── README.md                # Este arquivo
├── core/
│   ├── config.py            # Configuração central (qualquer provedor)
│   ├── llm_client.py        # Cliente de IA unificado
│   ├── agent_base.py        # Base de todos os agentes (loop de raciocínio)
│   └── voice.py             # Voz J.A.R.V.I.S. (SAPI Windows)
├── agents/
│   ├── devbuilder.py        # Agente 1 — Arquiteto e Desenvolvedor
│   ├── opstester.py         # Agente 2 — Testador e Gerenciador
│   └── sysorchestrator.py   # Agente 3 — Validador e Hub de Dispositivos
└── tools/
    ├── system_tools.py      # Terminal, arquivos, Git, CPU/RAM
    ├── security_tools.py    # Nmap, ZAP, hashes, metadados, file carving
    └── iot_tools.py         # Home Assistant, Telegram, Pushover, ADB
```

---

## Personalizando o nível "Tony Stark"

- **Trocar modelo Ollama:** `ollama pull llama3.1` e ajuste `"ollama_model": "llama3.1"`.
- **Trocar o cérebro na hora:** `STARK> trocar-api groq` (ou openai, gemini, ollama, custom).
- **Apontar para qualquer API:** `llm_provider: "custom"` + `custom_base_url`, `custom_model`, `custom_api_key`.
- **Mudar velocidade da fala:** ajuste `"voice_speed"` na config.
- **Trocar IDE de trabalho:** os agentes aceitam comandos como `code projeto` (VS Code) ou `cursor .` (Cursor) via `run_command`.
- **Novas ferramentas:** adicione entradas no dicionário `tools` do agente desejado — a base `agent_base.py` já sabe listar e executar.
- **Logs em outro idioma ou tom:** edite os `SYSTEM_PROMPT` de cada agente em `agents/`.

---

*Projeto criado por Manus AI — ecossistema de agentes autônomos estilo J.A.R.V.I.S.*
