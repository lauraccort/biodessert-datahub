import { spawn, type ChildProcess } from "node:child_process";
import { existsSync } from "node:fs";
import path from "node:path";
import { setTimeout as esperar } from "node:timers/promises";
import { config } from "../src/config";

const pasta = path.resolve(process.env.FRENTE_C_DIR || "../../FrenteC_Biodessert");
const python = process.env.FRENTE_C_PYTHON || path.join(
  pasta, ".venv", process.platform === "win32" ? "Scripts/python.exe" : "bin/python"
);
const processos = new Set<ChildProcess>();
let encerrando = false;

function parar(codigo: number) {
  if (encerrando) return;
  encerrando = true;
  process.exitCode = codigo;
  for (const filho of processos) filho.kill("SIGTERM");
  setTimeout(() => {
    for (const filho of processos) filho.kill("SIGKILL");
  }, 5000).unref();
}

function iniciar(executavel: string, args: string[], cwd: string) {
  const filho = spawn(executavel, args, { cwd, stdio: "inherit" });
  processos.add(filho);
  filho.once("error", (erro) => {
    console.error(erro.message);
    parar(1);
  });
  filho.once("close", (codigo, sinal) => {
    processos.delete(filho);
    parar(sinal === "SIGINT" ? 0 : codigo ?? 1);
  });
}

async function main() {
  const url = new URL(config.frenteUrls.frente_c);
  if (url.protocol !== "http:" || url.hostname !== "127.0.0.1" || url.href !== url.origin + "/") {
    throw new Error("FRENTE_C_API_URL deve usar http://127.0.0.1:porta.");
  }
  const porta = url.port || "80";
  if (!Number(porta) || Number(porta) === config.port) throw new Error("Escolha portas válidas e distintas.");
  if (!existsSync(path.join(pasta, "app/main.py"))) throw new Error("Confira FRENTE_C_DIR.");
  if (!process.env.FRENTE_C_PYTHON && !existsSync(python)) {
    throw new Error("Prepare a .venv da Frente C ou configure FRENTE_C_PYTHON.");
  }
  iniciar(python, ["-B", "-m", "uvicorn", "app.main:app", "--host", url.hostname,
    "--port", porta, "--no-proxy-headers", "--no-access-log"], pasta);
  const prazo = Date.now() + 30000;
  while (!encerrando && Date.now() < prazo) {
    await esperar(300);
    if (encerrando) return;
    const resposta = await fetch(url.origin + "/openapi.json", {
      signal: AbortSignal.timeout(3000), redirect: "error",
    }).catch(() => null);
    if (!resposta?.ok) continue;
    const schema = await resposta.json();
    if (!schema.paths?.["/dicionario"] || !schema.paths?.["/freire/resumo"]) {
      throw new Error("A API encontrada na porta configurada não corresponde à Frente C.");
    }
    if (!encerrando) iniciar(process.execPath, ["--import", "tsx", "src/server.ts"], process.cwd());
    return;
  }
  if (!encerrando) throw new Error("A Frente C não iniciou em 30 segundos.");
}

process.once("SIGINT", () => parar(0));
process.once("SIGTERM", () => parar(0));
main().catch((erro) => {
  console.error(erro.message);
  parar(1);
});
