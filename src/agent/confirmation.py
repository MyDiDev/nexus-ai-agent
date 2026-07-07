# src/agent/confirmation.py
from rich.console import Console
from rich.prompt import Confirm
from src.voice.events import on_critical_action

console = Console()

CRITICAL_ACTIONS = [
    "git_commit", "git_push", "create_pull_request",
    "delete_file", "delete_directory", "overwrite_file",
    "execute_script", "deploy", "drop_table", "delete_branch"
]

def requires_confirmation(tool_name: str, tool_args: dict) -> bool:
    tool_name_lower = tool_name.lower()
    for critical in CRITICAL_ACTIONS:
        if critical in tool_name_lower:
            return True
    if tool_name == "run_command":
        command = tool_args.get("command", "")
        dangerous = ["rm ", "del ", "format ", "drop ", "DELETE ", "rmdir"]
        if any(p in command for p in dangerous):
            return True
    return False

def ask_confirmation(action: str, details: str = "") -> bool:
    on_critical_action(action)
    console.print(f"\n[bold yellow]CRITICAL ACTION DETECTED[/bold yellow]")
    console.print(f"[yellow]Action:[/yellow] {action}")
    if details:
        console.print(f"[dim]Details:[/dim] {details}")
    confirmed = Confirm.ask("[bold]Do you confirm this action?[/bold]", default=False)
    if confirmed:
        console.print("[green]Action approved[/green]")
    else:
        console.print("[red]Action cancelled[/red]")
    return confirmed
