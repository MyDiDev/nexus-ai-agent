import asyncio
import os
from src.agent.runner import run_agent_turn

async def test_mcp_integration():
    print("Iniciando prueba de integración de MCPs y comportamiento agéntico...")
    
    # Prompt diseñado para forzar el uso de herramientas MCP
    prompt = (
        "Por favor, actúa de manera agéntica. Usa tu navegador (herramienta web/playwright) "
        "para navegar a 'https://example.com' y dime qué título tiene la página. "
        "Luego, usa la herramienta de filesystem para listar los archivos de la carpeta actual "
        "y finalmente, crea un archivo llamado 'mcp_test_output.txt' en la carpeta actual "
        "escribiendo el título de la página y los archivos encontrados."
    )
    
    print(f"Enviando instrucción al agente: {prompt}\n")
    try:
        response, _ = await run_agent_turn(prompt)
        print("\n=== RESPUESTA DEL AGENTE ===")
        print(response)
        print("============================\n")
        
        # Verificar si el archivo fue creado
        if os.path.exists("mcp_test_output.txt"):
            print("✅ ¡EXITO! El agente utilizó el Filesystem MCP para crear el archivo.")
            with open("mcp_test_output.txt", "r") as f:
                print("Contenido de mcp_test_output.txt:\n" + f.read())
            # Limpiar
            os.remove("mcp_test_output.txt")
        else:
            print("❌ ERROR: El agente NO creó el archivo esperado con el Filesystem MCP.")
            
    except Exception as e:
        print(f"❌ Error durante la ejecución del agente: {e}")

if __name__ == "__main__":
    asyncio.run(test_mcp_integration())
