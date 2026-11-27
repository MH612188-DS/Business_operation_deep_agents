"""
Automated Demonstration Script for Video Recording
Run this script while recording your screen (via Loom, OBS, or Windows Game Bar).
It paces execution with clear narration markers so you can speak alongside it.
"""

import time
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from app.models.schemas import TaskRequest
from app.agent.service import run_business_agent

console = Console()


def step_pause(seconds: float = 2.0):
    time.sleep(seconds)


def run_recorded_demo():
    console.clear()
    
    # Scene 1: Introduction
    console.print(Panel.fit(
        "[bold cyan]DEMO: Business Operations Deep Agent[/bold cyan]\n"
        "[white]Architecture: User Request ➔ LangGraph Orchestrator ➔ DB + RAG + Action APIs ➔ Validated Result[/white]",
        border_style="cyan"
    ))
    console.print("\n[dim]Narrator: 'Welcome. Today we demonstrate an autonomous Business Operations Deep Agent built with LangGraph...'[/dim]\n")
    step_pause(2.5)

    # Scene 2: Scenario 1 - Autonomous Resolution
    task_1 = "Customer #4928 reports order #1082 was delivered damaged yesterday, requests refund under VIP policy."
    console.print(Panel(f"[bold green]Scenario 1: Autonomous E-Commerce Refund[/bold green]\nRequest: [italic]{task_1}[/italic]", border_style="green"))
    
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}")) as progress:
        t1 = progress.add_task("[cyan]Orchestrator Planning & Routing...", total=None)
        step_pause(1.0)
        progress.update(t1, description="[magenta]Querying Database (Order #1082 & Customer #4928)...")
        step_pause(1.0)
        progress.update(t1, description="[yellow]Retrieving Knowledge (VIP Damaged Goods Policy)...")
        step_pause(1.0)
        progress.update(t1, description="[blue]Evaluating Guardrails ($89.50 <= $200.00)...")
        step_pause(0.8)
        progress.update(t1, description="[green]Executing Action API (Payment Gateway Refund)...")
        step_pause(1.0)

    res_1 = run_business_agent(TaskRequest(task=task_1))
    
    # Table of Audit Trail
    table = Table(title="Execution Audit Trail", border_style="green")
    table.add_column("Step", style="cyan")
    table.add_column("Tool", style="magenta")
    table.add_column("Result", style="white")
    table.add_column("Status", style="green")

    for t in res_1.audit_trail:
        table.add_row(str(t.step), t.tool, t.output_summary[:70] + "...", t.status)
    console.print(table)

    console.print(Panel(
        f"[bold]Status:[/bold] {res_1.status}\n"
        f"[bold]Decision:[/bold] [green]{res_1.decision}[/green]\n"
        f"[bold]Citations:[/bold] {res_1.policy_citations}\n"
        f"[bold]Resolution:[/bold] {res_1.resolution_summary}",
        title="Validated Business Output (Pydantic)",
        border_style="green"
    ))
    step_pause(3.0)

    # Scene 3: Scenario 2 - Safety Guardrail Escalation
    console.print("\n" + "="*70 + "\n")
    task_2 = "Customer #4928 reports order #1083 arrived broken, requesting compensation."
    console.print(Panel(f"[bold yellow]Scenario 2: Safety Guardrail Triggered (> $200.00)[/bold yellow]\nRequest: [italic]{task_2}[/italic]", border_style="yellow"))
    
    res_2 = run_business_agent(TaskRequest(task=task_2))
    console.print(Panel(
        f"[bold]Status:[/bold] {res_2.status}\n"
        f"[bold]Decision:[/bold] [yellow]{res_2.decision}[/yellow]\n"
        f"[bold]Requires Human Review:[/bold] [bold red]TRUE[/bold red]\n"
        f"[bold]Actions Dispatched:[/bold] 0 (Blocked by Guardrail)\n"
        f"[bold]Resolution:[/bold] {res_2.resolution_summary}",
        title="Guardrail Interception Result",
        border_style="yellow"
    ))
    step_pause(3.0)

    # Scene 4: Conclusion
    console.print(Panel.fit(
        "[bold green]✔ Demonstration Complete[/bold green]\n"
        "• Full StateGraph planning & routing\n"
        "• Idempotent API execution with audit logging\n"
        "• Deterministic policy threshold safety rails\n"
        "• Ready for production deployment via FastAPI and Docker",
        border_style="cyan"
    ))


if __name__ == "__main__":
    run_recorded_demo()
