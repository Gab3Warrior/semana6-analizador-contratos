from dotenv import load_dotenv
load_dotenv(override=True)

import anthropic
import os
from datetime import datetime

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

def analizar_contrato(codigo_solidity, nombre="Contrato"):
    resp = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=800,
        system="""Eres un auditor experto en smart contracts de Ethereum.
Analiza el código Solidity y responde en este formato exacto:

CONTRATO: [nombre]
FECHA: [fecha]

VULNERABILIDADES ENCONTRADAS:
- [CRÍTICA/ALTA/MEDIA/BAJA] [nombre]: [descripción breve]

CÓDIGO VULNERABLE:
[línea o patrón problemático]

RECOMENDACIÓN:
[cómo corregirlo]

PUNTUACIÓN DE SEGURIDAD: [0-100]
VEREDICTO: [SEGURO/REVISAR/PELIGROSO]""",
        messages=[{
            "role": "user",
            "content": f"Analiza este contrato llamado {nombre}:\n\n```solidity\n{codigo_solidity}\n```"
        }]
    )
    return resp.content[0].text

# ── Contratos de prueba ───────────────────────

contrato_vulnerable = """
pragma solidity ^0.8.0;
contract BancoInseguro {
    mapping(address => uint256) public balances;
    
    function depositar() public payable {
        balances[msg.sender] += msg.value;
    }
    
    function retirar() public {
        uint256 monto = balances[msg.sender];
        require(monto > 0);
        (bool ok,) = msg.sender.call{value: monto}("");
        require(ok);
        balances[msg.sender] = 0;
    }
}
"""

contrato_seguro = """
pragma solidity ^0.8.0;
contract BancoSeguro {
    mapping(address => uint256) public balances;
    
    function depositar() public payable {
        balances[msg.sender] += msg.value;
    }
    
    function retirar() public {
        uint256 monto = balances[msg.sender];
        require(monto > 0, "Sin fondos");
        balances[msg.sender] = 0;
        (bool ok,) = msg.sender.call{value: monto}("");
        require(ok, "Transferencia fallida");
    }
}
"""

# ── Análisis ──────────────────────────────────
for nombre, codigo in [
    ("BancoInseguro", contrato_vulnerable),
    ("BancoSeguro", contrato_seguro)
]:
    print(f"\n{'='*55}")
    print(f"Analizando: {nombre}")
    print(f"{'='*55}")
    print(analizar_contrato(codigo, nombre))
    # ── Modo interactivo ──────────────────────────
print(f"\n{'='*55}")
print("MODO INTERACTIVO")
print("Pega tu contrato Solidity (escribe FIN en línea nueva para terminar):")
print(f"{'='*55}\n")

lineas = []
while True:
    linea = input()
    if linea.strip() == "FIN":
        break
    lineas.append(linea)

if lineas:
    codigo_usuario = "\n".join(lineas)
    print("\nAnalizando tu contrato...")
    print(analizar_contrato(codigo_usuario, "ContratoUsuario"))