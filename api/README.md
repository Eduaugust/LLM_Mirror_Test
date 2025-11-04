# LLM Client Library

Biblioteca reutilizável para interação com APIs de LLM (OpenRouter, OpenAI, LM Studio, etc).

## Instalação

Esta biblioteca pode ser usada em outros projetos. Para usá-la:

1. **Copie a pasta `lib/llm_client/` para seu projeto**
2. **Configure as variáveis de ambiente** (crie um arquivo `.env`):
   ```env
   BASE_URL=https://openrouter.ai/api/v1
   API_KEY=sua_chave_aqui
   MODEL=openai/gpt-4
   ```

## Uso Básico

### Exemplo 1: Chat simples

```python
import sys
sys.path.append('path/to/lib')

from llm_client.api import LLM_Api

# Inicializar cliente
llm = LLM_Api()

# Configurar contexto inicial (opcional)
llm.setInitialContext("Você é um assistente útil.")

# Gerar prompt
prompt = "Explique o que é recursão em programação."
llm.generate(msg=prompt)

# Obter resposta
response = llm.request()
print(response)
```

### Exemplo 2: Com formato JSON estruturado

```python
from llm_client.api import LLM_Api
import json

llm = LLM_Api()

# Configurar contexto
context = """
Você é um analisador de sentimentos.
Responda sempre no formato JSON com os campos:
- sentiment: "positive", "negative", ou "neutral"
- confidence: número entre 0 e 1
- explanation: breve explicação
"""
llm.setInitialContext(context)

# Preparar dados
data = {
    "text": "Adorei esse produto! Funciona perfeitamente."
}

# Gerar e solicitar
llm.generate(msg=json.dumps(data, indent=2))
response = llm.request()

# Parse do JSON
result = json.loads(response)
print(f"Sentimento: {result['sentiment']}")
print(f"Confiança: {result['confidence']}")
```

### Exemplo 3: Múltiplas interações (conversação)

```python
from llm_client.api import LLM_Api

llm = LLM_Api()
llm.setInitialContext("Você é um tutor de programação Python.")

messages = [
    "Como faço um loop em Python?",
    "E como itero sobre um dicionário?",
    "Mostre um exemplo prático."
]

for msg in messages:
    print(f"\nUsuário: {msg}")
    llm.generate(msg=msg)
    response = llm.request()
    print(f"LLM: {response}")
```

## Recursos

### Detecção automática de provider
A biblioteca detecta automaticamente o provider baseado na URL:
- `openrouter.ai` → OpenRouter
- `localhost` / `127.0.0.1` → LM Studio
- outros → OpenAI

### Suporte a múltiplos modelos
Funciona com qualquer modelo compatível com OpenAI API:
- OpenRouter: `openai/gpt-4`, `anthropic/claude-3-sonnet`, etc
- OpenAI: `gpt-4`, `gpt-3.5-turbo`
- LM Studio: modelos locais

### Configuração flexível
```python
# Você pode criar múltiplas instâncias para diferentes modelos
llm_gpt4 = LLM_Api()  # Usa .env

# Ou modificar diretamente
llm_custom = LLM_Api()
llm_custom.model = "outro-modelo"
```

## Integração com outros projetos

### Exemplo: Sistema de perguntas e respostas

```python
# qa_system.py
import sys
sys.path.append('../LLM_Mirror_Test/lib')

from llm_client.api import LLM_Api

class QASystem:
    def __init__(self, context=""):
        self.llm = LLM_Api()
        if context:
            self.llm.setInitialContext(context)

    def ask(self, question):
        self.llm.generate(msg=question)
        return self.llm.request()

# Uso
qa = QASystem(context="Responda de forma concisa e objetiva.")
answer = qa.ask("Qual a capital do Brasil?")
print(answer)
```

### Exemplo: Analisador de código

```python
# code_analyzer.py
from llm_client.api import LLM_Api
import json

class CodeAnalyzer:
    def __init__(self):
        self.llm = LLM_Api()
        self.llm.setInitialContext("""
        Você é um revisor de código Python.
        Analise o código e retorne JSON com:
        - issues: lista de problemas encontrados
        - suggestions: lista de sugestões de melhoria
        - score: nota de 0 a 10
        """)

    def analyze(self, code):
        data = {"code": code}
        self.llm.generate(msg=json.dumps(data))
        response = self.llm.request()
        return json.loads(response)

# Uso
analyzer = CodeAnalyzer()
result = analyzer.analyze("""
def soma(a,b):
    return a+b
print(soma(1,2))
""")

print(f"Score: {result['score']}/10")
for issue in result['issues']:
    print(f"- {issue}")
```

## API Reference

### `LLM_Api()`
Classe principal para interação com LLMs.

#### Métodos:

- **`setInitialContext(context: str)`**
  - Define o contexto/prompt do sistema
  - Usado para instruções gerais que se aplicam a todas as mensagens

- **`generate(msg: dict | str)`**
  - Prepara o payload para envio
  - Aceita string ou dicionário (será convertido para JSON)

- **`request() -> str`**
  - Envia a requisição e retorna a resposta
  - Retorna string (pode ser JSON, dependendo do prompt)

- **`getReturnJsonPattern()`**
  - Retorna padrão de resposta JSON (usado internamente)
  - Pode ser sobrescrito para customização

#### Atributos:

- `model`: Nome do modelo em uso
- `provider`: Provider detectado ("openrouter", "openai", "lm-studio")
- `base_url`: URL da API
- `api_key`: Chave de API

## Providers Suportados

| Provider | Base URL | Notas |
|----------|----------|-------|
| OpenRouter | `https://openrouter.ai/api/v1` | Suporta múltiplos modelos |
| OpenAI | `https://api.openai.com/v1` | Padrão se não especificado |
| LM Studio | `http://localhost:1234/v1` | Modelos locais |

## Configuração avançada

### Usar múltiplos modelos

```python
from llm_client.api import LLM_Api
import os

# Modelo 1: GPT-4
os.environ["MODEL"] = "openai/gpt-4"
llm1 = LLM_Api()

# Modelo 2: Claude
os.environ["MODEL"] = "anthropic/claude-3-sonnet"
llm2 = LLM_Api()

# Comparar respostas
question = "Explique inteligência artificial em uma frase."
llm1.generate(msg=question)
llm2.generate(msg=question)

print("GPT-4:", llm1.request())
print("Claude:", llm2.request())
```

## Troubleshooting

### Erro: "API key not found"
- Verifique se o arquivo `.env` existe
- Confirme que `API_KEY` está definido corretamente

### Erro: "Connection refused"
- Se usando LM Studio, verifique se o servidor local está rodando
- Confirme que a porta está correta (padrão: 1234)

### Resposta não é JSON
- Alguns modelos podem retornar texto puro mesmo com `response_format=json_object`
- Use parsing manual: `json.loads(response)` com try/except

## Licença

Este módulo é parte do projeto LLM Mirror Test e pode ser usado livremente em outros projetos.
