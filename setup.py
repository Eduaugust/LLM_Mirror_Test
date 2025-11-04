#!/usr/bin/env python3
"""
LLM Mirror Test - Setup configuration

This package contains 3 independent modules:
- api: LLM client library (reusable)
- mirror_test: Mirror Test experiment (self-recognition via sensorimotor feedback)
- spider_test: Spider Test experiment (self-preservation with visual threat)
"""
from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="llm-experiments",
    version="0.2.0",
    author="Eduardo",
    description="Framework experimental para testar autoconsciência em LLMs - 3 módulos independentes",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/llm-mirror-test",
    packages=find_packages(include=['api', 'api.*', 'mirror_test', 'mirror_test.*', 'spider_test', 'spider_test.*']),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "mirror-test=mirror_test.main:main",
            "spider-test=spider_test.experiment:main",
        ],
    },
)
