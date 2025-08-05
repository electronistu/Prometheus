# Project Prometheus: A Universal LLM Task Orchestrator

**Project Prometheus is a Python-based framework for defining and executing complex, multi-step tasks for Large Language Models against local codebases. It provides a structured, model-agnostic way to perform sophisticated code generation, analysis, and refactoring, acting as a powerful force multiplier for developers.**

This project is not tied to a specific LLM provider. It is an architectural prototype designed to demonstrate how a robust, configuration-driven system can orchestrate AI-powered tasks in a portable and scalable manner. It proves that the core value lies in the framework and the process, not in a dependency on any single model.

---

## Core Architectural Philosophy

The framework is built on a principle of clean separation of concerns:

*   **The "Task" (The *What*):** A user defines a high-level task in a simple, human-readable `.yml` file. This file specifies the goal, the files to be read (the context), the instructions for the AI, and how to handle the output. This allows for complex workflows to be defined as simple data.

*   **The "Orchestrator" (The *How*):** The core Python backend (`prometheus.py`) is the engine. It parses the Task YAML, intelligently gathers all the specified file contents, constructs a single, massive, and meticulously structured prompt, and prepares it for execution.

*   **The "Connector" (The *Bridge*):** A simple, pluggable interface for different LLM APIs. The Orchestrator dynamically loads the appropriate Connector based on a user's command-line flag (e.g., `--connector gemini` or `--connector ntt`). This makes the entire framework model-agnostic and future-proof.

*   **Data-Centric & Validated:** Task definitions are validated against strict Pydantic models, ensuring that all tasks are well-formed and preventing runtime errors. This also serves as a self-documenting schema for the task structure.

## The Prototype in Action: A Simulation

This repository contains a fully functional prototype that simulates the entire workflow without requiring any API keys. It includes two pre-defined tasks, sample code, and simulated LLM connectors.

*   **Tasks:**
    *   `tasks/draft_docstrings.yml`: Analyzes Python code and adds missing Google-style docstrings.
    *   `tasks/generate_tests.yml`: Analyzes Python code and generates a new `unittest` file with boilerplate tests.
*   **Sample Code:** `sample_code.py` serves as the target for the analysis.
*   **Simulated Connectors:** `connectors/gemini.py` and `connectors/ntt.py` return pre-defined responses to demonstrate the model-switching capability.

## Getting Started

These instructions will guide you through creating a clean environment and running the simulations.

### 1. Prerequisites

*   Python 3.8+
*   `git`

### 2. Installation & Setup

```bash
# Clone the repository
git clone <repository_url>
cd prometheus

# Create a Python virtual environment
python3 -m venv venv

# Activate the virtual environment
source venv/bin/activate

# Install the required dependencies
pip install -r requirements.txt
```

### 3. Simulation 1: Drafting Docstrings

Run the main orchestrator with the `draft_docstrings.yml` task. This simulation will find the sample code, construct a prompt for adding docstrings, and display the simulated AI response.

```bash
python3 prometheus.py tasks/draft_docstrings.yml --path .
```

### 4. Simulation 2: Generating Unit Tests

To demonstrate the framework's extensibility, run the `generate_tests.yml` task. This will instruct the AI to generate unit tests for the sample code and save them to a new file.

```bash
python3 prometheus.py tasks/generate_tests.yml --path .
```

This will create a new file at `prometheus/tests/test_sample_code.py` with the generated test code. You can inspect the file to see the output.

### 5. Demonstrate Model Agnosticism

To prove the system can switch to a different LLM provider, simply add the `--connector` flag to any task. The framework will dynamically load the other stubbed connector and return its unique, pre-defined response.

```bash
# Run the test generation task with the simulated NTT model
python3 prometheus.py tasks/generate_tests.yml --connector ntt
```

This powerful, flexible architecture demonstrates a mature approach to integrating Large Language Models into practical developer workflows, focusing on portability, scalability, and real-world value.