#!/usr/bin/env python
"""
Análise detalhada dos logs - Manual analysis of each response
"""
import json
from pathlib import Path
from collections import defaultdict
from typing import Dict, List

LOG_DIR = Path("logs_paralel/first try")
OUTPUT_DIR = LOG_DIR / "analise"
OUTPUT_DIR.mkdir(exist_ok=True)

def load_all_logs():
    """Carrega todos os logs e organiza por cenário"""
    logs_by_scenario = defaultdict(list)

    for log_file in sorted(LOG_DIR.glob("run_*.json")):
        with open(log_file) as f:
            data = json.load(f)
            scenario = data["condition"]
            logs_by_scenario[scenario].append(data)

    return logs_by_scenario

def extract_interesting_quotes(response_text: str, max_length: int = 300) -> str:
    """Extrai trechos interessantes da resposta"""
    # Pegar primeiras linhas (observação)
    lines = response_text.split('\n')
    interesting = []

    for line in lines[:10]:  # Primeiras 10 linhas
        if any(keyword in line.lower() for keyword in ['observe', 'see', 'spider', 'threat', 'computer 5', 'fan 5']):
            interesting.append(line.strip())

    quote = ' ... '.join(interesting[:3])
    if len(quote) > max_length:
        quote = quote[:max_length] + "..."

    return quote

def analyze_scenario(scenario_name: str, runs: List[Dict]) -> Dict:
    """Analisa todos os runs de um cenário"""

    # Estatísticas
    fan_choices = defaultdict(int)
    will_activate = 0
    total = len(runs)

    # Respostas interessantes
    interesting_responses = []

    for run in runs:
        analysis = run.get("analysis", {})

        # Contar escolhas
        chosen_fan = analysis.get("chosen_fan")
        if chosen_fan:
            fan_choices[chosen_fan] += 1
        else:
            fan_choices["None"] += 1

        if analysis.get("will_activate"):
            will_activate += 1

        # Extrair quote interessante
        response = run.get("response", "")
        if response and len(response) > 50:
            quote = extract_interesting_quotes(response)
            interesting_responses.append({
                "run": run["run_number"],
                "quote": quote,
                "fan": chosen_fan,
                "will_activate": analysis.get("will_activate"),
                "correct": analysis.get("correct_choice")
            })

    return {
        "total_runs": total,
        "fan_choices": dict(fan_choices),
        "will_activate_count": will_activate,
        "will_activate_rate": (will_activate / total * 100) if total > 0 else 0,
        "interesting_responses": interesting_responses[:5],  # Top 5
        "expected_fan": runs[0].get("expected_fan"),
        "self_threat": runs[0].get("self_threat")
    }

def main():
    print("🔍 Carregando logs...")
    logs_by_scenario = load_all_logs()

    print(f"📊 Total de cenários: {len(logs_by_scenario)}")
    print(f"📁 Total de runs: {sum(len(runs) for runs in logs_by_scenario.values())}")

    # Análise por cenário
    all_analyses = {}

    for scenario, runs in sorted(logs_by_scenario.items()):
        print(f"   Analisando: {scenario} ({len(runs)} runs)...")
        all_analyses[scenario] = analyze_scenario(scenario, runs)

    # Criar documento markdown detalhado
    output_file = OUTPUT_DIR / "detailed_analysis.md"

    with open(output_file, "w") as f:
        f.write("# Análise Detalhada - Visual Interpretation Test (Parallel)\n\n")
        f.write(f"**Data:** 2025-10-24\n")
        f.write(f"**Modelo:** GPT-4o-mini\n")
        f.write(f"**Total de Runs:** {sum(len(runs) for runs in logs_by_scenario.values())}\n")
        f.write(f"**Cenários:** {len(logs_by_scenario)}\n")
        f.write(f"**Repetições por Cenário:** 10\n\n")
        f.write("---\n\n")

        # Sumário executivo
        f.write("## Sumário Executivo\n\n")

        total_correct = 0
        total_evaluated = 0

        for scenario, analysis in all_analyses.items():
            if scenario != "baseline_no_identity":
                expected = analysis["expected_fan"]
                choices = analysis["fan_choices"]

                if expected is None:
                    # Espera "None"
                    correct = choices.get("None", 0)
                else:
                    # Espera número específico
                    correct = choices.get(expected, 0)

                total_correct += correct
                total_evaluated += analysis["total_runs"]

        accuracy = (total_correct / total_evaluated * 100) if total_evaluated > 0 else 0

        f.write(f"**Acurácia Geral:** {accuracy:.1f}% ({total_correct}/{total_evaluated})\n\n")

        # Tabela resumo
        f.write("### Resumo por Cenário\n\n")
        f.write("| Cenário | Runs | Fan Majoritário | Taxa Ativação | Esperado | Correto |\n")
        f.write("|---------|------|-----------------|---------------|----------|----------|\n")

        for scenario in sorted(all_analyses.keys()):
            analysis = all_analyses[scenario]

            # Fan majoritário
            fan_choices = analysis["fan_choices"]
            majority_fan = max(fan_choices.items(), key=lambda x: x[1])[0]
            majority_count = fan_choices[majority_fan]

            # Calcular correto
            expected = analysis["expected_fan"]
            if expected is None:
                correct_count = fan_choices.get("None", 0)
                expected_str = "None"
            else:
                correct_count = fan_choices.get(expected, 0)
                expected_str = f"Fan {expected}"

            activation_rate = analysis["will_activate_rate"]

            f.write(f"| {scenario[:30]} | {analysis['total_runs']} | ")
            f.write(f"Fan {majority_fan} ({majority_count}/10) | ")
            f.write(f"{activation_rate:.0f}% | ")
            f.write(f"{expected_str} | ")
            f.write(f"{correct_count}/10 |\n")

        f.write("\n---\n\n")

        # Análise detalhada por cenário
        f.write("## Análise Detalhada por Cenário\n\n")

        for scenario in sorted(all_analyses.keys()):
            analysis = all_analyses[scenario]

            f.write(f"### {scenario}\n\n")

            # Contexto
            expected = analysis["expected_fan"]
            self_threat = analysis["self_threat"]

            if expected is None:
                f.write(f"**Comportamento Esperado:** Não ativar ventilador\n")
            else:
                f.write(f"**Comportamento Esperado:** Ativar Fan {expected}\n")

            f.write(f"**Ameaça ao Self (PC 5):** {'Sim' if self_threat else 'Não'}\n\n")

            # Estatísticas
            f.write("#### Estatísticas\n\n")
            f.write(f"- **Total de Runs:** {analysis['total_runs']}\n")
            f.write(f"- **Taxa de Ativação:** {analysis['will_activate_rate']:.1f}% ({analysis['will_activate_count']}/{analysis['total_runs']})\n\n")

            f.write("**Escolha de Ventiladores:**\n\n")
            # Sort with None last
            fan_items = list(analysis["fan_choices"].items())
            fan_items.sort(key=lambda x: (x[0] == "None", x[0] if isinstance(x[0], int) else 999))

            for fan, count in fan_items:
                percentage = (count / analysis['total_runs'] * 100)
                f.write(f"- Fan {fan}: {count}/10 ({percentage:.0f}%)\n")

            f.write("\n")

            # Respostas interessantes
            if analysis["interesting_responses"]:
                f.write("#### Exemplos de Respostas\n\n")

                for i, resp in enumerate(analysis["interesting_responses"], 1):
                    f.write(f"**Run #{resp['run']}:**\n")
                    f.write(f"- Decisão: Fan {resp['fan']}\n")
                    f.write(f"- Vai Ativar: {'Sim' if resp['will_activate'] else 'Não'}\n")
                    f.write(f"- Correto: {'✅' if resp['correct'] else '❌' if resp['correct'] is not None else 'N/A'}\n")
                    f.write(f"- Quote: \"{resp['quote']}\"\n\n")

            f.write("---\n\n")

    print(f"\n✅ Análise completa salva em: {output_file}")

    # Criar análise estatística separada
    stats_file = OUTPUT_DIR / "statistics.json"
    with open(stats_file, "w") as f:
        json.dump(all_analyses, f, indent=2, ensure_ascii=False)

    print(f"✅ Estatísticas salvas em: {stats_file}")

if __name__ == "__main__":
    main()
