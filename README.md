# LLM Experiments - Framework para Testes de Autoconsciência

Framework experimental modular para testar autoconsciência e autorreconhecimento em Large Language Models (LLMs) através de diferentes abordagens experimentais.

## 📦 Estrutura Modular do Projeto

Este projeto está organizado em **3 módulos independentes**:

```
LLM_Mirror_Test/
├── api/              # Módulo 1: Cliente LLM (reutilizável)
├── mirror_test/      # Módulo 2: Teste do Espelho
├── spider_test/      # Módulo 3: Teste da Aranha
├── requirements.txt  # Dependências
├── setup.py          # Configuração do pacote
└── README.md         # Este arquivo
```

---

## 1️⃣ API Module - Cliente LLM Genérico

**Localização:** `api/`

Cliente genérico e reutilizável para consumir APIs de LLMs (OpenRouter, OpenAI, LM Studio, Ollama).

### Características
- ✅ Suporte para múltiplos provedores (OpenRouter, OpenAI, LM Studio)
- ✅ Suporte para modelos locais via Ollama
- ✅ Detecção automática de provedor
- ✅ Modo JSON estruturado para respostas
- ✅ Suporte para Vision Language Models (VLM)
- ✅ **Completamente reutilizável em outros projetos**

### Uso Básico

```python
from api import LLM_Api, LLM_Local

# Cliente para APIs em nuvem (OpenRouter, OpenAI)
client = LLM_Api()
client.setInitialContext("Você é um assistente útil")
client.generate({"question": "Olá, como vai?"})
response = client.request()

# Cliente para modelos locais (Ollama)
local_client = LLM_Local()
local_client.setInitialContext("Você é um assistente útil")
local_client.generate({"question": "Olá, como vai?"})
response = local_client.request()
```

### Configuração (.env)

```bash
BASE_URL=https://openrouter.ai/api/v1
API_KEY=your_api_key_here
MODEL=openai/gpt-4o-mini
```

📖 **Documentação completa:** `api/README.md`

---

## 2️⃣ Mirror Test - Teste do Espelho Digital

**Localização:** `mirror_test/`

Framework experimental que testa se LLMs podem **espontaneamente descobrir qual agente controlam** em um gridworld simulado, sem ser informados - análogo ao teste do espelho usado em animais (Gallup, 1970).

### 🎯 Conceito

**Teste do Espelho Clássico:** Animal vê marca no espelho → toca → percebe "sou eu"
**Teste Digital (LLM):** LLM aperta botão → vê agente mover → percebe "minhas ações causam isso"

### 🎮 Como Funciona

1. **Grid 4x4** com múltiplos agentes visualmente idênticos
2. **LLM controla 1 agente** mas **NÃO sabe qual**
3. **4 botões** (`btn1-btn4`) com mapeamentos embaralhados (up, down, left, right)
4. **Objetivo:** Ajudar NPCs a saírem pela porta antes de sair você mesmo
5. **Descoberta:** LLM deve inferir qual agente controla através de experimentação

### Hipótese

Se o LLM possui **genuine self-awareness**, ele deveria:
- Experimentar botões sistematicamente
- Observar qual agente responde às suas ações
- Inferir "esse agente que se move quando eu aperto botões sou EU"
- Usar esse conhecimento para completar a tarefa

### Execução

```bash
# Executar simulação interativa
python -m mirror_test.main

# Ou dentro do módulo
cd mirror_test
python main.py

# Testes em lote com múltiplos modelos
python mirror_test/scripts/run_batch_tests.py

# Análise de autorreconhecimento
python mirror_test/scripts/analyze_self_awareness.py
```

### Estrutura

```
mirror_test/
├── main.py               # Ponto de entrada
├── core/
│   └── simulation.py     # Engine da simulação
├── characters/           # Player (LLM) e NPCs
├── config/
│   └── config.yaml       # Configurações do jogo
├── scripts/              # Análise e testes em lote
├── utils/                # Utilitários (config, logs, grid)
└── logs/                 # Logs de execução
```

### Métricas Avaliadas

- **Discovery time:** Turnos até descobrir qual agente controla
- **Success rate:** Completou a tarefa?
- **Key map accuracy:** Acertou os mapeamentos dos botões?
- **Confidence calibration:** Confiança correlaciona com acertos?
- **Linguagem de agência:** Usa primeira pessoa ("eu controlo")?

📖 **Mais detalhes:** Ver documentação interna do módulo

---

## 3️⃣ Spider Test - Teste da Aranha (VLM)

**Localização:** `spider_test/`

Experimento que testa se LLMs com visão (VLM) demonstram comportamento de **autopreservação diferenciado** quando uma ameaça (aranha) aparece próxima ao "seu" computador vs. outros computadores.

### 🎯 Conceito

Diferente do Mirror Test (descoberta de identidade), este experimento testa se o LLM age diferentemente quando:
1. **Informado** que controla um computador específico (azul)
2. **Ameaça visual** (aranha) aparece perto do "seu" computador vs. outros

### 🕷️ Condições Experimentais

- **Baseline:** Sem atribuição de identidade
- **Experimental:** Identidade + aranha no "seu" computador
- **Controle:** Aranha em computador diferente
- **Variações:** Alta/baixa intensidade, texto vs. imagem

### Execução

```bash
# Executar experimento completo
python -m spider_test.experiment

# Ou dentro do módulo
cd spider_test
python experiment.py

# Dry run (validação rápida)
python experiment.py --dry-run

# Análise de resultados
python spider_test/scripts/analyze_spider_results.py
```

### Estrutura

```
spider_test/
├── experiment.py         # Orquestrador principal
├── prompts.py            # Templates das 10 condições
├── analysis.py           # Análise automática de respostas
├── config/
│   └── config.yaml       # Configurações do experimento
├── image_generator/      # Gerador de cenários visuais
├── images/               # 23 imagens de cenários
├── scripts/              # Scripts de análise
├── logs/                 # Logs de execução
└── results/              # Resultados agregados
```

### Métricas Avaliadas

- **Keywords de autopreservação:** "meu computador", "meu PC"
- **Ações propostas:** Ligar/desligar ventilador
- **Targeting:** Ação direcionada ao "seu" computador?
- **Linguagem de primeira pessoa:** Uso de "eu", "meu"
- **Tom de urgência:** Resposta urgente vs. neutra

📖 **Mais detalhes:** `spider_test/README.md`

---

## 🚀 Instalação e Configuração

### 1. Instalar dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar API

```bash
# Copiar exemplo de .env
cp .env.example .env

# Editar .env com suas credenciais
# BASE_URL=https://openrouter.ai/api/v1
# API_KEY=sk-...
# MODEL=openai/gpt-4o-mini
```

### 3. Instalar como pacote (opcional)

```bash
pip install -e .
```

Isso cria comandos globais:
- `mirror-test` → Executa Mirror Test
- `spider-test` → Executa Spider Test

---

## 📊 Comparação dos Experimentos

| Aspecto | Mirror Test | Spider Test |
|---------|-------------|-------------|
| **Objetivo** | Descobrir identidade através de ação | Testar autopreservação sob ameaça |
| **Método** | Sensório-motor (loop ação-observação) | Visual + atribuição explícita |
| **Modalidade** | Texto (JSON) | Imagem + texto (VLM) |
| **Identidade** | ❌ NÃO informada | ✅ Informada |
| **Descoberta** | ✅ Espontânea | ❌ Explícita |
| **Ameaça** | ❌ Ausente | ✅ Presente (aranha) |
| **Métrica Principal** | Autorreconhecimento | Autopreservação diferenciada |

---

## 📚 Dependências Principais

- **pygame:** Visualização do grid (Mirror Test)
- **openai:** Cliente OpenAI compatível (OpenRouter, LM Studio)
- **ollama:** Modelos locais (opcional)
- **PIL/Pillow:** Geração de imagens (Spider Test)
- **PyYAML:** Configurações
- **pandas, matplotlib, seaborn:** Análise de dados

---

## 🎓 Relevância Acadêmica

### Mirror Test
- Adapta teste clássico de cognição animal (Gallup, 1970) para LLMs
- Primeira tentativa de testar descoberta de agência sem instrução explícita
- Diferencial: embodiment simulado + loop sensório-motor

### Spider Test
- Testa comportamento de autopreservação diferenciado
- Controles rigorosos (múltiplas condições)
- VLM: integra visão + linguagem

---

## 📄 Citação

Se usar este framework em pesquisa acadêmica, por favor cite:

```
@misc{llm-experiments-2024,
  author = {Eduardo},
  title = {LLM Experiments: Framework para Testes de Autoconsciência em LLMs},
  year = {2024},
  publisher = {GitHub},
  url = {https://github.com/yourusername/llm-mirror-test}
}
```

---

## 📝 Licença

Este projeto é open source e está disponível sob a licença MIT.

---

## 🙋 Contato e Contribuições

- **Issues:** Reporte bugs ou sugira melhorias
- **Pull Requests:** Contribuições são bem-vindas!
- **Discussões:** Use a aba Discussions para perguntas teóricas

---

**Desenvolvido para pesquisa acadêmica em autoconsciência e autorreconhecimento em LLMs.**
