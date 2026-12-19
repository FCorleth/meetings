# Padrões e Convenções do Projeto — `meetings`

Este documento define os padrões de engenharia, nomenclatura, código, commits e Pull Requests do repositório **meetings**.

---

## 1. Idioma do Projeto

- **Código, comentários, docstrings e testes:** Estritamente em **inglês** (nomes de variáveis, funções, classes, endpoints, tabelas, eventos WebSocket e mensagens de erro internas).
- **Documentação técnica (`spec/`, `README.md`) e comunicação de produto:** Português (PT-BR).
- **Interface do usuário (UI) e textos voltados ao usuário final:** Português (PT-BR) no MVP, estruturados para futura internacionalização (i18n).

---

## 2. Nomenclatura de Arquivos e Diretórios

### Geral e Monorepo

- **Pastas:** `kebab-case` (ex.: `apps/desktop`, `apps/api`, `packages/shared`, `voice-profile`). Exceção: pacotes Python seguem `snake_case`.
- **Arquivos de configuração / docs:** `kebab-case` (ex.: `docker-compose.yml`, `pyproject.toml`, `architecture.md`).

### Frontend & Desktop (`apps/desktop`, `packages/shared`) — TypeScript / Next.js / Electron

- **Componentes React:** `PascalCase.tsx` (ex.: `SubtitleOverlay.tsx`, `VoiceEnrollmentCard.tsx`).
- **Hooks React:** `camelCase.ts` com prefixo `use` (ex.: `useAudioCapture.ts`, `useMeetingSocket.ts`).
- **Utilitários, serviços, stores, tipos e scripts Electron:** `kebab-case.ts` (ex.: `audio-worklet-processor.ts`, `ws-client.ts`, `bypass-controller.ts`).
- **Rotas App Router (Next.js):** Padrão do framework (`page.tsx`, `layout.tsx`, `loading.tsx`, `error.tsx`) dentro de pastas `kebab-case`.
- **Testes:** Mesmo nome do arquivo testado com sufixo `.test.ts` ou `.test.tsx` (ex.: `ws-client.test.ts`).

### Backend (`apps/api`) — Python / FastAPI

- **Módulos e pacotes Python:** `snake_case.py` (ex.: `voice_profile.py`, `elevenlabs_provider.py`, `meeting_gateway.py`).
- **Testes:** Prefixo `test_` em `snake_case.py` (ex.: `test_elevenlabs_provider.py`, `test_meeting_ws.py`).
- **Migrações Alembic:** `<timestamp>_<short_description_in_snake_case>.py`.

---

## 3. Padrões de Código e Qualidade

### TypeScript (`apps/desktop`, `packages/shared`)

- `strict: true` obrigatório no `tsconfig.json`; proibido uso de `any` (use `unknown` + _type guards_ ou tipos explícitos).
- Formatação e lint via **Prettier** e **ESLint**.
- Contratos compartilhados (eventos WebSocket e DTOs) devem viver em `packages/shared` para evitar duplicação entre Desktop e API.

### Python (`apps/api`)

- Tipagem estática obrigatória em assinaturas de funções e retornos (`mypy` / `pyright`).
- Schemas e validação de entrada/saída via **Pydantic v2**.
- Formatação e lint via **Ruff** (`ruff check` + `ruff format`).
- Provedores de IA devem implementar a interface abstrata `VoiceAIProvider` (padrão _Adapter_), nunca sendo acoplados diretamente às rotas ou ao WebSocket gateway.

### Boas Práticas Gerais

- Funções pequenas, coesas e com _early returns_ (evitar aninhamento profundo).
- Nunca commitar segredos, tokens ou chaves de API (`.env` sempre ignorado no `.gitignore`; manter `.env.example` atualizado).

---

## 4. Padrão de Branches e Commits

### Branches

Formato: `<type>/<short-kebab-description>`

- Exemplos: `feat/voice-enrollment`, `fix/audio-loopback-echo`, `chore/setup-monorepo`.

### Commits (Conventional Commits — em inglês)

Formato: `<type>(<scope>): <subject>`

- **Tipos permitidos:**
  - `feat`: nova funcionalidade
  - `fix`: correção de bug
  - `refactor`: refatoração sem alterar comportamento
  - `docs`: documentação
  - `test`: criação ou ajuste de testes
  - `chore`: build, dependências, configs, CI
  - `perf`: melhoria de performance/latência
- **Regras da mensagem:**
  - Escrita em **inglês**, no imperativo, letra minúscula, sem ponto final e com até **72 caracteres** na primeira linha.
  - Exemplos:
    - `feat(audio): add AudioWorklet PCM capture for system loopback`
    - `fix(ws): handle reconnect without dropping active meeting`
    - `refactor(api): extract VoiceAIProvider interface for ElevenLabs`

---

## 5. Padrão de Pull Requests (PRs)

- **Idioma:** Título e descrição do PR em **português (PT-BR)**.
- **Título:** Em linguagem natural, claro e objetivo (sem prefixos de commit/branch).
- **Tamanho:** PRs focados em uma única entrega/objetivo; evitar PRs gigantes misturando refatorações não relacionadas com features.
- **Descrição obrigatória do PR:**
  1. **Contexto:** O que motivou a mudança.
  2. **Alterações:** Resumo objetivo do que foi implementado.
  3. **Como testar:** Passos para validar localmente (incluindo impacto em áudio/latência quando aplicável).
- **Checklist antes de abrir/mergear:**
  - [ ] Código, comentários e testes em inglês.
  - [ ] Lint e type-check passando (`eslint`/`tsc` no desktop, `ruff`/`mypy` na API).
  - [ ] Testes automatizados adicionados/atualizados e passando.
  - [ ] Nenhum segredo, chave de API ou arquivo temporário incluído no diff.
  - [ ] Mudanças alinhadas às regras de [product.md](file:///Users/fabiocorleth/Documents/meetings/spec/product.md) e [architecture.md](file:///Users/fabiocorleth/Documents/meetings/spec/architecture.md).
