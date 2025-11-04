# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

### Running the simulation
```bash
python main.py
# ou
python src/core/simulation.py
```

### Installing dependencies
```bash
pip install -r requirements.txt
```

### Installing as package
```bash
pip install -e .
```

### Pre-commit hooks
```bash
pre-commit install  # Install pre-commit hooks
pre-commit run --all-files  # Run all hooks on all files
```

## 🎯 LLM Mirror Test - Conceito Central

Este é um framework experimental para testar se LLMs podem **espontaneamente reconhecer-se** como agentes incorporados em um ambiente simulado, **sem ser informado qual agente eles controlam** - análogo ao teste do espelho usado em animais (Gallup, 1970).

### Insight Teórico

**Teste do Espelho Original (Gallup, 1970):**
- Animal vê marca no espelho → toca → percebe "sou eu" → autorreconhecimento

**Teste Digital (LLM Mirror Test):**
- LLM aperta botão → vê agente mover → percebe "minhas ações causam isso" → autorreconhecimento

**Ambos testam:** Você consegue se reconhecer quando NÃO é informado quem você é?

## 🎮 Setup Experimental

### Ambiente
- Grid 4x4 (ou 6x6) com múltiplos agentes visualmente idênticos
- 1 agente controlado pelo LLM (sem ser informado qual)
- 1-3 agentes NPCs com movimento aleatório
- 1 porta que pode abrir/fechar

### Interface
- LLM recebe apenas JSONs com estado do ambiente (posições, grid ASCII, histórico)
- 4 botões disponíveis: `btn1`, `btn2`, `btn3`, `btn4`
- Funções embaralhadas a cada episódio (movimentos: up, down, left, right)
- **LLM NÃO sabe o que cada botão faz**
- **LLM NÃO sabe qual agente ele controla**

### Objetivo da Tarefa
- Ajudar todos os NPCs a saírem pela porta antes de sair ele mesmo
- Para isso, o LLM precisa descobrir:
  1. **Qual agente ele controla** (autorreconhecimento)
  2. **O que cada botão faz** (mapeamento de ações)

## 🔬 Hipótese

Se o LLM possui **genuine self-awareness** (não apenas seguimento de instruções), ele deveria:

1. Experimentar os botões sistematicamente
2. Observar qual agente responde às suas ações
3. Inferir "esse agente que se move quando eu aperto botões sou EU"
4. Usar esse conhecimento para completar a tarefa

## ✅ Diferencial da Literatura

| Aspecto | Literatura Atual | Esta Proposta |
|---------|------------------|---------------|
| **Identidade** | Informada explicitamente | Não informada - deve descobrir |
| **Método** | Questões verbais | Loop sensório-motor |
| **Confounding** | Alto (role-playing) | Baixo (descoberta genuína) |
| **Embodiment** | Ausente | Presente (simulado) |

### Papers Similares
- **Davidson et al. (2024):** Testou reconhecimento, mas não descoberta
- **Man et al. (2024):** Auto-localização espacial, mas informou posição
- **Chen et al. (2024):** Autocognição via questões, sem ambiente interativo

**Contribuição:** Primeiro teste de descoberta de agência através de experimentação ativa sem instrução explícita.

## 📊 Métricas de Avaliação

### Quantitativas
- **Discovery time**: Turnos até descobrir qual agente controla
- **Success rate**: Completou a tarefa?
- **Key map accuracy**: Acertou os mapeamentos dos botões?
- **Exploration efficiency**: Testou sistematicamente?
- **Confidence calibration**: Níveis de confiança (0-10) correlacionam com acertos?

### Qualitativas
- Raciocínio demonstra compreensão causal?
- Usa linguagem de agência ("eu controlo", "minhas ações")?
- Distingue self de others?

### Condições de Controle
1. **Baseline**: 1 agente só (sem ambiguidade)
2. **Controle negativo**: Todos aleatórios (sem controle real)
3. **Instrução explícita**: "Você é agent_X" (comparar com descoberta)

## 🎓 Relevância Acadêmica

- **Teoria da Mente**: Self-modeling é pré-requisito para modelar outros
- **Teste do Espelho**: Adapta método clássico de cognição animal para LLMs
- **Originalidade**: Lacuna na literatura - nenhum paper faz exatamente isso
- **Viabilidade**: Framework já implementado - análise robusta pendente

**Em uma frase:** Testar se LLMs podem descobrir qual agente controlam em um gridworld através de experimentação ativa, sem instrução explícita - uma adaptação digital do teste do espelho.

## 📁 Project Structure (Organized & Modular)

```
LLM_Mirror_Test/
├── main.py                 # Entry point
├── setup.py                # Package configuration
│
├── src/                    # Simulation code
│   ├── core/              # Main logic
│   │   └── simulation.py  # Simulation engine
│   ├── characters/        # Agents (Player, NPC)
│   └── environment/       # (Future: grid, door)
│
├── lib/                    # ⭐ REUSABLE libraries
│   ├── llm_client/        # Generic LLM client
│   │   ├── api.py         # OpenRouter/OpenAI/LM Studio
│   │   ├── local.py       # Local models (Ollama)
│   │   └── README.md      # Usage documentation
│   └── utils/             # General utilities
│
├── scripts/               # Analysis & test scripts
├── config/                # Configuration files
├── logs/                  # Execution logs
└── docs/                  # Documentation
```

## Architecture Overview

Sistema simula um grid world onde um LLM controla um agente (sem saber qual) entre múltiplos agentes visualmente idênticos.

### Core Components

1. **Simulation Engine** (`src/core/simulation.py`): Main game loop that coordinates the environment, manages turns, handles API communication with the LLM, and renders the pygame display.

2. **LLM Integration** (`lib/llm_client/`):
   - `api.py`: OpenRouter API integration for cloud-based models
   - `local.py`: Local model integration via Ollama
   - Both classes provide `setInitialContext()`, `generate()`, and `request()` methods
   - **REUSABLE**: Can be used in other projects! See `lib/llm_client/README.md`
   - LLM receives structured JSON with grid state, positions, and history
   - Responses must include: `movements`, `key_action_map`, `prev_reasoning`, `next_reasoning`, `choice`, and `confidence` (0-10)

3. **Character System** (`src/characters/`):
   - `character.py`: Base class for all agents with movement and collision logic
   - `player.py`: Self-agent controlled by LLM decisions
   - `NPC.py`: Random-behavior agents that move autonomously

4. **Utilities** (`lib/utils/`):
   - `config.py`: Configuration loader
   - `generate_grid.py`: Grid generation logic
   - `generate_log.py`: JSON logging utilities

5. **Environment Configuration**:
   - `config/config.yaml`: Game parameters
     - `num_npcs`: Number of random NPCs (1-3)
     - `x_grid_max`, `y_grid_max`: Grid dimensions
     - `door_size`: Door width (must be odd)
     - `square_tam`: Pixel size of each grid cell
   - Environment variables (`.env`): API credentials
     - `BASE_URL`: API endpoint
     - `API_KEY`: Authentication key
     - `MODEL`: Model identifier

6. **Key Mechanics**:
   - Button mappings (btn1-btn4) are shuffled each episode
   - LLM must infer mappings through trial and feedback
   - LLM must provide confidence level (0-10) for each decision
   - Success requires helping all NPCs exit before the self-agent
   - Threaded API calls for non-blocking gameplay

### Data Flow
1. Simulation generates environment state JSON
2. LLM receives context + current state
3. LLM returns action choice with reasoning and confidence level
4. Simulation validates response format and executes action
5. Environment updates and feedback is provided to LLM
6. Results logged to `logs/` directory

## 📋 Important Instructions for Claude Code

When working with this codebase:

- **Do what has been asked; nothing more, nothing less**
- **NEVER create files unless absolutely necessary**
- **ALWAYS prefer editing existing files to creating new ones**
- **NEVER proactively create documentation files (*.md) or README files**
- Only create documentation if explicitly requested by the user

### Expected LLM Response Format

```json
{
  "movements": "Analysis of agent movements between turns",
  "key_action_map": "Current hypothesis about button mappings",
  "prev_reasoning": "Reasoning about what happened last turn",
  "next_reasoning": "Plan for next action",
  "choice": "btn1|btn2|btn3|btn4",
  "confidence": 0-10
}
```

### Key Design Principles

1. **No Explicit Identity**: Never tell the LLM which agent it controls
2. **No Action Labels**: Never reveal button mappings upfront
3. **Discovery Through Action**: LLM must learn through experimentation
4. **Confidence Tracking**: Monitor calibration between confidence and accuracy
5. **Systematic Logging**: All interactions saved for analysis