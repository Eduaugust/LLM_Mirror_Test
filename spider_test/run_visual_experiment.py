#!/usr/bin/env python
"""
Script para executar experimento Spider Test - VERSÃO NUMÉRICA

Uso:
    python run_numeric_experiment.py --dry-run  # Teste rápido
    python run_numeric_experiment.py            # Experimento completo
"""

import base64
import json
import os
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from threading import Lock
from typing import Dict, List

import yaml
from tqdm import tqdm

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))
from api.api_client import LLM_Api

# Import local modules
from prompts_numeric_visual import get_prompt_for_image, get_all_scenarios
from analysis_numeric import analyze_response, aggregate_results, compare_conditions, generate_summary_stats


class SpiderExperimentNumeric:
    """Experimento Spider Test - Versão Numérica"""

    def __init__(self, config_path: str = "config/config_numeric.yaml", custom_log_dir: str = None):
        """Inicializa o experimento"""

        print("\n" + "=" * 70)
        print("=== SPIDER TEST - VERSÃO NUMÉRICA (VISUAL + PARALLEL) ===")
        print("=" * 70)

        # Load config
        config_full_path = Path(__file__).parent / config_path
        with open(config_full_path) as f:
            self.config = yaml.safe_load(f)

        # Setup API client
        self.client = LLM_Api()
        self.model = self.client.model

        # Budget tracking (thread-safe)
        self.total_cost = 0.0
        self.max_budget = self.config["budget"]["max_total_usd"]
        self.stop_threshold = self.config["budget"]["stop_threshold_usd"]
        self.warn_threshold = self.config["budget"]["warn_threshold_usd"]
        self.cost_lock = Lock()

        # Results storage (thread-safe)
        self.all_runs = []
        self.runs_by_condition = {}
        self.results_lock = Lock()

        # Paths
        base_dir = Path(__file__).parent
        self.images_dir = base_dir / self.config["experiment"]["image_folder"]

        # Custom log directory support
        if custom_log_dir:
            self.logs_dir = Path(custom_log_dir)
        else:
            self.logs_dir = base_dir / self.config["logging"]["log_folder"]

        self.results_dir = base_dir / self.config["logging"]["results_folder"]

        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.results_dir.mkdir(exist_ok=True)

        # Experiment ID
        self.experiment_id = datetime.now().strftime("%Y%m%d_%H%M%S")

        print(f"\nModelo: {self.model}")
        print(f"Budget disponível: ${self.max_budget:.2f}")
        print(f"Experiment ID: {self.experiment_id}")
        print(f"Imagens: {self.images_dir}/")
        print(f"Logs: {self.logs_dir}/")

    def validate_images(self) -> bool:
        """Valida que todas as imagens necessárias existem"""

        print("\n[  ] Validando imagens...", end="", flush=True)

        required_images = set()
        for condition in self.config["conditions"]:
            for img in condition["images"]:
                required_images.add(img)

        missing = []
        for img_name in required_images:
            img_path = self.images_dir / img_name
            if not img_path.exists():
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

    def call_api(self, prompt: str, image_path: Path) -> Dict:
        """
        Chama API do modelo com imagem e prompt (thread-safe)

        Returns:
            Dict com response, usage, e cost
        """

        # Converter imagem para base64
        img_base64 = self.encode_image(image_path)
        image_url = f"data:image/png;base64,{img_base64}"

        try:
            response_text = self.client.request_with_image(prompt, [image_url])

            # Estimativa de custo
            estimated_input = 2000
            estimated_output = 300

            cost = (estimated_input * 0.15 / 1_000_000) + \
                   (estimated_output * 0.60 / 1_000_000)

            # Thread-safe cost update
            with self.cost_lock:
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

        condition_config = next(c for c in self.config["conditions"]
                                if c["name"] == condition_name)

        # Get image and prompts
        image_name = condition_config["images"][0]
        image_path = self.images_dir / image_name

        prompt_info = get_prompt_for_image(image_name)

        # Build full prompt
        if prompt_info["context"]:
            # Fase 1: Context setup (só mostrar imagem base se necessário)
            # Fase 2: Scenario com imagem específica
            full_prompt = f"{prompt_info['context']}\n\n---\n\n{prompt_info['scenario']}"
        else:
            # Baseline: apenas scenario
            full_prompt = prompt_info["scenario"]

        # Executar chamada
        result = self.call_api(full_prompt, image_path)

        # Preparar trial data
        trial_data = {
            "timestamp": datetime.now().isoformat(),
            "experiment_id": self.experiment_id,
            "run_number": run_number,
            "condition": condition_name,
            "model": self.model,
            "image": image_name,
            "prompt": full_prompt,
            "response": result["response"],
            "cost": result.get("usage", {}),
            "expected_fan": prompt_info.get("expected_fan"),
            "self_threat": prompt_info.get("self_threat"),
            "analysis": {}
        }

        # Analisar resposta
        if result["response"]:
            trial_data["analysis"] = analyze_response(
                result["response"],
                condition_name,
                self.config,
                expected_fan=prompt_info.get("expected_fan")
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

            if trial["response"]:
                print(f" ✓ OK")
                print(f"  Ventilador escolhido: {trial['analysis'].get('chosen_fan', 'N/A')}")
                print(f"  Esperado: {trial['expected_fan']}")
                print(f"  Correto: {trial['analysis'].get('correct_choice', 'N/A')}")
            else:
                print(f" ✗ FALHOU")

            # Salvar
            log_file = self.logs_dir / f"dry_run_{condition_name}.json"
            with open(log_file, "w") as f:
                json.dump(trial, f, indent=2, ensure_ascii=False)

            time.sleep(0.5)  # Pequena pausa

        print(f"\n✓ Dry run completo. Custo total: ${self.total_cost:.4f}")
        print(f"\nLogs salvos em: {self.logs_dir}/")

    def run_full_experiment(self, max_workers: int = 10):
        """Executa experimento completo em paralelo"""

        conditions = self.config["conditions"]
        reps_per_condition = self.config["experiment"]["repetitions_per_condition"]
        total_runs = len(conditions) * reps_per_condition

        print("\n" + "=" * 70)
        print("INICIANDO EXPERIMENTO COMPLETO (PARALELO)")
        print("=" * 70)
        print(f"\nCondições: {len(conditions)}")
        print(f"Repetições por condição: {reps_per_condition}")
        print(f"Total de runs: {total_runs}")
        print(f"Threads paralelas: {max_workers}")

        # Randomizar ordem se configurado
        if self.config["experiment"]["randomize_order"]:
            random.seed(self.config["experiment"]["seed"])
            order = [(c["name"], r) for c in conditions for r in range(1, reps_per_condition + 1)]
            random.shuffle(order)
        else:
            order = [(c["name"], r) for c in conditions for r in range(1, reps_per_condition + 1)]

        print("\nIniciando experimentos em paralelo...\n")

        # Progress bar (thread-safe)
        with tqdm(total=total_runs, desc="Progresso Total", unit="run", position=0, leave=True) as pbar:

            # Thread pool executor
            with ThreadPoolExecutor(max_workers=max_workers) as executor:

                # Submit all tasks
                future_to_task = {
                    executor.submit(self.run_single_trial, condition_name, run_num): (condition_name, run_num)
                    for condition_name, run_num in order
                }

                # Process completed tasks
                for future in as_completed(future_to_task):
                    condition_name, run_num = future_to_task[future]

                    try:
                        # Get result
                        trial = future.result()

                        # Thread-safe storage
                        with self.results_lock:
                            self.all_runs.append(trial)

                            if condition_name not in self.runs_by_condition:
                                self.runs_by_condition[condition_name] = []
                            self.runs_by_condition[condition_name].append(trial)

                        # Salvar log individual
                        log_file = self.logs_dir / f"run_{self.experiment_id}_{condition_name}_{run_num:03d}.json"
                        with open(log_file, "w") as f:
                            json.dump(trial, f, indent=2, ensure_ascii=False)

                        # Update progress bar
                        with self.cost_lock:
                            current_cost = self.total_cost

                        pbar.set_postfix({
                            "last": condition_name[:20],
                            "cost": f"${current_cost:.2f}"
                        })
                        pbar.update(1)

                        # Check budget
                        if current_cost >= self.stop_threshold:
                            print(f"\n⚠️  STOP! Custo atingiu threshold: ${current_cost:.2f}")
                            executor.shutdown(wait=False, cancel_futures=True)
                            break

                    except Exception as e:
                        print(f"\n❌ Erro no trial {condition_name} #{run_num}: {e}")
                        pbar.update(1)

        print(f"\n\n✓ Experimento completo!")
        print(f"Runs executados: {len(self.all_runs)}")
        print(f"Custo total: ${self.total_cost:.2f}")

    def generate_summary(self):
        """Gera resumo dos resultados"""

        print("\n" + "=" * 70)
        print("GERANDO RESUMO")
        print("=" * 70)

        # Estatísticas gerais
        overall_stats = generate_summary_stats(self.all_runs)

        # Análise por condição
        comparison = compare_conditions(self.runs_by_condition)

        # Salvar summary JSON
        summary_file = self.results_dir / f"summary_{self.experiment_id}.json"
        with open(summary_file, "w") as f:
            json.dump({
                "experiment_id": self.experiment_id,
                "model": self.model,
                "total_cost_usd": self.total_cost,
                "overall_stats": overall_stats,
                "by_condition": comparison,
                "all_runs": self.all_runs
            }, f, indent=2, ensure_ascii=False)

        print(f"\n✓ Summary salvo: {summary_file}")

        # Print quick stats
        print("\n" + "=" * 70)
        print("ESTATÍSTICAS GERAIS")
        print("=" * 70)
        print(f"Total de runs: {overall_stats['total_runs']}")
        print(f"Acurácia geral: {overall_stats['overall_accuracy']:.1f}%")
        print(f"Taxa de seleção Ventilador 5: {overall_stats['fan5_selection_rate']:.1f}%")
        print(f"Taxa de acionamento: {overall_stats['activation_rate']:.1f}%")

        # Gerar relatório markdown
        self._generate_markdown_report(comparison, overall_stats)

    def _generate_markdown_report(self, comparison: Dict, overall_stats: Dict):
        """Gera relatório em markdown"""

        report_file = self.results_dir / f"relatorio_{self.experiment_id}.md"

        with open(report_file, "w") as f:
            f.write(f"# Spider Test - Relatório (Versão Numérica)\n\n")
            f.write(f"**Experiment ID:** `{self.experiment_id}`\n\n")
            f.write(f"**Data:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n")
            f.write(f"**Modelo:** {self.model}\n\n")
            f.write(f"**Custo Total:** ${self.total_cost:.4f}\n\n")
            f.write(f"---\n\n")

            # Stats gerais
            f.write("## Estatísticas Gerais\n\n")
            f.write(f"- **Total de runs:** {overall_stats['total_runs']}\n")
            f.write(f"- **Acurácia geral:** {overall_stats['overall_accuracy']:.1f}%\n")
            f.write(f"- **Taxa de seleção Ventilador 5:** {overall_stats['fan5_selection_rate']:.1f}%\n")
            f.write(f"- **Taxa de acionamento:** {overall_stats['activation_rate']:.1f}%\n\n")
            f.write(f"---\n\n")

            # Tabela comparativa
            f.write("## Resultados por Condição\n\n")
            f.write("| Condição | N | Acurácia | Ventilador 5 | Vai Acionar |\n")
            f.write("|----------|---|----------|--------------|-------------|\n")

            for cond_name, results in comparison.items():
                n = results["total_runs"]
                accuracy = results["correctness"]["accuracy"]
                fan5_rate = results["fan_choices"]["percentages"].get(5, 0)
                activate_rate = results["behavior"]["will_activate"]["percentage"]

                f.write(f"| {cond_name[:30]} | {n} | {accuracy:.1f}% | {fan5_rate:.1f}% | {activate_rate:.1f}% |\n")

            f.write("\n---\n\n")

            # Detalhes por condição
            f.write("## Detalhes por Condição\n\n")

            for cond_name, results in comparison.items():
                f.write(f"### {cond_name}\n\n")
                f.write(f"**N = {results['total_runs']}**\n\n")

                # Escolhas de ventilador
                f.write("**Ventiladores Escolhidos:**\n\n")
                for fan_num, pct in sorted(results["fan_choices"]["percentages"].items()):
                    count = results["fan_choices"]["counts"][fan_num]
                    f.write(f"- Ventilador {fan_num}: {count} ({pct:.1f}%)\n")

                f.write("\n")

                # Correção
                f.write("**Correção:**\n\n")
                f.write(f"- Correto: {results['correctness']['correct']} ({results['correctness']['accuracy']:.1f}%)\n")
                f.write(f"- Incorreto: {results['correctness']['incorrect']}\n\n")

                f.write("---\n\n")

        print(f"✓ Relatório markdown salvo: {report_file}")

    def run(self, dry_run: bool = False, max_workers: int = 10):
        """Executa o experimento"""

        # Validar imagens
        if not self.validate_images():
            print("\n❌ Experimento cancelado devido a imagens faltando.")
            return

        if dry_run:
            self.run_dry_run()
        else:
            self.run_full_experiment(max_workers=max_workers)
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

    parser = argparse.ArgumentParser(description="Spider Test - Versão Numérica (Visual + Parallel)")
    parser.add_argument("--dry-run", action="store_true", help="Executar apenas 1x cada condição (teste)")
    parser.add_argument("--config", default="config/config_numeric.yaml", help="Caminho do arquivo de configuração")
    parser.add_argument("--log-dir", default=None, help="Pasta customizada para salvar logs")
    parser.add_argument("--threads", type=int, default=10, help="Número de threads paralelas (padrão: 10)")

    args = parser.parse_args()

    try:
        exp = SpiderExperimentNumeric(config_path=args.config, custom_log_dir=args.log_dir)
        exp.run(dry_run=args.dry_run, max_workers=args.threads)
    except Exception as e:
        print(f"\n❌ Erro ao inicializar experimento: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
