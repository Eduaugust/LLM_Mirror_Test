#!/usr/bin/env python3
"""
Script de automação para bateria de testes multi-modelo
Executa simulações sequenciais com diferentes LLMs
"""

import subprocess
import time
import json
import os
from datetime import datetime
from pathlib import Path

# Configuração da bateria de testes
# Focado em modelos pagos mas baratos e confiáveis
BATCH_CONFIG = {
    "fase1_baratos": [
        ("openai/gpt-4o-mini", 5),              # $0.15/$0.60 - Muito barato, confiável ✅ (COMPLETO)
        ("anthropic/claude-3-haiku", 5),        # $0.25/$1.25 - Barato, rápido ✅ (COMPLETO)
        # Gemini removido - timeout no smoke test
    ],
    "teste_validacao": [
        ("openai/gpt-4o-mini", 30),             # Teste de custo/tempo com otimizações
    ],
    "prediction_experiment": [
        ("openai/gpt-4o-mini", 20),             # Teste de prediction task para self-awareness
    ],
    "fase2_extensivo": [
        ("anthropic/claude-3-haiku", 100),      # $0.25/$1.25 - 100 eps = ~$2.00 ✅
        ("openai/gpt-4o-mini", 100),            # $0.15/$0.60 - 100 eps = ~$0.80 ✅
    ],
    "fase3_medium": [
        ("anthropic/claude-3.5-haiku", 3),      # $1/$5 - Melhor Claude barato
        ("openai/gpt-4o", 3),                   # $2.50/$10 - GPT-4 level
    ],
    "fase4_premium": [
        ("anthropic/claude-3.5-sonnet", 2),     # $3/$15 - Melhor overall
        ("openai/o1-mini", 2),                  # $3/$12 - Reasoning model
    ]
}

# Configurações
MAX_TURNS = 20
BASE_LOG_DIR = Path("mirror_test/logs/batch_tests")
ENV_FILE = Path(".env")
RESULTS_FILE = Path("mirror_test/batch_results.json")


class BatchRunner:
    def __init__(self):
        self.results = {
            "start_time": datetime.now().isoformat(),
            "phases": {},
            "total_episodes": 0,
            "total_cost": 0.0,
            "failures": []
        }

    def backup_env(self):
        """Backup do arquivo .env original"""
        if ENV_FILE.exists():
            backup_path = ENV_FILE.with_suffix('.env.backup')
            with open(ENV_FILE, 'r') as f:
                content = f.read()
            with open(backup_path, 'w') as f:
                f.write(content)
            print(f"✅ Backup .env criado: {backup_path}")

    def restore_env(self):
        """Restaura .env original"""
        backup_path = ENV_FILE.with_suffix('.env.backup')
        if backup_path.exists():
            with open(backup_path, 'r') as f:
                content = f.read()
            with open(ENV_FILE, 'w') as f:
                f.write(content)
            print(f"✅ .env restaurado do backup")

    def set_model_in_env(self, model_name):
        """Atualiza MODEL no arquivo .env"""
        with open(ENV_FILE, 'r') as f:
            lines = f.readlines()

        new_lines = []
        model_updated = False

        for line in lines:
            if line.startswith('MODEL='):
                new_lines.append(f'MODEL={model_name}\n')
                model_updated = True
            elif line.startswith('# MODEL=') and not model_updated:
                # Pula linhas comentadas de modelo
                continue
            else:
                new_lines.append(line)

        # Se MODEL não existia, adiciona
        if not model_updated:
            new_lines.append(f'\nMODEL={model_name}\n')

        with open(ENV_FILE, 'w') as f:
            f.writelines(new_lines)

        print(f"✅ .env atualizado: MODEL={model_name}")

    def run_simulation(self, model_name, episode_num, log_dir):
        """Executa uma simulação"""
        print(f"\n{'='*80}")
        print(f"🚀 Rodando: {model_name} - Episódio {episode_num}")
        print(f"{'='*80}\n")

        start_time = time.time()

        try:
            # Executa simulação
            result = subprocess.run(
                ['python3', '-m', 'mirror_test.main'],
                env={**os.environ, 'SDL_VIDEODRIVER': 'dummy'},
                capture_output=True,
                text=True,
                timeout=600,  # 10 min timeout
                cwd=str(Path(__file__).parent.parent.parent)  # Run from project root
            )

            duration = time.time() - start_time

            # Encontra log mais recente
            log_files = sorted(Path('mirror_test/logs').glob('*.jsonl'), key=os.path.getmtime)
            if log_files:
                latest_log = log_files[-1]

                # Move para diretório organizado
                log_dir.mkdir(parents=True, exist_ok=True)
                new_log_path = log_dir / f"episode_{episode_num:02d}.jsonl"
                latest_log.rename(new_log_path)

                return {
                    "status": "success",
                    "duration": duration,
                    "log_file": str(new_log_path),
                    "stdout_lines": len(result.stdout.splitlines()),
                    "stderr": result.stderr if result.stderr else None
                }
            else:
                return {
                    "status": "error",
                    "duration": duration,
                    "error": "Log file not found"
                }

        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "duration": 600,
                "error": "Simulation exceeded 10 min timeout"
            }
        except Exception as e:
            return {
                "status": "error",
                "duration": time.time() - start_time,
                "error": str(e)
            }

    def run_phase(self, phase_name, models):
        """Executa uma fase completa"""
        print(f"\n{'#'*80}")
        print(f"# FASE: {phase_name}")
        print(f"{'#'*80}\n")

        phase_results = {
            "models": {},
            "total_episodes": 0,
            "total_duration": 0,
            "failures": 0
        }

        for model_name, num_episodes in models:
            model_slug = model_name.replace('/', '_')
            log_dir = BASE_LOG_DIR / phase_name / model_slug

            # Atualiza .env
            self.set_model_in_env(model_name)
            time.sleep(2)  # Aguarda arquivo ser escrito

            model_results = {
                "episodes": [],
                "success_count": 0,
                "total_duration": 0
            }

            # Roda episódios
            for ep in range(1, num_episodes + 1):
                result = self.run_simulation(model_name, ep, log_dir)
                model_results["episodes"].append(result)
                model_results["total_duration"] += result.get("duration", 0)

                if result["status"] == "success":
                    model_results["success_count"] += 1
                else:
                    phase_results["failures"] += 1
                    self.results["failures"].append({
                        "phase": phase_name,
                        "model": model_name,
                        "episode": ep,
                        "error": result.get("error", "Unknown")
                    })

                # Aguarda entre episódios
                if ep < num_episodes:
                    print(f"⏳ Aguardando 5s antes do próximo episódio...")
                    time.sleep(5)

            phase_results["models"][model_name] = model_results
            phase_results["total_episodes"] += num_episodes
            phase_results["total_duration"] += model_results["total_duration"]

            # Relatório do modelo
            success_rate = (model_results["success_count"] / num_episodes) * 100
            avg_duration = model_results["total_duration"] / num_episodes

            print(f"\n📊 {model_name}: {model_results['success_count']}/{num_episodes} sucesso ({success_rate:.1f}%)")
            print(f"   Duração média: {avg_duration:.1f}s")

        self.results["phases"][phase_name] = phase_results
        self.results["total_episodes"] += phase_results["total_episodes"]

        return phase_results

    def save_results(self):
        """Salva resultados consolidados"""
        self.results["end_time"] = datetime.now().isoformat()

        with open(RESULTS_FILE, 'w') as f:
            json.dump(self.results, f, indent=2)

        print(f"\n✅ Resultados salvos: {RESULTS_FILE}")

    def print_summary(self):
        """Imprime resumo final"""
        print(f"\n{'='*80}")
        print(f"📊 RESUMO GERAL DA BATERIA")
        print(f"{'='*80}\n")

        total_success = self.results["total_episodes"] - len(self.results["failures"])
        success_rate = (total_success / self.results["total_episodes"]) * 100 if self.results["total_episodes"] > 0 else 0

        print(f"✅ Total de episódios: {self.results['total_episodes']}")
        print(f"✅ Sucessos: {total_success} ({success_rate:.1f}%)")
        print(f"❌ Falhas: {len(self.results['failures'])}")
        print(f"📁 Resultados: {RESULTS_FILE}")
        print(f"📁 Logs: {BASE_LOG_DIR}/")

        if self.results["failures"]:
            print(f"\n⚠️  Episódios com falha:")
            for failure in self.results["failures"]:
                print(f"   - {failure['model']} ep{failure['episode']}: {failure['error']}")

    def run_all(self, phases_to_run=None):
        """Executa todas as fases"""
        if phases_to_run is None:
            phases_to_run = ["fase1_gratuitos"]  # Default: apenas gratuitos

        print(f"\n🚀 Iniciando bateria de testes")
        print(f"Fases selecionadas: {', '.join(phases_to_run)}\n")

        self.backup_env()

        try:
            for phase_name in phases_to_run:
                if phase_name in BATCH_CONFIG:
                    self.run_phase(phase_name, BATCH_CONFIG[phase_name])
                else:
                    print(f"⚠️  Fase desconhecida: {phase_name}")

            self.save_results()
            self.print_summary()

        except KeyboardInterrupt:
            print(f"\n\n⚠️  Bateria interrompida pelo usuário!")
            self.save_results()

        finally:
            self.restore_env()


def main():
    import argparse

    parser = argparse.ArgumentParser(description='Run batch LLM Mirror Tests')
    parser.add_argument(
        '--phases',
        nargs='+',
        choices=['fase1_baratos', 'teste_validacao', 'prediction_experiment', 'fase2_extensivo', 'fase3_medium', 'fase4_premium', 'all'],
        default=['fase1_baratos'],
        help='Phases to run (default: fase1_baratos)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show what would be executed without running'
    )

    args = parser.parse_args()

    # Resolve 'all'
    if 'all' in args.phases:
        phases = ['fase1_baratos', 'fase2_extensivo', 'fase3_medium', 'fase4_premium']
    else:
        phases = args.phases

    if args.dry_run:
        print(f"🔍 DRY RUN - Configuração:")
        for phase in phases:
            if phase in BATCH_CONFIG:
                print(f"\n{phase}:")
                total_ep = sum(ep for _, ep in BATCH_CONFIG[phase])
                print(f"  Modelos: {len(BATCH_CONFIG[phase])}")
                print(f"  Episódios: {total_ep}")
                for model, ep in BATCH_CONFIG[phase]:
                    print(f"    - {model}: {ep} episódios")
        return

    runner = BatchRunner()
    runner.run_all(phases)


if __name__ == "__main__":
    main()
