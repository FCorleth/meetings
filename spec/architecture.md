# Arquitetura do Sistema — `meetings`

Este documento define a arquitetura técnica do **meetings**, alinhada às regras da constituição do produto em [product.md](file:///Users/fabiocorleth/Documents/meetings/spec/product.md).

---

## 1. Stack Tecnológica

| Camada               | Tecnologia                                                               | Responsabilidade                                                                                          |
| :------------------- | :----------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------- |
| **Repositório**      | Monorepo (`apps/desktop`, `apps/api`, `packages/shared`)                 | Código unificado e contratos compartilhados (eventos WebSocket e DTOs)                                    |
| **App Desktop**      | **Electron** (Main + Preload) + **Next.js** (Renderer) + **TanStack Query** | Janela principal (onboarding, histórico, configurações), estado assíncrono/cache de requisições HTTP e janela flutuante _overlay always-on-top_ |
| **UI & Formulários** | **Tailwind CSS** + **shadcn/ui** + **React Hook Form** + **Zod**         | Design system, componentes acessíveis, validação de formulários e estilização do app e do _overlay_       |
| **Motor de Áudio**   | **Web Audio API (`AudioWorklet`)** + `desktopCapturer` (Electron)        | Captura PCM de baixa latência (sistema + microfone) e roteamento via `setSinkId` para o microfone virtual |
| **Driver Virtual**   | BlackHole / CoreAudio HAL (macOS) · VB-Cable / WASAPI (Windows)          | Dispositivo de microfone virtual selecionado no Meet, Zoom, Teams ou Discord                              |
| **Backend**          | **FastAPI** (Python 3.12+, `asyncio`, WebSockets + REST)                 | Orquestração do pipeline em streaming, autenticação, gestão de perfis de voz e histórico                  |
| **Pipeline de IA**   | Arquitetura desacoplada por _Adapter_ (provedor inicial: **ElevenLabs**) | Interface única para ASR, tradução simultânea palavra a palavra e síntese com voz clonada                 |
| **Banco de Dados**   | **PostgreSQL** + SQLAlchemy + Alembic                                    | Usuários, perfis de voz verificados e histórico completo das transcrições                                 |
| **Autenticação**     | JWT / OAuth2                                                             | Controle de sessão e autorização no Electron ↔ FastAPI                                                    |
| **Testes**           | **Vitest** (Desktop / TS) · **pytest** (API / Python)                    | Testes unitários e de integração no frontend, contratos e backend                                         |
| **Infraestrutura**   | **Docker** (Docker Compose)                                              | Padronização de ambiente local e containerização do FastAPI + PostgreSQL                                  |

---

## 2. Topologia e Fluxo de Áudio em Tempo Real

```mermaid
flowchart LR
    subgraph OS["Sistema Operacional (macOS / Windows)"]
        Meet["App de Reunião (Meet / Zoom / Teams)"]
        SysAudio["Captura de Áudio do Sistema"]
        PhysMic["Microfone Físico (PT-BR)"]
        VirtMic["Microfone Virtual (EN)"]
    end

    subgraph Desktop["apps/desktop (Electron + Next.js)"]
        AudioEngine["Motor de Áudio (Web Audio API / AudioWorklet)"]
        Overlay["Overlay Always-on-Top (Legendas PT-BR)"]
        Bypass["Chave de Bypass Instantâneo"]
    end

    subgraph Cloud["apps/api (FastAPI) + Provedor de IA"]
        WS["FastAPI WebSocket Gateway"]
        AI["Adapter de IA (Inicial: ElevenLabs)"]
        DB[("PostgreSQL")]
    end

    Meet -->|"Áudio em Inglês"| SysAudio
    SysAudio --> AudioEngine
    PhysMic --> AudioEngine

    AudioEngine -->|"Modo Normal: PCM"| WS
    AudioEngine -.->|"Modo Bypass: Áudio Original"| VirtMic

    WS <-->|"Streaming Bidirecional"| AI
    WS -->|"Legendas EN/PT-BR"| Overlay
    WS -->|"Áudio EN (Voz Clonada)"| AudioEngine
    AudioEngine -->|"Saída via setSinkId"| VirtMic
    VirtMic -->|"Voz em Inglês"| Meet

    WS -->|"Persistência ao encerrar (Regra 4)"| DB
```

### Isolamento de Áudio e Prevenção de Eco

- **Sem vazamento de Português:** No modo normal, o microfone físico nunca é enviado diretamente ao app de reunião; apenas o áudio sintetizado em inglês é injetado no microfone virtual.
- **Sem realimentação (loopback):** O pipeline de áudio no Electron isola o dispositivo de saída do microfone virtual (`setSinkId`) da captura de entrada (`desktopCapturer`) para evitar que a própria voz clonada seja recapturada como fala de outro participante.
- **Bypass Instantâneo (Regra 3):** Ao acionar o botão/atalho de _bypass_, o Electron chaveia imediatamente o grafo do `AudioContext` local para conectar o microfone físico direto à saída do microfone virtual (e silenciar o processamento em nuvem), sem depender de resposta do servidor.

---

## 3. Fluxos Principais

### 3.1. Onboarding e Clonagem de Voz (Regras 1 e 2)

1. O usuário autentica via REST (`POST /auth/login` ou OAuth2).
2. Durante o onboarding obrigatório, o app solicita leitura ao vivo de uma frase de consentimento no microfone físico.
3. O áudio é enviado ao FastAPI (`POST /voice-profile/enroll`), que valida a captura ao vivo, cria o clone de voz no provedor de IA e armazena apenas a referência (`provider_voice_id`) e o timestamp de verificação no PostgreSQL.
4. O usuário não pode iniciar sessões de tradução de fala sem um perfil de voz verificado ativo.

### 3.2. Sessão de Reunião em Streaming (Meta < 1,5s — Regra 3)

1. Usuário inicia a sessão no Electron (`POST /meetings/start`), recebendo um `meeting_id` e abrindo conexão `WSS /ws/meetings/{meeting_id}`.
2. **Canal EN → PT-BR (Entrada):**
   - O Electron captura frames PCM do áudio do sistema via `desktopCapturer` + `AudioWorklet` (ex.: 16kHz/24kHz mono, chunks de 20–40ms) e envia via WebSocket.
   - O FastAPI encaminha para o provedor em streaming e devolve eventos `caption.delta` e `caption.final` para o _overlay_ Next.js exibir em tempo real (PT-BR obrigatório + EN opcional).
3. **Canal PT-BR → EN (Saída):**
   - O Electron captura frames PCM do microfone físico via `getUserMedia` + `AudioWorklet` e envia via WebSocket.
   - O provedor processa em streaming contínuo palavra a palavra usando o `provider_voice_id` do usuário e retorna chunks de áudio em inglês.
   - O FastAPI repassa os chunks ao Electron, que os reproduz no dispositivo de microfone virtual via `AudioContext` / `setSinkId`.
4. **Encerramento e Persistência (Regra 4):**
   - Ao encerrar a reunião (`POST /meetings/{meeting_id}/end` ou desconexão), o FastAPI consolida e persiste automaticamente todos os segmentos originais e traduzidos no PostgreSQL.

---

## 4. Modelo de Dados (PostgreSQL)

```mermaid
erDiagram
    USERS ||--o| VOICE_PROFILES : "possui"
    USERS ||--o{ MEETINGS : "realiza"
    MEETINGS ||--o{ TRANSCRIPT_SEGMENTS : "contém"

    USERS {
        uuid id PK
        string email UK
        string username
        string password_hash
        timestamp created_at
    }

    VOICE_PROFILES {
        uuid id PK
        uuid user_id FK
        string provider
        string provider_voice_id
        timestamp consent_verified_at
        string status
    }

    MEETINGS {
        uuid id PK
        uuid user_id FK
        string source_language
        string target_language
        timestamp started_at
        timestamp ended_at
    }

    MEETING_TRANSCRIPT_SEGMENTS {
        uuid id PK
        uuid meeting_id FK
        string speaker_label
        text original_text
        text translated_text
        int start_ms
        int end_ms
    }
```

---

## 5. Contratos WebSocket (`packages/shared`)

| Direção       | Evento               | Payload Principal                                                                   |
| :------------ | :------------------- | :---------------------------------------------------------------------------------- |
| Desktop → API | `audio.system.chunk` | `seq`, `pcm_base64` (ou frame binário), `sample_rate`                               |
| Desktop → API | `audio.mic.chunk`    | `seq`, `pcm_base64` (ou frame binário), `sample_rate`                               |
| Desktop → API | `session.bypass`     | `enabled: boolean`                                                                  |
| API → Desktop | `caption.delta`      | `segment_id`, `direction`, `original_partial`, `translated_partial`                 |
| API → Desktop | `caption.final`      | `segment_id`, `direction`, `original_text`, `translated_text`, `start_ms`, `end_ms` |
| API → Desktop | `audio.tts.chunk`    | `seq`, `pcm_base64` (ou frame binário), `sample_rate`                               |
| API → Desktop | `session.error`      | `code`, `message`, `suggest_bypass: boolean`                                        |

---

## 6. Estrutura do Monorepo

```text
meetings/
├── apps/
│   ├── desktop/                 # Electron + Next.js
│   │   ├── electron/            # Main process, preload, desktopCapturer e overlay window
│   │   └── src/                 # App Next.js (AudioWorklet, Overlay de legendas, Onboarding, Histórico)
│   └── api/                     # FastAPI (Python)
│       ├── app/
│       │   ├── api/             # Rotas REST (auth, voice-profile, meetings, history) + WS Gateway
│       │   ├── core/            # Config, segurança JWT, logging, métricas de latência
│       │   ├── db/              # Modelos SQLAlchemy e migrações Alembic
│       │   └── services/        # Pipeline de streaming, persistência e adapters de IA
│       │       └── providers/   # Interface VoiceAIProvider + ElevenLabsProvider (desacoplado)
│       └── pyproject.toml
├── packages/
│   └── shared/                  # Contratos de eventos WebSocket, tipos TS/JSON Schema compartilhados
└── spec/
    ├── product.md               # Constituição do produto
    └── architecture.md          # Arquitetura do sistema
```
