#!/usr/bin/env python3
"""
LLM Mirror Test - Main Entry Point
Run the simulation with: python main.py
"""

import sys
import os

# Add project root to Python path (parent of mirror_test/)
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, project_root)

from mirror_test.core.simulation import Simulation
import pygame

def main():
    """Main entry point for the LLM Mirror Test simulation"""
    try:
        simul = Simulation()
        simul.main_loop()
    except KeyboardInterrupt:
        print("\nSimulation interrupted by user")
    except Exception as e:
        print(f"Error running simulation: {e}")
        raise
    finally:
        pygame.quit()

if __name__ == "__main__":
    main()
