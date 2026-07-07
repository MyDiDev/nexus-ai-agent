# src/cli/interface.py
import asyncio
import os
import warnings
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from prompt_toolkit.styles import Style
from src.agent.runner import run_agent_turn
from src.voice.events import on_greeting, on_task_complete

warnings.filterwarnings("ignore")
import logging
logging.getLogger("LiteLLM").setLevel(logging.CRITICAL)
logging.getLogger("litellm").setLevel(logging.CRITICAL)

console = Console()
session_id = None

COMMANDS = {
    "/help": "Show this help menu",
    "/clear": "Clear the screen",
    "/exit": "Exit the agent",
    "/voice on": "Enable voice feedback",
    "/voice off": "Disable voice feedback",
    "/session new": "Start a new agent session",
}

style = Style.from_dict({
    'prompt': 'ansicyan bold',
})

def show_header():
    console.clear()
    header = (
        "[bold white]NEXUS[/bold white] [dim]— Autonomous AI Agent[/dim]\n"
        "[blue]Model:[/blue] Gemini 3.1 Flash Lite  |  [blue]Voice:[/blue] ElevenLabs Professional\n"
        "[dim]Type [bold]/help[/bold] for commands. Ready for tasks.[/dim]"
    )
    console.print(Panel(header, border_style="cyan", padding=(1, 2)))

def handle_command(cmd: str) -> bool:
    cmd = cmd.strip().lower()
    if cmd == "/help":
        console.print("\n[bold]Available Commands:[/bold]")
        for command, desc in COMMANDS.items():
            console.print(f"  [cyan]{command:<15}[/cyan] {desc}")
        console.print()
        return True
    elif cmd == "/clear":
        show_header(); return True
    elif cmd == "/exit":
        console.print("\n[bold cyan]Nexus:[/bold cyan] [dim]Shutting down systems. Goodbye.[/dim]\n")
        raise SystemExit(0)
    elif cmd == "/voice on":
        os.environ["VOICE_ENABLED"] = "true"
        console.print("[green]✔ Voice feedback enabled.[/green]\n"); return True
    elif cmd == "/voice off":
        os.environ["VOICE_ENABLED"] = "false"
        console.print("[yellow]⚠ Voice feedback disabled.[/yellow]\n"); return True
    elif cmd == "/session new":
        global session_id; session_id = None
        console.print("[blue]✔ New agent session initialized.[/blue]\n"); return True
    return False

async def main_loop():
    global session_id
    show_header()
    on_greeting()
    
    prompt_session = PromptSession(
        history=FileHistory(".agent_history"),
        auto_suggest=AutoSuggestFromHistory(),
        style=style
    )
    
    while True:
        try:
            user_input = await asyncio.get_event_loop().run_in_executor(
                None, lambda: prompt_session.prompt([('class:prompt', '❯ ')])
            )
            if not user_input.strip(): continue
            if user_input.startswith("/"):
                handle_command(user_input); continue
            
            console.print()
            
            from rich.status import Status
            status = Status("[bold cyan]⠋ Processing directive and executing protocols...[/bold cyan]", spinner="bouncingBar")
            status.start()
            
            def tool_callback(tool_name, tool_args):
                status.update(f"[bold yellow]⠋ Executing MCP Tool:[/bold yellow] {tool_name} [dim]({tool_args})[/dim]", spinner="bouncingBar")
            
            try:
                # Ejecutar el LLM y las herramientas
                response, session_id = await run_agent_turn(user_input, session_id, on_tool_call=tool_callback)
            finally:
                status.stop()
            
            console.print("\n")
            
            # Animación Typewriter (Máquina de escribir) para el output Markdown
            from rich.live import Live
            import time
            text_so_far = ""
            
            with Live(Panel(Markdown(text_so_far), title="[bold cyan]Nexus[/bold cyan]", title_align="left", border_style="cyan", padding=(1, 2)), refresh_per_second=30) as live:
                for char in response:
                    text_so_far += char
                    # Actualizar el panel con el texto parcial
                    live.update(Panel(Markdown(text_so_far), title="[bold cyan]Nexus[/bold cyan]", title_align="left", border_style="cyan", padding=(1, 2)))
                    # Pequeño delay para el efecto
                    time.sleep(0.005)
            
            console.print()
            
            # Emitir respuesta por voz (solo un resumen si es muy largo)
            tts_text = response if len(response) < 400 else response[:400] + "... [The complete report is displayed on the screen]."
            on_task_complete(tts_text)
            
        except KeyboardInterrupt:
            console.print("\n[yellow]Press Ctrl+C again or type /exit to close.[/yellow]\n")
        except SystemExit:
            break
        except Exception as e:
            console.print(f"\n[bold red]✖ System Error:[/bold red] {e}\n")

def run():
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        pass
