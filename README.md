# meetings

Aplicativo desktop de **tradução simultânea em tempo real (`PT-BR ↔ EN`)** para reuniões online, permitindo participar de chamadas internacionais com naturalidade.

- **EN → PT-BR:** captura o áudio dos participantes e exibe legendas traduzidas em português em uma janela flutuante (_overlay always-on-top_).
- **PT-BR → EN:** traduz sua fala em streaming contínuo palavra a palavra e envia o áudio em inglês **com a sua própria voz clonada** através de um microfone virtual.

---

## Principais Recursos

- **Compatibilidade universal:** funciona com Google Meet, Zoom, Microsoft Teams, Discord e qualquer outro app de chamada via captura de áudio do sistema + microfone virtual.
- **Identidade vocal verificada:** clonagem restrita à própria voz do dono da conta, mediante verificação e consentimento ao vivo no onboarding.

---

## Stack Tecnológica

- **Desktop (`apps/desktop`):** Electron, Next.js 16, React 19, TypeScript, Tailwind CSS v4, shadcn/ui, Vitest.
- **API (`apps/api`):** Python 3.12+, FastAPI, SQLAlchemy, Alembic, PostgreSQL 16, Ruff, mypy, pytest.
- **Infra local:** Docker & Docker Compose.

---

## Como Rodar Localmente

### Pré-requisitos

- **Docker** e **Docker Compose**
- **Node.js 22+** e **npm** (para o `apps/desktop`)

### 1. Configurar variáveis de ambiente

```bash
cp .env.example .env
```

Edite o `.env` conforme necessário (credenciais do PostgreSQL e `JWT_SECRET_KEY`).

### 2. Subir API e PostgreSQL

```bash
make build
make migrate
```

A API ficará disponível em `http://localhost:8000` (docs interativas em `http://localhost:8000/docs`).

Outros comandos úteis via `Makefile`:

```bash
make up                                  # Sobe os containers sem rebuild
make down                                # Derruba os containers
make makemigrations m="descricao_curta"  # Gera nova migração Alembic
make migrate                             # Aplica migrações pendentes
```

### 3. Rodar o App Desktop

```bash
cd apps/desktop
npm install
npm run dev
```

Em outro terminal (na pasta `apps/desktop`), para abrir a janela Electron:

```bash
npm run electron:dev
```

---

## Qualidade e Testes

### API (`apps/api`)

```bash
make check       # Executa lint (ruff), typecheck (mypy) e testes (pytest)
make lint        # Apenas ruff check
make typecheck   # Apenas mypy
make test        # Apenas pytest
```

### Desktop (`apps/desktop`)

```bash
cd apps/desktop
npm run lint     # ESLint
npm test         # Vitest
npm run build    # Build Next.js
```

---

## Documentação

- [Constituição do Produto (`spec/product.md`)](./spec/product.md)
- [Arquitetura do Sistema (`spec/architecture.md`)](./spec/architecture.md)
- [Padrões e Convenções (`spec/standards.md`)](./spec/standards.md)
