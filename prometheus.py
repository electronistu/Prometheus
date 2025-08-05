import os
import click
import yaml
from pydantic import BaseModel, Field
from typing import List, Dict, Any

# --- Pydantic Models for Task Definition ---

class ContextModel(BaseModel):
    include: List[str]
    exclude: List[str] = []

class OutputModel(BaseModel):
    handler: str

class TaskModel(BaseModel):
    task_name: str
    description: str
    context: ContextModel
    prompt_protocol: str
    output: OutputModel

# --- Core Orchestrator Logic ---

import glob

def get_file_contents(root_path: str, context_model: ContextModel) -> Dict[str, str]:
    """Gathers the content of files based on include/exclude glob patterns."""
    file_contents = {}
    all_files = set()

    # Process include patterns
    for pattern in context_model.include:
        # Ensure the pattern is relative to the root_path
        search_path = os.path.join(root_path, pattern)
        found_files = glob.glob(search_path, recursive=True)
        all_files.update(found_files)

    # Process exclude patterns
    excluded_files = set()
    for pattern in context_model.exclude:
        search_path = os.path.join(root_path, pattern)
        found_files = glob.glob(search_path, recursive=True)
        excluded_files.update(found_files)

    final_files = all_files - excluded_files

    for file_path in final_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                file_contents[os.path.relpath(file_path, root_path)] = f.read()
        except (IOError, UnicodeDecodeError) as e:
            click.echo(f"   - Warning: Could not read file {file_path}: {e}", err=True)
            
    return file_contents

def construct_prompt(file_contents: Dict[str, str], protocol: str) -> str:
    """Constructs the final prompt for the LLM."""
    prompt = f"{protocol}\n\n--- CODE CONTEXT ---\n"
    for path, content in file_contents.items():
        prompt += f"\n--- File: {path} ---\n"
        prompt += content
    return prompt

@click.command()
@click.argument('task_file', type=click.Path(exists=True))
@click.option('--connector', default='gemini', help='The LLM connector to use (e.g., gemini, ntt).')
@click.option('--path', default='.', help='The root path of the codebase to analyze.')
def run_task(task_file: str, connector: str, path: str):
    """Runs a Prometheus task against a codebase."""
    click.echo(f"🔥 Running task from: {task_file} using '{connector}' connector.")

    # 1. Load and validate the task definition
    with open(task_file, 'r') as f:
        task_data = yaml.safe_load(f)
    try:
        task = TaskModel(**task_data)
    except Exception as e:
        click.echo(f"❌ Error validating task file: {e}")
        return

    click.echo(f"   - Task: {task.task_name}")

    # 2. Gather file context
    click.echo(f"   - Gathering context from: {os.path.abspath(path)}")
    file_contents = get_file_contents(path, task.context)
    if not file_contents:
        click.echo("   - No files found matching context. Aborting.")
        return
    click.echo(f"   - Found {len(file_contents)} files.")

    # 3. Construct the prompt
    prompt = construct_prompt(file_contents, task.prompt_protocol)
    click.echo("   - Prompt constructed.")

    # 4. Send to LLM via connector
    click.echo(f"   - Handing off to {connector} connector...")
    try:
        if connector == 'gemini':
            from connectors.gemini import GoogleGeminiConnector
            connector_instance = GoogleGeminiConnector()
        elif connector == 'ntt':
            from connectors.ntt import NTTConnector
            connector_instance = NTTConnector()
        else:
            click.echo(f"   - ❌ Unknown connector: {connector}")
            return

        response = connector_instance.execute(prompt)
        click.echo("   - Response received from connector.")

    except ImportError:
        click.echo(f"   - ❌ Could not find connector file for: {connector}")
        return

    # 5. Handle the output
    click.echo(f"\n   - Output handler '{task.output.handler}' processing response...")

    if task.output.handler == 'update_in_place':
        # This handler would require more complex parsing to update files.
        # For the simulation, we just print the response.
        click.echo("\n--- SIMULATED LLM RESPONSE ---")
        click.echo(response)
        click.echo("--- END SIMULATED LLM RESPONSE ---")

    elif task.output.handler == 'write_to_test_file':
        # Create tests directory if it doesn't exist
        test_dir = os.path.join(os.path.dirname(task_file), '..', 'tests')
        os.makedirs(test_dir, exist_ok=True)
        
        # This is a simplified approach for the prototype.
        # We'll just use the first file found as the target for the test.
        if file_contents:
            original_filename = os.path.basename(list(file_contents.keys())[0])
            test_filename = f"test_{original_filename}"
            test_filepath = os.path.join(test_dir, test_filename)
            
            click.echo(f"   - Writing generated tests to: {test_filepath}")
            
            # Extract python code from the markdown block
            code_block = response.split('```python')[1].split('```')[0].strip()
            
            with open(test_filepath, 'w', encoding='utf-8') as f:
                f.write(code_block)
            click.echo(f"   - Successfully wrote {len(code_block.splitlines())} lines.")
        else:
            click.echo("   - No files found to generate tests for.")

    click.echo("✅ Task simulation complete.")

if __name__ == '__main__':
    run_task()
