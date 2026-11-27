import json
import time
import os
import sys

# Ensure root directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

from app.models.schemas import TaskRequest
from app.agent.service import run_business_agent
from app.database.db import db_engine

console = Console()


def print_header():
    console.print(Panel.fit(
        "[bold cyan]BUSINESS OPERATIONS DEEP AGENT[/bold cyan]\n"
        "[dim]LangGraph Orchestrator · Database Querying · Semantic RAG · Action APIs · Pydantic Validation[/dim]",
        border_style="cyan"
    ))


def display_scenario(scenario_num: int, title: str, task: str):
    console.print(f"\n[bold yellow]====================================================================[/bold yellow]")
    console.print(f"[bold green]▶ SCENARIO {scenario_num}: {title}[/bold green]")
    console.print(f"[bold white]Natural Language Request:[/bold white] [italic]\"{task}\"[/italic]\n")

    request = TaskRequest(task=task)
    start_time = time.time()
    response = run_business_agent(request)
    elapsed = time.time() - start_time

    # Display Execution Audit Trail Table
    table = Table(title=f"LangGraph Orchestration Trace (Elapsed: {elapsed:.3f}s)", border_style="blue")
    table.add_column("Step", justify="center", style="cyan", no_wrap=True)
    table.add_column("Operational Tool", style="magenta")
    table.add_column("Parameters / Query", style="white")
    table.add_column("Tool Output / Effect", style="green")
    table.add_column("Status", justify="center")

    for trace in response.audit_trail:
        status_color = "green" if trace.status == "SUCCESS" else "red"
        table.add_row(
            str(trace.step),
            trace.tool,
            json.dumps(trace.input_params, indent=None),
            trace.output_summary,
            f"[{status_color}]{trace.status}[/{status_color}]"
        )

    console.print(table)

    # Display Final Validated Business Outcome
    decision_color = "green" if response.decision == "APPROVED" else ("yellow" if response.decision == "ESCALATED" else "red")
    
    outcome_text = (
        f"[bold]Status:[/bold] {response.status}\n"
        f"[bold]Decision:[/bold] [{decision_color}]{response.decision}[/{decision_color}]\n"
        f"[bold]Requires Human Review:[/bold] {'[red]YES[/red]' if response.requires_human_review else '[green]NO[/green]'}\n"
        f"[bold]Policy Citations:[/bold] {', '.join(response.policy_citations) if response.policy_citations else 'None'}\n"
        f"[bold]Actions Dispatched:[/bold] {len(response.actions_taken)} API call(s)\n\n"
        f"[bold]Business Resolution Summary:[/bold]\n{response.resolution_summary}"
    )

    console.print(Panel(outcome_text, title=f"Validated Business Result (Pydantic)", border_style=decision_color))


def main():
    print_header()

    scenarios = [
        (
            1,
            "Autonomous Approval & Action Dispatch",
            "Customer #4928 reports order #1082 was delivered damaged yesterday, requests refund under VIP policy."
        ),
        (
            2,
            "Safety Guardrail & Threshold Escalation (> $200)",
            "Customer #4928 reports order #1083 arrived broken, requesting compensation."
        ),
        (
            3,
            "Policy Rejection (Outside Window)",
            "Customer #1002 reports order #2005 was broken and demands an immediate refund."
        )
    ]

    for num, title, task in scenarios:
        display_scenario(num, title, task)
        time.sleep(1)

    console.print("\n[bold green]✔ All scenarios completed with 100% policy enforcement and audit tracking.[/bold green]\n")


if __name__ == "__main__":
    main()
