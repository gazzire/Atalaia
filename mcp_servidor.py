"""Servidor MCP mínimo (stdio): o assistente pede o exame e o Atalaia responde."""
import json, sys

import central

FERRAMENTA = {"name": "examinar", "description": "Examina um MCP, skill ou agente (link do GitHub ou caminho) sem executar.",
              "inputSchema": {"type": "object", "properties": {"alvo": {"type": "string"}}, "required": ["alvo"]}}


def responder(m):
    metodo = m.get("method")
    if metodo == "initialize":
        return {"protocolVersion": m.get("params", {}).get("protocolVersion", "2024-11-05"),
                "capabilities": {"tools": {}}, "serverInfo": {"name": "atalaia", "version": "0.1.0"}}
    if metodo == "tools/list":
        return {"tools": [FERRAMENTA]}
    if metodo == "tools/call" and m["params"].get("name") == "examinar":
        try:
            texto = central.examinar(m["params"]["arguments"]["alvo"])["relatorio"]
            return {"content": [{"type": "text", "text": texto}]}
        except Exception as e:
            return {"content": [{"type": "text", "text": f"Exame não concluído: {type(e).__name__}"}], "isError": True}
    return {} if metodo == "ping" else None


def main():
    for linha in sys.stdin:
        try:
            m = json.loads(linha)
            if "id" not in m:
                continue
            r = responder(m)
            saida = {"jsonrpc": "2.0", "id": m["id"]}
            saida.update({"result": r} if r is not None else {"error": {"code": -32601, "message": "método não suportado"}})
            print(json.dumps(saida), flush=True)
        except (ValueError, KeyError, AttributeError):
            continue
    return 0


if __name__ == "__main__":
    sys.exit(main())
