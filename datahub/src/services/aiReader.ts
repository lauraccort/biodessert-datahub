import { GoogleGenAI, Type } from "@google/genai";
import { z } from "zod";
import { config } from "../config";
import { getFrenteDefinition } from "../frentes/registry";
import type {
  FieldContentItem,
  ReadResponseResult,
  ReadSingleResponseInput,
  SingleResponseReading,
} from "../types";

const MAX_AI_PAYLOAD_CHARS = 32_000;

const SYSTEM_INSTRUCTION = `Você é um leitor técnico fiel de respostas de API para a plataforma BioDessert DataHub.

REGRAS INVIOLÁVEIS:
1. ESCOPO ÚNICO (UMA REQUISIÇÃO POR VEZ): Analise EXCLUSIVAMENTE o conteúdo da única requisição e resposta HTTP fornecida nesta chamada. Nunca cruze, combine ou relacione informações com outras APIs, outras frentes ou consultas anteriores.
2. PROIBIÇÃO DE SÍNTESE OU RECOMENDAÇÃO: NÃO gere recomendações de produtos, conclusões coesas, hipóteses científicas ou sugestões criativas. Seu único papel é informar exatamente qual conteúdo está presente nesta resposta.
3. FIDELIDADE ESTRITA AOS DADOS: Baseie-se apenas nas chaves, valores, IDs, contagens, unidades e textos presentes no payload retornado. Não utilize conhecimento externo para preencher lacunas ou presumir significados não presentes nos dados.
4. TRANSPARÊNCIA DE FORMATO E LACUNAS: Liste os campos principais encontrados, os registros/valores retornados (preservando identificadores e unidades) e registre em 'observacoes_do_payload' caso a resposta seja um erro HTTP, esteja vazia ou tenha sido truncada.`;

const SingleReadingSchema = z.object({
  resumo_factual: z.string(),
  estrutura_e_campos: z.array(
    z.object({
      campo: z.string(),
      descricao_conteudo: z.string(),
    })
  ),
  itens_ou_registros: z.array(z.string()),
  observacoes_do_payload: z.array(z.string()),
});

const GEMINI_READING_SCHEMA = {
  type: Type.OBJECT,
  properties: {
    resumo_factual: {
      type: Type.STRING,
      description:
        "Descrição objetiva e direta do conteúdo retornado por esta única resposta da API, sem recomendações nem cruzamento com outras fontes.",
    },
    estrutura_e_campos: {
      type: Type.ARRAY,
      items: {
        type: Type.OBJECT,
        properties: {
          campo: { type: Type.STRING },
          descricao_conteudo: { type: Type.STRING },
        },
        required: ["campo", "descricao_conteudo"],
      },
      description:
        "Lista das chaves ou seções encontradas na resposta e do conteúdo contido em cada uma.",
    },
    itens_ou_registros: {
      type: Type.ARRAY,
      items: { type: Type.STRING },
      description:
        "Itens, registros ou valores específicos presentes no retorno desta requisição, mantendo IDs, quantidades e unidades exatamente como recebidos.",
    },
    observacoes_do_payload: {
      type: Type.ARRAY,
      items: { type: Type.STRING },
      description:
        "Observações estritas sobre o retorno (ex.: status de erro, listas vazias, paginação ou truncamento do payload).",
    },
  },
  required: [
    "resumo_factual",
    "estrutura_e_campos",
    "itens_ou_registros",
    "observacoes_do_payload",
  ],
};

interface PayloadMetadata {
  kind: "array" | "object" | "primitive" | "empty";
  topLevelKeys: string[];
  arrayLength: number | null;
  serialized: string;
  truncated: boolean;
  totalChars: number;
}

function summarizeValuePreview(value: unknown): string {
  if (value === null) return "null";
  if (value === undefined) return "undefined";
  if (Array.isArray(value)) return `Array(${value.length} item(ns))`;
  if (typeof value === "object") {
    const keys = Object.keys(value as Record<string, unknown>);
    return `Objeto com ${keys.length} chave(s): ${keys.slice(0, 6).join(", ")}${keys.length > 6 ? "..." : ""}`;
  }
  const text = String(value);
  return text.length > 160 ? `${text.slice(0, 160)}...` : text;
}

function inspectPayload(data: unknown): PayloadMetadata {
  if (data === null || data === undefined || data === "") {
    return {
      kind: "empty",
      topLevelKeys: [],
      arrayLength: null,
      serialized: "",
      truncated: false,
      totalChars: 0,
    };
  }

  let kind: PayloadMetadata["kind"] = "primitive";
  let topLevelKeys: string[] = [];
  let arrayLength: number | null = null;

  if (Array.isArray(data)) {
    kind = "array";
    arrayLength = data.length;
  } else if (typeof data === "object") {
    kind = "object";
    topLevelKeys = Object.keys(data as Record<string, unknown>);
  }

  const fullSerialized =
    typeof data === "string" ? data : JSON.stringify(data, null, 2) ?? "";
  const truncated = fullSerialized.length > MAX_AI_PAYLOAD_CHARS;
  const serialized = truncated
    ? fullSerialized.slice(0, MAX_AI_PAYLOAD_CHARS)
    : fullSerialized;

  return {
    kind,
    topLevelKeys,
    arrayLength,
    serialized,
    truncated,
    totalChars: fullSerialized.length,
  };
}

function buildDeterministicReading(
  input: ReadSingleResponseInput,
  meta: PayloadMetadata,
  fallbackReason?: string
): SingleResponseReading {
  const frente = getFrenteDefinition(input.frenteId);
  const campos: FieldContentItem[] = [];
  const itens: string[] = [];
  const observacoes: string[] = [];

  if (fallbackReason) {
    observacoes.push(fallbackReason);
  }
  if (input.status >= 400) {
    observacoes.push(`A requisição retornou status HTTP ${input.status}.`);
  }
  if (meta.truncated) {
    observacoes.push(
      `Payload extenso (${meta.totalChars} caracteres); inspeção limitada aos primeiros ${MAX_AI_PAYLOAD_CHARS} caracteres.`
    );
  }

  if (meta.kind === "empty") {
    return {
      resumo_factual: `[${frente.code}] ${input.method} ${input.url} retornou status ${input.status} com corpo vazio.`,
      estrutura_e_campos: [],
      itens_ou_registros: [],
      observacoes_do_payload: [...observacoes, "Nenhum conteúdo retornado no corpo da resposta."],
    };
  }

  if (meta.kind === "array" && Array.isArray(input.data)) {
    const sample = input.data.slice(0, 10);
    sample.forEach((item, idx) => {
      itens.push(`Item [${idx}]: ${summarizeValuePreview(item)}`);
    });
    if (input.data.length > 10) {
      observacoes.push(`Exibindo amostra dos primeiros 10 de ${input.data.length} itens do array.`);
    }
    if (input.data[0] && typeof input.data[0] === "object" && !Array.isArray(input.data[0])) {
      for (const [key, val] of Object.entries(input.data[0] as Record<string, unknown>)) {
        campos.push({
          campo: key,
          descricao_conteudo: `Presente no primeiro registro (${summarizeValuePreview(val)})`,
        });
      }
    }
    return {
      resumo_factual: `[${frente.code}] ${input.method} ${input.url} retornou status ${input.status} com uma lista contendo ${input.data.length} item(ns).`,
      estrutura_e_campos: campos,
      itens_ou_registros: itens,
      observacoes_do_payload: observacoes,
    };
  }

  if (meta.kind === "object" && typeof input.data === "object" && input.data !== null) {
    const obj = input.data as Record<string, unknown>;
    for (const [key, val] of Object.entries(obj)) {
      campos.push({
        campo: key,
        descricao_conteudo: summarizeValuePreview(val),
      });
      if (Array.isArray(val)) {
        itens.push(`Campo "${key}": ${val.length} registro(s). Amostra: ${summarizeValuePreview(val[0])}`);
      } else {
        itens.push(`${key}: ${summarizeValuePreview(val)}`);
      }
    }
    return {
      resumo_factual: `[${frente.code}] ${input.method} ${input.url} retornou status ${input.status} com um objeto JSON de ${meta.topLevelKeys.length} chave(s): ${meta.topLevelKeys.join(", ")}.`,
      estrutura_e_campos: campos,
      itens_ou_registros: itens.slice(0, 20),
      observacoes_do_payload: observacoes,
    };
  }

  return {
    resumo_factual: `[${frente.code}] ${input.method} ${input.url} retornou status ${input.status} em texto/valor simples (${meta.totalChars} caracteres).`,
    estrutura_e_campos: [{ campo: "body", descricao_conteudo: summarizeValuePreview(input.data) }],
    itens_ou_registros: [meta.serialized.slice(0, 500)],
    observacoes_do_payload: observacoes,
  };
}

/**
 * Single-request AI reader using @google/genai.
 * Strictly reads and explains ONLY the payload of one API call without
 * cross-synthesizing or generating product recommendations.
 */
export class AIReaderService {
  private readonly ai: GoogleGenAI | null = config.geminiApiKey
    ? new GoogleGenAI({ apiKey: config.geminiApiKey })
    : null;

  private buildContents(input: ReadSingleResponseInput, meta: PayloadMetadata): string {
    const frente = getFrenteDefinition(input.frenteId);
    const metaLines = [
      `Frente selecionada: ${frente.name}`,
      `Método HTTP: ${input.method}`,
      `URL requisitada: ${input.url}`,
      `Status HTTP: ${input.status}`,
      `Content-Type: ${input.contentType}`,
      `Tipo do payload: ${meta.kind}`,
      meta.arrayLength !== null ? `Quantidade total de itens no array raiz: ${meta.arrayLength}` : null,
      meta.topLevelKeys.length > 0 ? `Chaves principais do objeto raiz: ${meta.topLevelKeys.join(", ")}` : null,
      meta.truncated
        ? `AVISO DE TRUNCAMENTO: O payload possui ${meta.totalChars} caracteres no total; abaixo estão apenas os primeiros ${MAX_AI_PAYLOAD_CHARS} caracteres.`
        : null,
    ].filter(Boolean);

    return [
      "METADADOS DESTA ÚNICA REQUISIÇÃO:",
      metaLines.join("\n"),
      "",
      "CONTEÚDO RETORNADO PELA API:",
      meta.serialized || "(corpo vazio)",
      "",
      "TAREFA:",
      "Leia exclusivamente esta resposta e descreva exatamente qual informação ela contém em cada campo/registro, sem recomendar formulações nem cruzar com outras fontes.",
    ].join("\n");
  }

  async readSingleResponse(input: ReadSingleResponseInput): Promise<ReadResponseResult> {
    const meta = inspectPayload(input.data);
    const readAt = new Date().toISOString();

    if (input.frenteId === "frente_c" || !this.ai) {
      return {
        frenteId: input.frenteId,
        url: input.url,
        method: input.method,
        status: input.status,
        mode: "local_inspector",
        model: "deterministic-inspector",
        truncatedForAi: meta.truncated,
        reading: buildDeterministicReading(
          input,
          meta,
          input.frenteId === "frente_c"
            ? "Acervo local da Frente C. Leitura estrutural sem envio ao Gemini."
            : "GEMINI_API_KEY não configurada no .env — exibindo leitura estrutural local do payload."
        ),
        readAt,
      };
    }

    try {
      const response = await this.ai.models.generateContent({
        model: config.geminiModel,
        contents: this.buildContents(input, meta),
        config: {
          systemInstruction: SYSTEM_INSTRUCTION,
          temperature: config.aiTemperature,
          maxOutputTokens: config.aiMaxTokens,
          responseMimeType: "application/json",
          responseSchema: GEMINI_READING_SCHEMA,
        },
      });

      const rawText = response.text?.trim();
      if (!rawText) {
        throw new Error("Resposta vazia do modelo Gemini.");
      }

      const parsed = SingleReadingSchema.parse(JSON.parse(rawText));
      return {
        frenteId: input.frenteId,
        url: input.url,
        method: input.method,
        status: input.status,
        mode: "gemini_ai",
        model: config.geminiModel,
        truncatedForAi: meta.truncated,
        reading: parsed,
        readAt,
      };
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      console.error("[AIReader] Falha na chamada Gemini; usando leitor local:", msg);
      return {
        frenteId: input.frenteId,
        url: input.url,
        method: input.method,
        status: input.status,
        mode: "local_inspector",
        model: "deterministic-fallback",
        truncatedForAi: meta.truncated,
        reading: buildDeterministicReading(
          input,
          meta,
          `Fallback estrutural local ativado devido a erro na chamada Gemini: ${msg}`
        ),
        readAt,
      };
    }
  }
}
