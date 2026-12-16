# Constituição do Produto — `meetings`

## 1. Visão Geral do Produto

O **meetings** é um aplicativo desktop de **tradução simultânea bidirecional em tempo real** para reuniões online, criado para permitir que pessoas que não dominam o inglês se comuniquem com naturalidade em chamadas internacionais.

- **Quem fala inglês → Usuário (EN → PT-BR):** O app captura o áudio dos participantes da reunião e exibe legendas traduzidas para o português em tempo real.
- **Usuário → Quem fala inglês (PT-BR → EN):** O usuário fala em português, e o app traduz em tempo real e envia o áudio **em inglês com a própria voz clonada do usuário** para a reunião.

### Público-Alvo e Escopo de Idiomas

- **Público inicial (MVP):** Profissionais brasileiros participando de reuniões remotas e internacionais em inglês.
- **Idiomas no MVP:** Foco estrito em **Português (PT-BR) ↔ Inglês (EN)**, com arquitetura preparada para suportar novos pares de idiomas no futuro.

---

## 2. Arquitetura de Experiência e Integração

1. **App Desktop Universal (macOS / Windows):**
   - Funciona com qualquer ferramenta de reunião (Google Meet, Zoom, Microsoft Teams, Discord, etc.) sem depender de bots convidados ou extensões presas a um navegador específico.
   - **Captura:** Áudio do sistema (para ouvir os participantes) e microfone físico do usuário.
   - **Saída:** Microfone virtual configurado no sistema operacional, garantindo que os demais participantes ouçam apenas o áudio traduzido em inglês (sem vazamento do áudio original em português).

2. **Interface de Legendas (EN → PT-BR):**
   - Exibida em uma **janela flutuante discreta (_overlay always-on-top_)** sobre o aplicativo de reunião.
   - Mostra a tradução em português em tempo real, com opção configurável para exibir também o texto original em inglês.

3. **Fluxo de Fala Simultânea (PT-BR → EN):**
   - **Streaming contínuo palavra a palavra:** A tradução e síntese ocorrem de forma contínua enquanto o usuário fala (estilo intérprete simultâneo), priorizando baixa latência em vez de esperar frases longas terminarem.

---

## 3. Regras Inegociáveis do Produto

### Regra 1 — Identidade Vocal do Usuário (Clonagem Obrigatória)

- A voz reproduzida em inglês para os outros participantes deve ser, por padrão e regra principal, a **voz clonada do próprio usuário**, preservando identidade, naturalidade e presença na conversa.

### Regra 2 — Segurança Biométrica e Transparência

- **Apenas a própria voz:** A clonagem de voz é estritamente restrita ao dono da conta, exigindo verificação ao vivo durante o onboarding (leitura de frase de consentimento em tempo real). É proibido clonar vozes de terceiros.

### Regra 3 — Latência em Tempo Real e Bypass de Contingência

- **Processamento em nuvem de baixa latência:** O pipeline de áudio, transcrição, tradução e síntese roda em nuvem via streaming (ex.: WebSockets) com **meta de latência ponta a ponta inferior a 1,5s**.
- **Bypass instantâneo:** O app deve sempre oferecer um controle de acesso rápido (botão/atalho) para desativar a tradução imediatamente e repassar o áudio original sem interrupção caso a conexão falhe ou a latência degrade.

### Regra 4 — Histórico e Persistência das Reuniões

- **Salvamento automático:** Toda reunião tem sua transcrição (original e traduzida) salvas automaticamente no histórico do usuário ao final da sessão.
- **Controle pelo usuário:** O usuário pode consultar, exportar ou excluir qualquer registro salvo a qualquer momento.

### Regra 5 — Fidelidade na Tradução

- A tradução deve ser fiel ao sentido e ao tom do falante, sem inventar informações (_zero hallucination_).
- Termos técnicos, siglas e jargões amplamente usados em inglês no ambiente corporativo devem ser preservados ou adaptados de forma natural ao contexto profissional.
