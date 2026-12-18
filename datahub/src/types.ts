import { z } from "zod";

export const FrenteIdSchema = z.enum(["frente_a", "frente_b", "frente_c"]);
export type FrenteId = z.infer<typeof FrenteIdSchema>;

export const HttpMethodSchema = z.enum(["GET", "POST", "PUT", "PATCH", "DELETE"]);
export type HttpMethod = z.infer<typeof HttpMethodSchema>;

export interface EndpointParam {
  name: string;
  location: "query" | "path" | "header";
  required?: boolean;
  description?: string;
  example?: string;
}

export interface AttachedEndpoint {
  id: string;
  frenteId: FrenteId;
  name: string;
  method: HttpMethod;
  path: string;
  group: string;
  description: string;
  params?: EndpointParam[];
  sampleBody?: unknown;
}

export interface FrenteDefinition {
  id: FrenteId;
  code: string;
  name: string;
  domainTitle: string;
  description: string;
  accentColor: string;
  plannedDomains: string[];
  defaultBaseUrl: string;
  endpoints: AttachedEndpoint[];
}

export const ProxyRequestSchema = z.object({
  frenteId: FrenteIdSchema,
  method: HttpMethodSchema.default("GET"),
  url: z.string().trim().min(1, "Informe a URL ou caminho da requisição."),
  headers: z.record(z.string()).optional().default({}),
  queryParams: z.record(z.string()).optional().default({}),
  body: z.unknown().optional(),
});
export type ProxyRequestInput = z.infer<typeof ProxyRequestSchema>;

export interface ProxyResponsePayload {
  frenteId: FrenteId;
  request: {
    method: HttpMethod;
    resolvedUrl: string;
    headers: Record<string, string>;
    body?: unknown;
  };
  response: {
    ok: boolean;
    status: number;
    statusText: string;
    durationMs: number;
    contentType: string;
    sizeBytes: number;
    isJson: boolean;
    headers: Record<string, string>;
    data: unknown;
    rawText: string;
  };
  fetchedAt: string;
}

export const ReadSingleResponseSchema = z.object({
  frenteId: FrenteIdSchema,
  method: HttpMethodSchema.default("GET"),
  url: z.string().trim().min(1),
  status: z.number().int(),
  contentType: z.string().optional().default("application/json"),
  data: z.unknown(),
});
export type ReadSingleResponseInput = z.infer<typeof ReadSingleResponseSchema>;

export interface FieldContentItem {
  campo: string;
  descricao_conteudo: string;
}

export interface SingleResponseReading {
  resumo_factual: string;
  estrutura_e_campos: FieldContentItem[];
  itens_ou_registros: string[];
  observacoes_do_payload: string[];
}

export interface ReadResponseResult {
  frenteId: FrenteId;
  url: string;
  method: HttpMethod;
  status: number;
  mode: "gemini_ai" | "local_inspector";
  model: string;
  truncatedForAi: boolean;
  reading: SingleResponseReading;
  readAt: string;
}
