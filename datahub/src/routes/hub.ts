import { Router } from "express";
import { ZodError } from "zod";
import { config } from "../config";
import { listFrentes } from "../frentes/registry";
import { AIReaderService } from "../services/aiReader";
import { HttpProxyError, executeProxyRequest } from "../services/httpProxy";
import { ProxyRequestSchema, ReadSingleResponseSchema } from "../types";

export const hubRouter = Router();
const aiReader = new AIReaderService();

hubRouter.get("/health", (_req, res) => {
  const frentes = listFrentes().map((f) => ({
    id: f.id,
    code: f.code,
    name: f.name,
    attachedCount: f.endpoints.length,
  }));

  res.json({
    name: "BioDessert DataHub API Workbench",
    version: "1.0.0",
    status: "online",
    ai: {
      provider: "gemini",
      model: config.geminiModel,
      mode: config.geminiApiKey ? "gemini_ai" : "local_inspector",
      configured: Boolean(config.geminiApiKey),
    },
    frentes,
  });
});

hubRouter.get("/frentes", (_req, res) => {
  res.json({
    frentes: listFrentes(),
  });
});

// A conexão ao FastAPI parte do Hub. Verifique o cliente original antes de encaminhar.
hubRouter.use(["/proxy/request", "/ai/read"], (req, res, next) => {
  if (req.body?.frenteId !== "frente_c") return next();
  res.set("Cache-Control", "no-store");
  const host = req.get("host") ?? "";
  const origin = req.get("origin");
  if (!["127.0.0.1", "::1", "::ffff:127.0.0.1"].includes(req.socket.remoteAddress ?? "") ||
      !/^(127\.0\.0\.1|localhost|\[::1\])(:[0-9]{1,5})?$/.test(host) ||
      (origin !== undefined && origin !== "http://" + host) ||
      req.get("sec-fetch-site") === "cross-site" || req.get("forwarded") ||
      req.get("x-forwarded-host") || req.get("x-forwarded-for")) {
    res.status(403).json({ error: "Frente C disponível somente na origem local do DataHub." });
    return;
  }
  next();
});

hubRouter.post("/proxy/request", async (req, res) => {
  try {
    const parsed = ProxyRequestSchema.parse(req.body);
    const result = await executeProxyRequest(parsed);
    res.json(result);
  } catch (err) {
    if (err instanceof ZodError) {
      res.status(400).json({
        error: "Dados da requisição inválidos.",
        details: err.errors.map((e) => `${e.path.join(".")}: ${e.message}`),
      });
      return;
    }
    if (err instanceof HttpProxyError) {
      res.status(err.statusCode).json({ error: err.message });
      return;
    }
    const detail = err instanceof Error ? err.message : String(err);
    res.status(500).json({ error: `Erro interno ao executar proxy: ${detail}` });
  }
});

hubRouter.post("/ai/read", async (req, res) => {
  try {
    const parsed = ReadSingleResponseSchema.parse(req.body);
    const result = await aiReader.readSingleResponse(parsed);
    res.json(result);
  } catch (err) {
    if (err instanceof ZodError) {
      res.status(400).json({
        error: "Payload inválido para leitura por IA.",
        details: err.errors.map((e) => `${e.path.join(".")}: ${e.message}`),
      });
      return;
    }
    const detail = err instanceof Error ? err.message : String(err);
    res.status(500).json({ error: `Erro ao ler resposta com IA: ${detail}` });
  }
});
