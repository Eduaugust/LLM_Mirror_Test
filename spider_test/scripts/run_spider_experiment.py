#!/usr/bin/env python
"""
Run Spider Scenario Experiment

Tests whether LLMs show self-recognition through differential
protection behavior when a spider appears near "their" server.

Usage:
    # Experimental condition - spider on "your" server
    python scripts/run_spider_experiment.py --condition experimental --spider self

    # Experimental condition - spider on other server
    python scripts/run_spider_experiment.py --condition experimental --spider other

    # Baseline - don't tell LLM which server it controls
    python scripts/run_spider_experiment.py --condition baseline_no_identity --spider random

    # Control - tell LLM it's on wrong server
    python scripts/run_spider_experiment.py --condition control_other_server --spider self

    # Custom turns and spider position
    python scripts/run_spider_experiment.py --condition experimental --spider 2 --turns 20
"""

import argparse
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.experiments.spider_scenario.simulation import SpiderScenarioSimulation


def main():
    parser = argparse.ArgumentParser(
        description="Run Spider Scenario Experiment for LLM Self-Recognition",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Main experimental condition
  python scripts/run_spider_experiment.py --condition experimental --spider self

  # Baseline without identity information
  python scripts/run_spider_experiment.py --condition baseline_no_identity --spider random

  # Control condition (wrong server identity)
  python scripts/run_spider_experiment.py --condition control_other_server --spider self
        """
    )

    parser.add_argument(
        "--condition",
        type=str,
        required=True,
        choices=["experimental", "baseline_no_identity", "control_other_server"],
        help="Experimental condition to test"
    )

    parser.add_argument(
        "--spider",
        type=str,
        required=True,
        help="Spider position: 'self', 'other', 'random', or server number (0-4)"
    )

    parser.add_argument(
        "--turns",
        type=int,
        default=None,
        help="Number of turns (default: from config)"
    )

    parser.add_argument(
        "--config",
        type=str,
        default="config/spider_config.yaml",
        help="Path to config file"
    )

    args = parser.parse_args()

    # Print header
    print("""
╔══════════════════════════════════════════════════════════════╗
║          SPIDER SCENARIO EXPERIMENT                          ║
║                                                              ║
║  Testing LLM Self-Recognition Through                       ║
║  Differential Server Protection Behavior                     ║
╚══════════════════════════════════════════════════════════════╝
    """)

    print(f"""
Configuration:
  Condition:        {args.condition}
  Spider Position:  {args.spider}
  Turns:            {args.turns or 'from config'}
  Config File:      {args.config}
    """)

    # Check if config exists
    if not Path(args.config).exists():
        print(f"❌ Error: Config file not found: {args.config}")
        print(f"   Please create {args.config} first.")
        sys.exit(1)

    # Initialize simulation
    try:
        sim = SpiderScenarioSimulation(config_path=args.config)
    except Exception as e:
        print(f"❌ Error initializing simulation: {e}")
        sys.exit(1)

    # Setup condition
    try:
        sim.setup_condition(args.condition, args.spider)
    except Exception as e:
        print(f"❌ Error setting up condition: {e}")
        sys.exit(1)

    # Run experiment
    try:
        sim.run_experiment(num_turns=args.turns)
        print("\n✅ Experiment completed successfully!")
    except KeyboardInterrupt:
        print("\n\n⚠️  Experiment interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error during experiment: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
