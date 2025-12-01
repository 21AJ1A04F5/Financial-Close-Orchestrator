from __future__ import annotations

from rich.console import Console
from rich.table import Table

from app.services.orchestrator import run_sync

console = Console()


def main() -> None:
    console.rule("Financial Close Orchestrator")
    state = run_sync()
    table = Table(title="Tasks", show_lines=True)
    table.add_column("ID")
    table.add_column("Name")
    table.add_column("Status")
    table.add_column("Role")
    for task in state.tasks.values():
        table.add_row(task.id, task.name, task.status.value, task.role)
    console.print(table)

    console.rule("Key Insights")
    for key, value in state.context.items():
        console.print(f"[bold]{key}[/bold]: {value}")

    console.rule("Events")
    for event in state.events:
        console.print(f"{event.timestamp:%H:%M:%S} {event.type.value} - {event.message}")


if __name__ == "__main__":
    main()
