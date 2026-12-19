import dotenv from "dotenv";
import type { FrenteId } from "./types";

dotenv.config();

export interface AppConfig {
  port: number;
  geminiApiKey: string;
  ncbiApiKey: string;
  geminiModel: string;
  aiTemperature: number;
  aiMaxTokens: number;
  proxyTimeoutMs: number;
  frenteUrls: Record<FrenteId, string>;
}

const rawGeminiKey = (process.env.GEMINI_API_KEY ?? "").trim();

export const config: AppConfig = {
  port: Number(process.env.PORT ?? 3000),
  geminiApiKey: rawGeminiKey === "your-gemini-api-key-here" ? "" : rawGeminiKey,
  ncbiApiKey: (process.env.NCBI_API_KEY ?? "").trim(),
  geminiModel: process.env.GEMINI_MODEL ?? "gemini-2.5-flash",
  aiTemperature: Number(process.env.AI_TEMPERATURE ?? 0.1),
  aiMaxTokens: Number(process.env.AI_MAX_TOKENS ?? 4096),
  proxyTimeoutMs: Number(process.env.PROXY_TIMEOUT_MS ?? 20000),
  frenteUrls: {
    frente_a: process.env.FRENTE_A_API_URL ?? process.env.PROBIO_MATRIX_API_URL ?? "",
    frente_b: process.env.FRENTE_B_API_URL ?? "",
    frente_c: process.env.FRENTE_C_API_URL?.trim() || "http://127.0.0.1:8007",
  },
};
