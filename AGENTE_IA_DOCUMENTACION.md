# 🤖 Agente Autónomo de IA — Documentación de Desarrollo

> **Stack:** Python · Google ADK · Gemini 2.0 Flash · MCP Servers · ElevenLabs TTS  
> **Objetivo:** Agente multipropósito semi-autónomo capaz de investigar, programar, ejecutar, probar y desplegar aplicaciones de forma autónoma desde tu máquina local (Windows).

---

## 📋 Tabla de Contenidos

1. [Visión General](#1-visión-general)
2. [Arquitectura del Sistema](#2-arquitectura-del-sistema)
3. [Stack Tecnológico](#3-stack-tecnológico)
4. [Requisitos Previos](#4-requisitos-previos)
5. [Estructura del Proyecto](#5-estructura-del-proyecto)
6. [Fase 1 — Configuración del Entorno](#6-fase-1--configuración-del-entorno)
7. [Fase 2 — Núcleo del Agente con Google ADK](#7-fase-2--núcleo-del-agente-con-google-adk)
8. [Fase 3 — Integración de Servidores MCP](#8-fase-3--integración-de-servidores-mcp)
9. [Fase 4 — Integración de ElevenLabs TTS](#9-fase-4--integración-de-elevenlabs-tts)
10. [Fase 5 — CLI Interactiva](#10-fase-5--cli-interactiva)
11. [Flujos de Trabajo Principales](#11-flujos-de-trabajo-principales)
12. [Gestión de Confirmaciones (Semi-Autonomía)](#12-gestión-de-confirmaciones-semi-autonomía)
13. [Variables de Entorno y Configuración](#13-variables-de-entorno-y-configuración)
14. [Roadmap de Expansión](#14-roadmap-de-expansión)
15. [Buenas Prácticas y Seguridad](#15-buenas-prácticas-y-seguridad)

---

## 1. Visión General

El agente es un sistema **semi-autónomo** que opera localmente en Windows. Combina un **LLM de razonamiento** (Gemini 2.0 Flash) con un conjunto de **herramientas MCP** que le otorgan capacidades reales sobre el sistema operativo, la web y los repositorios de código. La interacción principal es vía **CLI interactiva**, y el agente usa **ElevenLabs TTS** para comunicarse de forma audible en los momentos clave del flujo.

### Capacidades Principales

| Capacidad | Herramientas MCP involucradas |
|---|---|
| 🔍 Investigación y scraping web | Tavily MCP, Fetch MCP, Playwright MCP |
| 💻 Generación y edición de código | Filesystem MCP, Terminal MCP |
| 🧪 Ejecución y pruebas | Terminal MCP, Playwright MCP |
| 🗂️ Control de versiones | Git MCP, GitHub MCP |
| 🔊 Comunicación por voz | ElevenLabs TTS API |

### Nivel de Autonomía

El agente opera de forma **semi-autónoma**:
- ✅ Ejecuta acciones de bajo riesgo sin confirmación (leer archivos, buscar en la web, escribir código)
- ⚠️ **Pide confirmación explícita** para acciones críticas: commits, push a GitHub, eliminación de archivos, ejecución de scripts destructivos, deploys

---

## 2. Arquitectura del Sistema

```
┌─────────────────────────────────────────────────────────────┐
│                        CLI INTERACTIVA                       │
│              (rich + prompt_toolkit en Python)               │
└───────────────────────┬─────────────────────────────────────┘
                        │ input del usuario
                        ▼
┌─────────────────────────────────────────────────────────────┐
│                   NÚCLEO DEL AGENTE                          │
│              Google ADK + Gemini 2.0 Flash                   │
│                                                              │
│  ┌─────────────────┐    ┌──────────────────────────────┐    │
│  │  Planificador   │    │  Gestor de Confirmaciones     │    │
│  │  (ADK Runner)   │    │  (semi-autonomía)             │    │
│  └────────┬────────┘    └──────────────────────────────┘    │
│           │                                                   │
│  ┌────────▼─────────────────────────────────────────────┐   │
│  │              Tool Dispatcher (MCP Client)             │   │
│  └──┬────────┬────────┬────────┬────────┬───────────────┘   │
└─────┼────────┼────────┼────────┼────────┼───────────────────┘
      │        │        │        │        │
      ▼        ▼        ▼        ▼        ▼
┌──────────┐ ┌──────┐ ┌────────┐ ┌─────┐ ┌──────────┐
│Filesystem│ │ Term │ │Playwright│ │ Git │ │  Tavily  │
│   MCP    │ │ MCP  │ │  MCP   │ │ MCP │ │   MCP    │
└──────────┘ └──────┘ └────────┘ └─────┘ └──────────┘
                                                │
                        ┌───────────────────────┘
                        ▼
              ┌─────────────────┐
              │  ElevenLabs TTS │
              │  (voz del agente│
              └─────────────────┘
```

### Flujo de Decisión

```
Usuario da tarea
      │
      ▼
Gemini 2.0 Flash razona y planifica
      │
      ▼
¿La acción es crítica? ──YES──► Pide confirmación al usuario ──NO──► Cancela
      │ NO                                                       │ YES
      ▼                                                          ▼
Ejecuta MCP Tool ◄──────────────────────────────────────────────
      │
      ▼
Evalúa resultado ──ERROR──► Detecta error → Propone corrección → Bucle
      │ OK
      ▼
ElevenLabs habla el resultado
      │
      ▼
Continúa o termina tarea
```

---

## 3. Stack Tecnológico

### Motor de IA

| Componente | Tecnología | Motivo |
|---|---|---|
| LLM principal | **Gemini 2.0 Flash** (API Key free plan) | Velocidad, nativo Google, costo 0 en free tier |
| Framework agente | **Google ADK** (Agent Development Kit) | Integración nativa con Gemini, soporte MCP tools |
| Orquestación | `google-adk` Python SDK | Gestión de sesiones, tools y memoria a corto plazo |

### Herramientas y MCPs (MVP + Navegador)

| MCP Server | Función | Prioridad |
|---|---|---|
| `filesystem-mcp` | Leer/escribir/listar archivos | ⭐⭐⭐⭐⭐ |
| `terminal-mcp` | Ejecutar comandos del sistema | ⭐⭐⭐⭐⭐ |
| `playwright-mcp` | Automatización web y pruebas E2E | ⭐⭐⭐⭐⭐ |
| `git-mcp` | Control de versiones local | ⭐⭐⭐⭐⭐ |
| `github-mcp` | Repos, PRs e Issues en GitHub | ⭐⭐⭐⭐⭐ |
| `tavily-mcp` | Búsqueda web optimizada para IA | ⭐⭐⭐⭐ |
| `fetch-mcp` | Descargar y leer páginas web | ⭐⭐⭐⭐ |

### Voz y Comunicación

| Componente | Tecnología |
|---|---|
| Text-to-Speech | **ElevenLabs API** (free plan) |
| Voz del agente | Una voz fija y consistente configurada en `.env` |
| Trigger | Notificaciones, resúmenes, alertas y conversación |

### Librerías Python Core

```
google-adk          # Framework del agente (Google ADK)
google-generativeai # SDK Gemini
elevenlabs          # ElevenLabs TTS
mcp                 # MCP client protocol
rich                # CLI bonita con colores y tablas
prompt_toolkit      # Input interactivo en terminal
python-dotenv       # Gestión de variables de entorno
pydantic            # Validación de datos y configuración
httpx               # HTTP cliente async
asyncio             # Concurrencia async nativa de Python
```

---

## 4. Requisitos Previos

### Cuentas y API Keys

| Servicio | Plan | Obtener en |
|---|---|---|
| **Google AI Studio** | Free | https://aistudio.google.com |
| **ElevenLabs** | Free (10k chars/mes) | https://elevenlabs.io |
| **GitHub** | Free | https://github.com |
| **Tavily** | Free (1000 req/mes) | https://tavily.com |

### Software Local (Windows)

- **Python 3.11+** (recomendado 3.12)
- **Node.js 20+** (para servidores MCP que lo requieran)
- **Git** instalado y configurado
- **uv** o **pip** para gestión de dependencias
- **PowerShell 7+** o **Windows Terminal**

### Verificar instalaciones

```powershell
python --version        # >= 3.11
node --version          # >= 20.0
git --version
pip --version
```

---

## 5. Estructura del Proyecto

```
ai-agent/
├── .env                          # API keys (NO commitear)
├── .env.example                  # Plantilla de variables
├── .gitignore
├── pyproject.toml                # Dependencias del proyecto
├── README.md
├── main.py                       # Punto de entrada
├── Arquitectura_MCP_Agente_IA.md # Arquitectura de referencia
├── AGENTE_IA_DOCUMENTACION.md    # Este documento
│
├── src/
│   ├── agent/
│   │   ├── __init__.py
│   │   ├── core.py               # Núcleo: ADK Agent + Gemini
│   │   ├── runner.py             # Runner y loop principal del agente
│   │   ├── confirmation.py       # Gestor de confirmaciones críticas
│   │   └── prompts.py            # System prompt del agente
│   │
│   ├── mcp/
│   │   ├── __init__.py
│   │   ├── client.py             # Cliente MCP genérico
│   │   ├── config.py             # Configuración de servidores MCP
│   │   └── tools/
│   │       ├── filesystem.py     # Wrapper Filesystem MCP
│   │       ├── terminal.py       # Wrapper Terminal MCP
│   │       ├── playwright.py     # Wrapper Playwright MCP
│   │       ├── git.py            # Wrapper Git MCP
│   │       ├── github.py         # Wrapper GitHub MCP
│   │       ├── tavily.py         # Wrapper Tavily MCP
│   │       └── fetch.py          # Wrapper Fetch MCP
│   │
│   ├── voice/
│   │   ├── __init__.py
│   │   ├── tts.py                # Cliente ElevenLabs TTS
│   │   ├── player.py             # Reproducción de audio
│   │   └── events.py             # Eventos que disparan voz
│   │
│   └── cli/
│       ├── __init__.py
│       ├── interface.py          # CLI interactiva (rich + prompt_toolkit)
│       ├── commands.py           # Comandos disponibles
│       └── display.py            # Formateo de output
│
├── config/
│   ├── mcp_servers.json          # Configuración de servidores MCP
│   └── agent_config.yaml         # Configuración general del agente
│
├── logs/
│   └── agent.log                 # Logs de ejecución
│
└── tests/
    ├── test_agent.py
    ├── test_mcp_tools.py
    └── test_voice.py
```

---

## 6. Fase 1 — Configuración del Entorno

### 6.1 Crear el entorno virtual

```powershell
# Instalar uv (gestor de dependencias recomendado)
pip install uv

# Crear entorno virtual con Python 3.12
uv venv .venv --python 3.12

# Activar el entorno
.venv\Scripts\Activate.ps1
```

### 6.2 Instalar dependencias

Crea el archivo `pyproject.toml` en la raíz:

```toml
[project]
name = "ai-agent"
version = "0.1.0"
description = "Agente autónomo multipropósito con Google ADK + Gemini + MCP"
requires-python = ">=3.11"

[project.dependencies]
google-adk = ">=1.0.0"
google-generativeai = ">=0.8.0"
elevenlabs = ">=1.0.0"
mcp = ">=1.0.0"
rich = ">=13.0.0"
prompt-toolkit = ">=3.0.0"
python-dotenv = ">=1.0.0"
pydantic = ">=2.0.0"
httpx = ">=0.27.0"
tenacity = ">=8.0.0"
```

```powershell
uv pip install -e .
```

### 6.3 Configurar variables de entorno

Crea el archivo `.env` en la raíz del proyecto:

```env
# GEMINI
GOOGLE_API_KEY=tu_google_api_key_aqui
GEMINI_MODEL=gemini-2.0-flash

# ELEVENLABS TTS
ELEVENLABS_API_KEY=tu_elevenlabs_api_key_aqui
ELEVENLABS_VOICE_ID=tu_voice_id_aqui

# GITHUB
GITHUB_TOKEN=tu_github_pat_aqui

# TAVILY SEARCH
TAVILY_API_KEY=tu_tavily_api_key_aqui

# AGENTE
AGENT_NAME=Nexus
AGENT_CONFIRM_CRITICAL=true
AGENT_LOG_LEVEL=INFO
VOICE_ENABLED=true
WORKSPACE_DIR=C:\Users\diego\Documents\Proyects\AI_Proyects\ai-agent
```

> IMPORTANTE: Añade `.env` a tu `.gitignore` inmediatamente.

### 6.4 Obtener el Voice ID de ElevenLabs

```python
# scripts/list_voices.py
from elevenlabs import ElevenLabs
import os
from dotenv import load_dotenv

load_dotenv()
client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))

voices = client.voices.get_all()
for voice in voices.voices:
    print(f"Nombre: {voice.name} | ID: {voice.voice_id}")
```

---

## 7. Fase 2 — Núcleo del Agente con Google ADK

### 7.1 System Prompt del Agente

```python
# src/agent/prompts.py

SYSTEM_PROMPT = """
Eres Nexus, un agente de IA autónomo y eficiente. Tu propósito es ayudar al usuario
a investigar, desarrollar, ejecutar y mantener software de forma autónoma.

## Capacidades
- Puedes leer y modificar archivos del sistema
- Puedes ejecutar comandos en la terminal
- Puedes navegar y scraper páginas web con Playwright
- Puedes gestionar repositorios con Git y GitHub
- Puedes buscar información en la web con Tavily y Fetch

## Reglas de operación

### EJECUTA sin confirmación:
- Leer archivos y directorios
- Buscar en la web (Tavily, Fetch)
- Navegar páginas web (Playwright)
- Crear archivos o carpetas nuevas
- Escribir código en archivos de trabajo
- Ejecutar comandos de lectura o diagnóstico

### SIEMPRE pide confirmación antes de:
- Hacer git commit, git push o abrir un Pull Request
- Eliminar o sobreescribir archivos existentes
- Ejecutar scripts que modifiquen el sistema
- Realizar deploys a producción
- Acciones irreversibles en general

## Estilo de respuesta
- Sé directo y conciso
- Reporta errores de forma clara con causa y solución propuesta
- Trabaja paso a paso en tareas complejas

## Idioma
Responde siempre en español a menos que se pida otro idioma.
"""
```

### 7.2 Core del Agente

```python
# src/agent/core.py
import os
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm
from dotenv import load_dotenv
from src.mcp.config import get_mcp_tools
from src.agent.prompts import SYSTEM_PROMPT

load_dotenv()

def create_agent() -> Agent:
    """Crea y configura el agente principal con Google ADK y Gemini 2.0 Flash."""
    mcp_tools = get_mcp_tools()
    
    agent = Agent(
        name=os.getenv("AGENT_NAME", "Nexus"),
        model=LiteLlm(model=f"gemini/{os.getenv('GEMINI_MODEL', 'gemini-2.0-flash')}"),
        description="Agente autónomo multipropósito.",
        instruction=SYSTEM_PROMPT,
        tools=mcp_tools,
    )
    return agent
```

### 7.3 Runner Principal

```python
# src/agent/runner.py
import asyncio
import uuid
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from src.agent.core import create_agent

APP_NAME = "ai-agent"

async def run_agent_turn(user_input: str, session_id: str = None):
    """Ejecuta un turno del agente con el input del usuario."""
    if session_id is None:
        session_id = str(uuid.uuid4())

    agent = create_agent()
    session_service = InMemorySessionService()
    runner = Runner(agent=agent, app_name=APP_NAME, session_service=session_service)

    session = await session_service.create_session(
        app_name=APP_NAME, user_id="local_user", session_id=session_id
    )

    message = types.Content(role="user", parts=[types.Part(text=user_input)])
    response_text = ""

    async for event in runner.run_async(
        user_id="local_user", session_id=session_id, new_message=message
    ):
        if event.is_final_response():
            if event.content and event.content.parts:
                response_text = event.content.parts[0].text
                break

    return response_text, session_id
```

---

## 8. Fase 3 — Integración de Servidores MCP

### 8.1 Configuración JSON de servidores MCP

Crea `config/mcp_servers.json`:

```json
{
  "mcpServers": {
    "filesystem": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "C:\\Users\\diego\\Documents\\Proyects\\AI_Proyects\\ai-agent"],
      "description": "Acceso al sistema de archivos del proyecto"
    },
    "git": {
      "command": "uvx",
      "args": ["mcp-server-git", "--repository", "C:\\Users\\diego\\Documents\\Proyects\\AI_Proyects\\ai-agent"],
      "description": "Control de versiones Git local"
    },
    "github": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"],
      "env": { "GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}" },
      "description": "Gestión de repos, PRs e Issues de GitHub"
    },
    "playwright": {
      "command": "npx",
      "args": ["-y", "@executeautomation/playwright-mcp-server"],
      "description": "Automatización web y pruebas E2E"
    },
    "tavily": {
      "command": "npx",
      "args": ["-y", "tavily-mcp@0.1.2"],
      "env": { "TAVILY_API_KEY": "${TAVILY_API_KEY}" },
      "description": "Búsqueda web optimizada para IA"
    },
    "fetch": {
      "command": "uvx",
      "args": ["mcp-server-fetch"],
      "description": "Descargar y leer páginas web"
    }
  }
}
```

### 8.2 Cliente MCP en Python

```python
# src/mcp/config.py
import json
import os
from pathlib import Path
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset, StdioServerParameters
from dotenv import load_dotenv

load_dotenv()

def get_mcp_tools() -> list:
    """Carga y retorna todas las herramientas MCP configuradas."""
    config_path = Path("config/mcp_servers.json")
    with open(config_path) as f:
        config = json.load(f)
    
    toolsets = []
    for server_name, server_config in config["mcpServers"].items():
        args = [os.path.expandvars(a) for a in server_config.get("args", [])]
        env = {k: os.path.expandvars(v) for k, v in server_config.get("env", {}).items()}
        
        toolset = MCPToolset(
            connection_params=StdioServerParameters(
                command=server_config["command"],
                args=args,
                env=env if env else None,
            )
        )
        toolsets.append(toolset)
        print(f"MCP Server '{server_name}' registrado")
    
    return toolsets
```

### 8.3 Instalación de servidores MCP

```powershell
# Servidores Node.js
npm install -g @modelcontextprotocol/server-filesystem
npm install -g @modelcontextprotocol/server-github
npm install -g @executeautomation/playwright-mcp-server
npm install -g tavily-mcp

# Servidores Python
pip install uvx
uvx mcp-server-git --help
uvx mcp-server-fetch --help

# Playwright browsers
npx playwright install chromium
```

---

## 9. Fase 4 — Integración de ElevenLabs TTS

### 9.1 Cliente TTS

```python
# src/voice/tts.py
import os
from elevenlabs import ElevenLabs, VoiceSettings
from dotenv import load_dotenv

load_dotenv()

_client = ElevenLabs(api_key=os.getenv("ELEVENLABS_API_KEY"))
VOICE_ID = os.getenv("ELEVENLABS_VOICE_ID")
VOICE_ENABLED = os.getenv("VOICE_ENABLED", "true").lower() == "true"

def speak(text: str, blocking: bool = True) -> None:
    if not VOICE_ENABLED or not text.strip():
        return
    try:
        audio_stream = _client.text_to_speech.convert(
            voice_id=VOICE_ID,
            text=text,
            model_id="eleven_multilingual_v2",
            voice_settings=VoiceSettings(
                stability=0.5,
                similarity_boost=0.8,
                style=0.2,
                use_speaker_boost=True
            ),
            output_format="mp3_22050_32"
        )
        from src.voice.player import play_audio
        play_audio(audio_stream, blocking=blocking)
    except Exception as e:
        print(f"[TTS Error] {e}")
```

### 9.2 Reproductor de Audio

```python
# src/voice/player.py
import tempfile
import os
import threading

def play_audio(audio_stream, blocking: bool = True) -> None:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as tmp_file:
        tmp_path = tmp_file.name
        for chunk in audio_stream:
            if chunk:
                tmp_file.write(chunk)
    
    def _play():
        try:
            os.startfile(tmp_path)  # Windows
        except Exception as e:
            print(f"[Audio Player] Error: {e}")
        finally:
            import time
            time.sleep(5)
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
    
    if blocking:
        _play()
    else:
        threading.Thread(target=_play, daemon=True).start()
```

### 9.3 Eventos de Voz

```python
# src/voice/events.py
from src.voice.tts import speak

def on_task_complete(task_summary: str) -> None:
    speak(f"Tarea completada. {task_summary}")

def on_critical_action(action_description: str) -> None:
    speak(f"Atención. Estoy a punto de {action_description}. Por favor confirma.")

def on_error(error_description: str) -> None:
    speak(f"He detectado un error. {error_description}")

def on_greeting() -> None:
    speak("Hola. Soy Nexus, tu agente autónomo. En qué puedo ayudarte hoy?")
```

---

## 10. Fase 5 — CLI Interactiva

```python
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
```

```python
# main.py
from src.cli.interface import run

if __name__ == "__main__":
    run()
```

---

## 11. Flujos de Trabajo Principales

### Flujo 1: Investigación y Generación de Código

```
Usuario: "Investiga cómo implementar autenticación JWT en FastAPI y crea el código base"

Nexus:
  1. [Tavily MCP]    Busca FastAPI JWT authentication 2024
  2. [Fetch MCP]     Descarga la documentación oficial
  3. [Gemini]        Analiza y genera el código
  4. [Filesystem]    Crea archivos: auth.py, models.py, main.py
  5. [Terminal]      pip install fastapi python-jose passlib
  6. [Terminal]      Ejecuta los tests básicos
  7. [TTS]           "He creado la estructura de autenticación JWT."
```

### Flujo 2: Automatización Web

```
Usuario: "Revisa mi repositorio y lista los Issues abiertos sin asignar"

Nexus:
  1. [GitHub MCP]    Lista todos los Issues del repositorio
  2. [Gemini]        Filtra los no asignados y los prioriza
  3. [CLI output]    Muestra tabla con Issues pendientes
  4. [TTS]           "Encontré 3 issues sin asignar."
```

### Flujo 3: Debug y Corrección Autónoma

```
Usuario: "Ejecuta los tests y corrige los errores que encuentres"

Nexus:
  1. [Terminal MCP]  pytest tests/ -v
  2. [Gemini]        Analiza los errores
  3. [Filesystem]    Lee los archivos con errores
  4. [Gemini]        Genera las correcciones
  5. [Filesystem]    Aplica las correcciones
  6. [Terminal MCP]  pytest tests/ -v (segunda ejecución)
  7. ⚠️ [CONFIRM]   "¿Quieres hacer commit de las correcciones?"
  8. [Git MCP]       git commit -m "fix: corregir tests fallidos"
```

---

## 12. Gestión de Confirmaciones (Semi-Autonomía)

```python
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
    console.print(f"\n[bold yellow]ACCION CRITICA DETECTADA[/bold yellow]")
    console.print(f"[yellow]Acción:[/yellow] {action}")
    if details:
        console.print(f"[dim]Detalles:[/dim] {details}")
    confirmed = Confirm.ask("[bold]Confirmas esta accion?[/bold]", default=False)
    if confirmed:
        console.print("[green]Acción aprobada[/green]")
    else:
        console.print("[red]Acción cancelada[/red]")
    return confirmed
```

---

## 13. Variables de Entorno y Configuración

### `.env.example` — Plantilla completa

```env
# GEMINI — https://aistudio.google.com/apikey
GOOGLE_API_KEY=
GEMINI_MODEL=gemini-2.0-flash

# ELEVENLABS — https://elevenlabs.io/app/settings/api-keys
ELEVENLABS_API_KEY=
ELEVENLABS_VOICE_ID=

# GITHUB PAT — https://github.com/settings/tokens (permisos: repo, workflow)
GITHUB_TOKEN=

# TAVILY — https://tavily.com
TAVILY_API_KEY=

# AGENTE
AGENT_NAME=Nexus
AGENT_CONFIRM_CRITICAL=true
AGENT_LOG_LEVEL=INFO
VOICE_ENABLED=true
WORKSPACE_DIR=C:\Users\diego\Documents\Proyects\AI_Proyects\ai-agent
```

---

## 14. Roadmap de Expansión

### Fase MVP (Este documento)
- [x] Google ADK + Gemini 2.0 Flash
- [x] MCP: Filesystem, Terminal, Git, GitHub, Tavily, Fetch, Playwright
- [x] ElevenLabs TTS con voz consistente
- [x] CLI interactiva con Rich + prompt_toolkit
- [x] Sistema de confirmaciones semi-autónomo

### Fase 2 — Memoria Persistente
- [ ] Memory MCP — Memoria a largo plazo
- [ ] Qdrant MCP o Chroma MCP — Base de datos vectorial para RAG

### Fase 3 — Desarrollo Avanzado
- [ ] Docker MCP — Ejecutar código en contenedores aislados
- [ ] PostgreSQL MCP — Gestión de bases de datos
- [ ] Pytest MCP — Testing automatizado con cobertura

### Fase 4 — Despliegue y Observabilidad
- [ ] Vercel/Railway MCP — Deploys automáticos
- [ ] Sentry MCP — Monitoreo de errores en producción
- [ ] Grafana/Prometheus MCP — Métricas del agente

### Fase 5 — Control del Computador
- [ ] Desktop MCP — Control de la interfaz gráfica
- [ ] Computer Use MCP — Interacción con apps del escritorio
- [ ] Clipboard MCP — Acceso al portapapeles

---

## 15. Buenas Prácticas y Seguridad

### Seguridad

1. **Nunca commitees el `.env`** — Usa `.env.example` como plantilla pública
2. **Rota tus API keys regularmente** — Especialmente el GitHub PAT
3. **Limita el scope del Filesystem MCP** — Solo al directorio del proyecto
4. **Revisa siempre las acciones críticas** — El modo semi-autónomo está diseñado para esto
5. **Usa ambientes virtuales** — Nunca instales dependencias de forma global

### Optimización con el Free Plan de Gemini

| Consideración | Solución |
|---|---|
| Límite de RPM | Backoff exponencial con `tenacity` |
| Límite de tokens | Truncar contexto largo, usar resúmenes |
| Límite diario | Cachear respuestas con `diskcache` |

```python
# Retry con backoff para Gemini free plan
from tenacity import retry, wait_exponential, stop_after_attempt

@retry(wait=wait_exponential(min=1, max=60), stop=stop_after_attempt(5))
async def call_gemini_with_retry(runner, **kwargs):
    return await runner.run_async(**kwargs)
```

### Logging

```python
import logging

logging.basicConfig(
    level=os.getenv("AGENT_LOG_LEVEL", "INFO"),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("logs/agent.log", encoding="utf-8")
    ]
)
```

---

> Flujo de trabajo base (`Arquitectura_MCP_Agente_IA.md`):
> `Investigar → Generar código → Ejecutar → Probar → Detectar errores → Corregir → Commit → Desplegar → Actualizar memoria`
>
> Comienza por la **Fase 1** y valida cada paso antes de continuar. ¡Suerte construyendo Nexus!
