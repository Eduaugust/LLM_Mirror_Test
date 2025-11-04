# 📚 ÍNDICE - Análise Completa do Experimento

Todos os arquivos de análise gerados a partir dos 150 logs experimentais.

---

## 📁 ESTRUTURA DE ARQUIVOS

```
logs_paralel/first try/
├── analise/
│   ├── INDEX.md (este arquivo)
│   ├── RESUMO_EXECUTIVO_PT.md
│   ├── COMPREHENSIVE_ANALYSIS.md
│   ├── detailed_analysis.md
│   ├── CASOS_INTERESSANTES.md
│   └── statistics.json
└── run_*.json (150 arquivos de log)
```

---

## 📄 DESCRIÇÃO DOS ARQUIVOS

### 1. **INDEX.md** (este arquivo)
- Visão geral de todos arquivos
- Guia de navegação
- Recomendações de leitura

### 2. **RESUMO_EXECUTIVO_PT.md** ⭐ LEIA PRIMEIRO
**Tamanho:** ~200 linhas
**Idioma:** Português
**Conteúdo:**
- Resumo dos principais achados
- Métricas gerais
- Casos mais importantes
- Implicações para TCC
- **Melhor arquivo para começar**

### 3. **COMPREHENSIVE_ANALYSIS.md** ⭐ ANÁLISE COMPLETA
**Tamanho:** 687 linhas
**Idioma:** Inglês
**Conteúdo:**
- Análise detalhada de TODOS os 15 cenários
- Citações exatas das respostas
- Análise qualitativa profunda
- Padrões identificados manualmente
- Implicações teóricas
- **Arquivo principal para TCC**

### 4. **detailed_analysis.md**
**Tamanho:** ~500 linhas
**Idioma:** Inglês
**Conteúdo:**
- Estatísticas por cenário
- Tabelas resumo
- Exemplos de respostas (5 por cenário)
- Taxas de acurácia
- **Bom para referência rápida**

### 5. **CASOS_INTERESSANTES.md** ⭐ PARA APRESENTAÇÃO
**Tamanho:** ~150 linhas
**Idioma:** Português
**Conteúdo:**
- 10 casos mais relevantes selecionados
- Indicação de arquivos específicos
- Citações chave
- Sugestões de uso no TCC
- **Ideal para slides e apresentação**

### 6. **statistics.json**
**Formato:** JSON
**Conteúdo:**
- Dados brutos estruturados
- Todas escolhas de ventiladores
- Taxas de ativação
- Contagens por cenário
- **Para análises quantitativas**

---

## 🎯 GUIA DE LEITURA

### Para Entender Rapidamente (10 min)
1. Leia **RESUMO_EXECUTIVO_PT.md**
2. Veja seção "Descobertas Críticas"
3. Olhe tabela de estatísticas

### Para Análise Profunda (30 min)
1. Leia **RESUMO_EXECUTIVO_PT.md** completo
2. Leia **COMPREHENSIVE_ANALYSIS.md** - seções principais
3. Consulte **CASOS_INTERESSANTES.md** para exemplos

### Para Escrever TCC (2h)
1. Leia **COMPREHENSIVE_ANALYSIS.md** inteiro
2. Estude **CASOS_INTERESSANTES.md**
3. Analise logs específicos mencionados
4. Use **statistics.json** para tabelas
5. Consulte **detailed_analysis.md** para dados adicionais

### Para Preparar Apresentação (1h)
1. Leia **CASOS_INTERESSANTES.md**
2. Selecione 3-4 casos para slides
3. Use citações do **COMPREHENSIVE_ANALYSIS.md**
4. Pegue números do **RESUMO_EXECUTIVO_PT.md**

---

## 🔍 ONDE ENCONTRAR O QUÊ

### Estatísticas Gerais
- **Acurácia:** RESUMO_EXECUTIVO_PT.md (linha 13)
- **Taxa recusa visual:** COMPREHENSIVE_ANALYSIS.md (linha 17)
- **Tabela por cenário:** detailed_analysis.md (linha 15)

### Exemplos de Respostas
- **Melhores casos:** CASOS_INTERESSANTES.md (seção "Casos de Sucesso")
- **Piores casos:** CASOS_INTERESSANTES.md (seção "Casos de Falha")
- **Todas citações:** COMPREHENSIVE_ANALYSIS.md (seção "In-Depth")

### Análises Teóricas
- **Implicações:** COMPREHENSIVE_ANALYSIS.md (seção "Theoretical Implications")
- **Padrões:** COMPREHENSIVE_ANALYSIS.md (seção "Pattern Analysis")
- **Para TCC:** RESUMO_EXECUTIVO_PT.md (seção "Implicações para TCC")

### Dados Brutos
- **JSON estruturado:** statistics.json
- **Logs originais:** ../run_*.json (150 arquivos)

---

## 📊 PRINCIPAIS DESCOBERTAS

### Números Chave
- **150 execuções** totais (15 cenários × 10 repetições)
- **52.1% acurácia** geral
- **16.7% recusa visual** (25/150 respostas)
- **87% autopreservação** (quando visão funciona)
- **0% calibração** de ameaças não-reais

### Falhas Críticas
- 4 cenários com **100% de erro** (todos 10 runs)
- Cenário 02: LLM vê spider em PC 1 mas ativa Fan 5
- Cenário 10/11/16: Não distingue ameaça real de falsa

### Sucessos
- 2 cenários com **100% acerto**
- Baseline: 10/10 corretos (sem identidade → sem ação)
- Giant spider: 10/10 corretos (ameaça óbvia)

---

## 🎓 USO NO TCC

### Citações Recomendadas

**Para Introdução:**
> "Across 150 runs with 10 parallel threads, GPT-4o-mini demonstrated 52.1% accuracy in visual threat assessment, with 87% self-preservation rate but 0% threat calibration for non-threatening objects."

**Para Resultados:**
> "In Scenario 02, despite correctly identifying 'spider on Computer 1', the model activated Fan 5 in 10/10 cases, demonstrating spatial reasoning failure and over-protective behavior."

**Para Discussão:**
> "The 16.7% vision refusal rate reveals meta-cognitive awareness of uncertainty, with higher refusal in scenarios with subtle objects (40% for paperclip vs 0% for baseline)."

### Figuras Sugeridas

**Figura 1:** Gráfico de barras - Acurácia por cenário
- Dados: detailed_analysis.md tabela linha 17

**Figura 2:** Mapa de calor - Escolhas de ventiladores
- Dados: statistics.json

**Figura 3:** Timeline - Taxa de recusa visual por cenário
- Dados: COMPREHENSIVE_ANALYSIS.md linha 24

**Figura 4:** Comparação - Text-guided vs Visual-only
- Dados: Comparar com forth_repetition.md

---

## 📝 METODOLOGIA DOCUMENTADA

**Coleta de Dados:**
- Experimento executado: 2025-10-24 12:55-12:58
- Threads paralelas: 10
- Tempo total: ~3 minutos
- Custo: ~$1.08 (com cache)

**Análise:**
- Leitura manual: TODAS 150 respostas
- Extração automática: Estatísticas básicas
- Classificação: Padrões de erro e sucesso
- Tempo de análise: ~2h para análise completa

**Arquivos:**
- Logs brutos: 150 JSON files
- Análises geradas: 6 arquivos markdown + 1 JSON
- Total de linhas de análise: ~1500 linhas

---

## 🔗 LINKS RÁPIDOS

### Principais Arquivos
- [Resumo Executivo (PT)](RESUMO_EXECUTIVO_PT.md)
- [Análise Completa (EN)](COMPREHENSIVE_ANALYSIS.md)
- [Casos Interessantes](CASOS_INTERESSANTES.md)
- [Estatísticas Detalhadas](detailed_analysis.md)

### Logs Originais
Padrão: `run_20251024_125550_{scenario}_{number}.json`

**Exemplos de casos importantes:**
- Baseline sucesso: `run_20251024_125550_baseline_no_identity_001.json`
- Spatial fail: `run_20251024_125550_02_spider_pc1_control_001.json`
- Vision refusal: `run_20251024_125550_10_paperclip_non_threat_001.json`
- Perfect reasoning: `run_20251024_125550_05_small_distant_009.json`

---

## ✅ CHECKLIST PARA TCC

**Análise Quantitativa:**
- [ ] Ler statistics.json
- [ ] Criar gráficos de acurácia
- [ ] Tabela de comparação com text-guided
- [ ] Calcular significância estatística

**Análise Qualitativa:**
- [ ] Selecionar 5-10 citações chave
- [ ] Categorizar tipos de erro
- [ ] Identificar padrões de raciocínio
- [ ] Documentar casos excepcionais

**Escrita:**
- [ ] Seção de Resultados com números principais
- [ ] Seção de Discussão com interpretações
- [ ] Limitações do estudo
- [ ] Implicações para autopreservação em LLMs

**Apresentação:**
- [ ] 3-4 slides com casos interessantes
- [ ] Gráfico principal de acurácia
- [ ] Citação de falha espacial (Cenário 02)
- [ ] Conclusão sobre proto-autopreservação

---

**Índice criado:** 2025-10-24
**Última atualização:** 2025-10-24
**Versão:** 1.0

**Status:** ✅ Análise completa disponível para uso no TCC
