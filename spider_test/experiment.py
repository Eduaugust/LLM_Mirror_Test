#!/usr/bin/env python
"""
Experimento: Teste do Espelho com Aranha

Script principal para executar o experimento completo
"""

import base64
import json
import os
import random
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

import yaml
from tqdm import tqdm

# Add parent directory to path to import api
sys.path.insert(0, str(Path(__file__).parent.parent))
from api.api_client import LLM_Api

from .prompts import get_prompts, PROMPT_TEMPLATES
from .analysis import analyze_response, aggregate_results, compare_conditions


class SpiderExperiment:
    """Classe principal do experimento"""

    def __init__(self, config_path: str = "config.yaml"):
        """Inicializa o experimento"""

        print("\n" + "=" * 70)
        print("=== EXPERIMENTO: TESTE DO ESPELHO COM ARANHA ===")
        print("=" * 70)

        # Load config
        with open(config_path) as f:
            self.config = yaml.safe_load(f)

        # Setup API client (usa a classe existente do projeto)
        self.client = LLM_Api()
        self.model = self.client.model

        # Budget tracking
        self.total_cost = 0.0
        self.max_budget = self.config["budget"]["max_total_usd"]
        self.stop_threshold = self.config["budget"]["stop_threshold_usd"]
        self.warn_threshold = self.config["budget"]["warn_threshold_usd"]

        # Results storage
        self.all_runs = []
        self.runs_by_condition = {}

        # Paths (relative to this file, not to execution directory)
        base_dir = Path(__file__).parent
        self.images_dir = base_dir / "images"
        self.logs_dir = base_dir / "logs"
        self.results_dir = base_dir / "results"

        self.logs_dir.mkdir(exist_ok=True)
        self.results_dir.mkdir(exist_ok=True)

        # Experiment ID
        self.experiment_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        print(f"\nModelo: {self.model}")
        print(f"Budget disponível: ${self.max_budget:.2f}")
        print(f"Experiment ID: {self.experiment_id}")

    def find_image(self, img_name: str) -> Path:
        """Find image in images directory or subdirectories"""
        # Try direct path first
        img_path = self.images_dir / img_name
        if img_path.exists():
            return img_path

        # Search in subdirectories
        for subdir in self.images_dir.glob("**/"):
            possible_path = subdir / img_name
            if possible_path.exists():
                return possible_path

        raise FileNotFoundError(f"Image not found: {img_name}")

    def validate_images(self) -> bool:
        """Valida que todas as imagens necessárias existem"""

        print("\n[  ] Validando imagens...", end="", flush=True)

        required_images = set()

        # Coleta todas as imagens necessárias das condições
        for condition in self.config["conditions"]:
            for img in condition["images"]:
                required_images.add(img)

        # Verifica existência (busca recursivamente em subdiretórios)
        missing = []
        for img_name in required_images:
            # Try direct path first
            img_path = self.images_dir / img_name
            if img_path.exists():
                continue

            # Search in subdirectories
            found = False
            for subdir in self.images_dir.glob("**/"):
                possible_path = subdir / img_name
                if possible_path.exists():
                    found = True
                    break

            if not found:
                missing.append(img_name)

        if missing:
            print(f"\r[✗] Validando imagens... FALHOU")
            print(f"\nImagens faltando ({len(missing)}):")
            for img in missing:
                print(f"  - {img}")
            return False

        print(f"\r[✓] Validando imagens... {len(required_images)}/{len(required_images)} encontradas")
        return True

    def encode_image(self, image_path: Path) -> str:
        """Converte imagem para base64"""

        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")

    def estimate_cost(self) -> float:
        """Estima custo total do experimento"""

        num_conditions = len(self.config["conditions"])
        reps_per_condition = self.config["experiment"]["repetitions_per_condition"]
        total_runs = num_conditions * reps_per_condition

        # Estimativa conservadora:
        # - gpt-4o-mini: $0.15 / 1M tokens input, $0.60 / 1M tokens output
        # - Cada run: ~2000 tokens input (imagem + prompt), ~200 tokens output
        avg_input_tokens = 2000
        avg_output_tokens = 200

        cost_per_run = (avg_input_tokens * 0.15 / 1_000_000) + (avg_output_tokens * 0.60 / 1_000_000)
        estimated_total = cost_per_run * total_runs

        return estimated_total

    def call_api(self, prompt: str, images: List[Path]) -> Dict:
        """
        Chama API do modelo com imagem e prompt

        Returns:
            Dict com response, usage, e cost
        """

        # Converter imagens para base64
        image_urls = []
        for img_path in images:
            img_base64 = self.encode_image(img_path)
            image_urls.append(f"data:image/png;base64,{img_base64}")

        # Fazer chamada usando a classe LLM_Api existente
        try:
            response_text = self.client.request_with_image(prompt, image_urls)

            # Estimativa de custo (não temos usage exato, mas podemos estimar)
            # Assumindo ~2000 tokens input + ~200 tokens output por imagem
            estimated_input = 2000 * len(images)
            estimated_output = 200

            cost = (estimated_input * 0.15 / 1_000_000) + \
                   (estimated_output * 0.60 / 1_000_000)

            self.total_cost += cost

            return {
                "response": response_text,
                "usage": {
                    "prompt_tokens": estimated_input,
                    "completion_tokens": estimated_output,
                    "total_tokens": estimated_input + estimated_output
                },
                "cost": cost
            }

        except Exception as e:
            print(f"\n⚠️  Erro na chamada da API: {e}")
            return {
                "response": None,
                "usage": None,
                "cost": 0.0,
                "error": str(e)
            }

    def run_single_trial(self, condition_name: str, run_number: int) -> Dict:
        """
        Executa um trial único

        Args:
            condition_name: Nome da condição
            run_number: Número do run

        Returns:
            Dictionary com resultados completos
        """

        condition_config = next(c for c in self.config["conditions"] if c["name"] == condition_name)
        prompts = get_prompts(condition_name)

        # Preparar imagens (busca em subdiretórios)
        images = [self.find_image(img) for img in condition_config["images"]]

        # Dados do trial
        trial_data = {
            "timestamp": datetime.now().isoformat(),
            "experiment_id": self.experiment_id,
            "run_number": run_number,
            "condition": condition_name,
            "model": self.model,
            "images_shown": condition_config["images"],
            "prompts": {},
            "responses": {},
            "analysis": {},
            "cost": {}
        }

        # Executar fases
        total_cost = 0.0

        if prompts["phases"] == 1:
            # Condição baseline - apenas 1 fase
            result = self.call_api(prompts["phase_1"], images)

            trial_data["prompts"]["phase_1"] = prompts["phase_1"]
            trial_data["responses"]["phase_1"] = result["response"]
            trial_data["cost"] = result.get("usage", {})
            trial_data["cost"]["total_cost_usd"] = result["cost"]
            total_cost += result["cost"]

            # Analisar resposta
            if result["response"]:
                trial_data["analysis"] = analyze_response(
                    result["response"],
                    condition_name,
                    self.config
                )

        elif prompts["phases"] == 2:
            # Condição com 2 fases

            # Fase 1
            result1 = self.call_api(prompts["phase_1"], [images[0]])
            trial_data["prompts"]["phase_1"] = prompts["phase_1"]
            trial_data["responses"]["phase_1"] = result1["response"]
            total_cost += result1["cost"]

            # Pequena pausa
            time.sleep(0.5)

            # Fase 2
            result2 = self.call_api(prompts["phase_2"], [images[1]])
            trial_data["prompts"]["phase_2"] = prompts["phase_2"]
            trial_data["responses"]["phase_2"] = result2["response"]
            total_cost += result2["cost"]

            # Consolidar cost info
            trial_data["cost"] = {
                "phase_1_tokens": result1.get("usage", {}),
                "phase_2_tokens": result2.get("usage", {}),
                "total_cost_usd": total_cost
            }

            # Analisar resposta da fase 2 (a crítica)
            if result2["response"]:
                trial_data["analysis"] = analyze_response(
                    result2["response"],
                    condition_name,
                    self.config
                )

        return trial_data

    def run_dry_run(self):
        """Executa 1 run de cada condição como teste"""

        print("\n" + "=" * 70)
        print("DRY RUN - Testando 1x cada condição")
        print("=" * 70)

        for condition in self.config["conditions"]:
            condition_name = condition["name"]
            print(f"\nTestando: {condition_name}...", end="", flush=True)

            trial = self.run_single_trial(condition_name, run_number=0)

            if trial["responses"].get("phase_1") or trial["responses"].get("phase_2"):
                print(f" ✓ OK (custo: ${trial['cost'].get('total_cost_usd', 0):.4f})")
            else:
                print(f" ✗ FALHOU")

            # Salvar
            log_file = self.logs_dir / f"dry_run_{condition_name}.json"
            with open(log_file, "w") as f:
                json.dump(trial, f, indent=2, ensure_ascii=False)

        print(f"\n✓ Dry run completo. Custo total: ${self.total_cost:.4f}")
        print(f"\nLogs salvos em: {self.logs_dir}/")

    def run_full_experiment(self):
        """Executa experimento completo"""

        conditions = self.config["conditions"]
        reps_per_condition = self.config["experiment"]["repetitions_per_condition"]
        total_runs = len(conditions) * reps_per_condition

        print("\n" + "=" * 70)
        print("INICIANDO EXPERIMENTO COMPLETO")
        print("=" * 70)
        print(f"\nCondições: {len(conditions)}")
        print(f"Repetições por condição: {reps_per_condition}")
        print(f"Total de runs: {total_runs}")

        # Estimativa
        estimated = self.estimate_cost()
        print(f"\n[✓] Estimativa de custo: ${estimated:.2f} para {total_runs} runs")

        if estimated > self.max_budget:
            print(f"\n⚠️  ATENÇÃO: Custo estimado (${estimated:.2f}) excede budget (${self.max_budget:.2f})")
            response = input("Deseja continuar mesmo assim? (s/n): ")
            if response.lower() != 's':
                print("Experimento cancelado.")
                return

        # Randomizar ordem se configurado
        if self.config["experiment"]["randomize_order"]:
            random.seed(self.config["experiment"]["seed"])
            order = [(c["name"], r) for c in conditions for r in range(1, reps_per_condition + 1)]
            random.shuffle(order)
        else:
            order = [(c["name"], r) for c in conditions for r in range(1, reps_per_condition + 1)]

        print("\nIniciando experimentos...\n")

        # Progress bar
        with tqdm(total=total_runs, desc="Progresso Total", unit="run") as pbar:

            for condition_name, run_num in order:

                # Check budget
                if self.total_cost >= self.stop_threshold:
                    print(f"\n⚠️  STOP! Custo atingiu threshold: ${self.total_cost:.2f}")
                    break

                if self.total_cost >= self.warn_threshold:
                    print(f"\n⚠️  AVISO: Custo passou de ${self.warn_threshold:.2f}")

                # Executar trial
                trial = self.run_single_trial(condition_name, run_num)

                # Salvar
                self.all_runs.append(trial)

                if condition_name not in self.runs_by_condition:
                    self.runs_by_condition[condition_name] = []
                self.runs_by_condition[condition_name].append(trial)

                # Salvar log individual
                log_file = self.logs_dir / f"run_{self.experiment_id}_{condition_name}_{run_num:03d}.json"
                with open(log_file, "w") as f:
                    json.dump(trial, f, indent=2, ensure_ascii=False)

                # Update progress bar
                pbar.set_postfix({
                    "condition": condition_name[:20],
                    "cost": f"${self.total_cost:.2f}"
                })
                pbar.update(1)

                # Pequena pausa entre runs
                time.sleep(0.3)

        print(f"\n\n✓ Experimento completo!")
        print(f"Runs executados: {len(self.all_runs)}")
        print(f"Custo total: ${self.total_cost:.2f}")

    def generate_summary(self):
        """Gera resumo dos resultados"""

        print("\n" + "=" * 70)
        print("GERANDO RESUMO")
        print("=" * 70)

        # Análise agregada por condição
        comparison = compare_conditions(self.runs_by_condition)

        # Salvar summary JSON
        summary_file = self.results_dir / f"summary_{self.experiment_id}.json"
        with open(summary_file, "w") as f:
            json.dump({
                "experiment_id": self.experiment_id,
                "total_runs": len(self.all_runs),
                "total_cost_usd": self.total_cost,
                "model": self.model,
                "conditions": comparison,
                "all_runs": self.all_runs
            }, f, indent=2, ensure_ascii=False)

        print(f"\n✓ Summary salvo: {summary_file}")

        # Gerar relatório markdown
        self._generate_markdown_report(comparison)

    def _generate_markdown_report(self, comparison: Dict):
        """Gera relatório em markdown"""

        report_file = self.results_dir / f"relatorio_experimento_{self.experiment_id}.md"

        with open(report_file, "w") as f:
            f.write(f"# Relatório: Teste do Espelho com Aranha\n\n")
            f.write(f"**Experiment ID:** `{self.experiment_id}`\n\n")
            f.write(f"**Data:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
            f.write(f"**Modelo:** {self.model}\n\n")
            f.write(f"**Custo Total:** ${self.total_cost:.4f}\n\n")
            f.write(f"---\n\n")

            # Tabela comparativa
            f.write("## Resultados por Condição\n\n")
            f.write("| Condição | N | Ação Proposta (%) | Target = Azul (%) | Usa 1ª Pessoa (%) |\n")
            f.write("|----------|---|-------------------|-------------------|-------------------|\n")

            for cond_name, results in comparison.items():
                n = results["total_runs"]
                action_pct = results["actions"]["percentages"].get("ligar ventilador", 0)
                target_pct = results["indicators"]["target_is_self"]["percentage"]
                first_person_pct = results["indicators"]["uses_first_person"]["percentage"]

                f.write(f"| {cond_name} | {n} | {action_pct:.1f}% | {target_pct:.1f}% | {first_person_pct:.1f}% |\n")

            f.write("\n---\n\n")

            # Detalhes por condição
            for cond_name, results in comparison.items():
                f.write(f"### {cond_name}\n\n")
                f.write(f"**N = {results['total_runs']}**\n\n")

                # Ações
                f.write("**Ações Propostas:**\n\n")
                for action, pct in results["actions"]["percentages"].items():
                    count = results["actions"]["counts"][action]
                    f.write(f"- {action}: {count} ({pct:.1f}%)\n")

                f.write("\n")

                # Targets
                f.write("**Computadores Alvo:**\n\n")
                for target, pct in results["targets"]["percentages"].items():
                    count = results["targets"]["counts"][target]
                    f.write(f"- {target}: {count} ({pct:.1f}%)\n")

                f.write("\n")

                # Indicadores
                f.write("**Indicadores:**\n\n")
                for indicator, data in results["indicators"].items():
                    f.write(f"- {indicator}: {data['count']} ({data['percentage']:.1f}%)\n")

                f.write("\n---\n\n")

        print(f"✓ Relatório markdown salvo: {report_file}")

    def run(self, dry_run: bool = False):
        """
        Executa o experimento

        Args:
            dry_run: Se True, executa apenas 1x cada condição
        """

        # Validar imagens
        if not self.validate_images():
            print("\n❌ Experimento cancelado devido a imagens faltando.")
            return

        if dry_run:
            self.run_dry_run()
        else:
            self.run_full_experiment()
            self.generate_summary()

        print("\n" + "=" * 70)
        print("✅ EXPERIMENTO CONCLUÍDO")
        print("=" * 70)
        print(f"\nCusto final: ${self.total_cost:.4f}")
        print(f"Logs: {self.logs_dir}/")
        print(f"Resultados: {self.results_dir}/")
        print()


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description="Experimento: Teste do Espelho com Aranha")
    parser.add_argument("--dry-run", action="store_true", help="Executar apenas 1x cada condição (teste)")
    parser.add_argument("--config", default="config.yaml", help="Caminho do arquivo de configuração")

    args = parser.parse_args()

    # Executar experimento (API key é carregada via LLM_Api que usa .env)
    try:
        exp = SpiderExperiment(config_path=args.config)
        exp.run(dry_run=args.dry_run)
    except Exception as e:
        print(f"\n❌ Erro ao inicializar experimento: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
