# src/cli/interface.py
import asyncio
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from src.agent.runner import run_agent_turn
from src.voice.events import on_greeting, on_task_complete
import os

console = Console()
session_id = None

COMMANDS = {
    "/help": "Muestra esta ayuda",
    "/clear": "Limpia la pantalla",
    "/exit": "Sale del agente",
    "/voice on": "Activa la voz",
    "/voice off": "Desactiva la voz",
    "/session new": "Inicia una nueva sesión",
}

def show_header():
    console.print(Panel.fit(
        "[bold cyan]NEXUS — Agente Autónomo de IA[/bold cyan]\n"
        "[dim]Powered by Gemini 2.0 Flash · Google ADK · ElevenLabs[/dim]\n"
        "[yellow]Escribe /help para ver comandos disponibles[/yellow]",
        border_style="cyan"
    ))

def handle_command(cmd: str) -> bool:
    cmd = cmd.strip().lower()
    if cmd == "/help":
        for command, desc in COMMANDS.items():
            console.print(f"  [cyan]{command}[/cyan] — {desc}")
        return True
    elif cmd == "/clear":
        console.clear(); show_header(); return True
    elif cmd == "/exit":
        console.print("[yellow]Hasta pronto![/yellow]"); raise SystemExit(0)
    elif cmd == "/voice on":
        os.environ["VOICE_ENABLED"] = "true"
        console.print("[green]Voz activada[/green]"); return True
    elif cmd == "/voice off":
        os.environ["VOICE_ENABLED"] = "false"
        console.print("[yellow]Voz desactivada[/yellow]"); return True
    elif cmd == "/session new":
        global session_id; session_id = None
        console.print("[blue]Nueva sesión iniciada[/blue]"); return True
    return False

async def main_loop():
    global session_id
    show_header()
    on_greeting()
    
    prompt_session = PromptSession(
        history=FileHistory(".agent_history"),
        auto_suggest=AutoSuggestFromHistory(),
    )
    
    while True:
        try:
            user_input = await asyncio.get_event_loop().run_in_executor(
                None, lambda: prompt_session.prompt("Tu: ")
            )
            if not user_input.strip(): continue
            if user_input.startswith("/"):
                handle_command(user_input); continue
            
            console.print()
            with console.status("[bold cyan]Nexus está pensando...[/bold cyan]", spinner="dots"):
                response, session_id = await run_agent_turn(user_input, session_id)
            
            console.print(Panel(
                Markdown(response),
                title="[bold green]Nexus[/bold green]",
                border_style="green", padding=(1, 2)
            ))
            tts_text = response if len(response) < 300 else response[:300] + "..."
            on_task_complete(tts_text)
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Usa /exit para salir[/yellow]")
        except SystemExit:
            break
        except Exception as e:
            console.print(f"[red]Error inesperado: {e}[/red]")

def run():
    asyncio.run(main_loop())
