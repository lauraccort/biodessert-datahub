import { catalogoC } from "../frentes/catalogoC";
import { config } from "../config";
import type { ProxyRequestInput, ProxyResponsePayload } from "../types";

export class HttpProxyError extends Error {
  constructor(
    public readonly statusCode: number,
    message: string
  ) {
    super(message);
    this.name = "HttpProxyError";
  }
}

const BLOCKED_REQUEST_HEADERS = new Set([
  "host",
  "connection",
  "content-length",
  "accept-encoding",
]);

function buildTargetUrl(rawUrl: string, queryParams: Record<string, string>): URL {
  let parsed: URL;
  try {
    parsed = new URL(rawUrl);
  } catch {
    throw new HttpProxyError(
      400,
      `URL inválida: "${rawUrl}". Informe uma URL completa começando com http:// ou https:// (ou configure a URL base da Frente).`
    );
  }

  if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
    throw new HttpProxyError(400, "Apenas protocolos http:// e https:// são suportados.");
  }

  for (const [key, value] of Object.entries(queryParams)) {
    const cleanKey = key.trim();
    if (!cleanKey) continue;
    parsed.searchParams.set(cleanKey, value);
  }

  return parsed;
}

// A Frente C só aceita as operações publicadas pelo FastAPI local.
function destinoFrenteC(input: ProxyRequestInput): URL {
  const base = buildTargetUrl(config.frenteUrls.frente_c, {});
  if (base.protocol !== "http:" || base.hostname !== "127.0.0.1" ||
      base.pathname !== "/" || base.username || base.password || base.search || base.hash) {
    throw new HttpProxyError(500, "FRENTE_C_API_URL deve usar http://127.0.0.1:porta.");
  }
  const url = input.url.startsWith("/") ? base.origin + input.url : input.url;
  // O formulário do hub inclui filtros opcionais vazios. O FastAPI aplica os padrões ao omiti-los.
  const filtros = Object.fromEntries(Object.entries(input.queryParams).filter(([, v]) => v !== ""));
  const destino = buildTargetUrl(url, filtros);
  if (destino.origin !== base.origin || destino.username || destino.password || destino.hash) {
    throw new HttpProxyError(403, "Destino fora da API local da Frente C.");
  }
  const partes = destino.pathname.split("/");
  const permitido = catalogoC.some((endpoint) => {
    const modelo = endpoint.path.split("/");
    return endpoint.method === input.method && modelo.length === partes.length &&
      modelo.every((parte, i) => parte.startsWith(":")
        ? Boolean(partes[i]) && !/%2f/i.test(partes[i]) && !partes[i].startsWith(":")
        : parte === partes[i]);
  });
  if (!permitido) throw new HttpProxyError(400, "Método ou caminho ausente do catálogo da Frente C.");
  return destino;
}

function buildRequestHeaders(
  customHeaders: Record<string, string>,
  hasBody: boolean
): Record<string, string> {
  const headers: Record<string, string> = {
    Accept: "application/json, text/plain;q=0.9, */*;q=0.8",
  };

  for (const [key, value] of Object.entries(customHeaders)) {
    const trimmedKey = key.trim();
    if (!trimmedKey || BLOCKED_REQUEST_HEADERS.has(trimmedKey.toLowerCase())) {
      continue;
    }
    headers[trimmedKey] = value;
  }

  const hasContentType = Object.keys(headers).some(
    (k) => k.toLowerCase() === "content-type"
  );
  if (hasBody && !hasContentType) {
    headers["Content-Type"] = "application/json";
  }

  return headers;
}

function isNcbiDatasetsRequest(frenteId: string, targetUrl: URL): boolean {
  return frenteId === "frente_a" &&
    targetUrl.hostname === "api.ncbi.nlm.nih.gov" &&
    targetUrl.pathname.startsWith("/datasets/v2/");
}

function redactApiKey(headers: Record<string, string>): Record<string, string> {
  return Object.fromEntries(
    Object.entries(headers).map(([key, value]) => [
      key,
      key.toLowerCase() === "api-key" ? "[REDACTED]" : value,
    ])
  );
}

function parseResponseData(rawText: string, contentType: string): { isJson: boolean; data: unknown } {
  const looksLikeJson =
    contentType.toLowerCase().includes("json") ||
    rawText.trimStart().startsWith("{") ||
    rawText.trimStart().startsWith("[");

  if (!looksLikeJson || rawText.trim() === "") {
    return { isJson: false, data: rawText };
  }

  try {
    return { isJson: true, data: JSON.parse(rawText) as unknown };
  } catch {
    return { isJson: false, data: rawText };
  }
}

/**
 * Executes a single HTTP request to a target API endpoint on behalf of the UI,
 * avoiding browser CORS restrictions and capturing status, headers, timing, and payload.
 */
export async function executeProxyRequest(
  input: ProxyRequestInput
): Promise<ProxyResponsePayload> {
  const localC = input.frenteId === "frente_c";
  const targetUrl = localC ? destinoFrenteC(input) : buildTargetUrl(input.url, input.queryParams);
  if (!localC && ["localhost", "127.0.0.1", "[::1]"].includes(targetUrl.hostname)
      && targetUrl.port === new URL(config.frenteUrls.frente_c).port) {
    throw new HttpProxyError(403, "Use a Frente C para consultar este serviço local.");
  }
  const canSendBody = input.method !== "GET" && input.body !== undefined;
  const serializedBody = canSendBody
    ? typeof input.body === "string"
      ? input.body
      : JSON.stringify(input.body)
    : undefined;

  const requestHeaders = buildRequestHeaders(input.headers, canSendBody);
  const usesNcbiDatasetsKey = isNcbiDatasetsRequest(input.frenteId, targetUrl);
  if (usesNcbiDatasetsKey && config.ncbiApiKey) {
    for (const key of Object.keys(requestHeaders)) {
      if (key.toLowerCase() === "api-key") delete requestHeaders[key];
    }
    requestHeaders["api-key"] = config.ncbiApiKey;
  }
  const startedAt = performance.now();

  let res: Response;
  try {
    res = await fetch(targetUrl.toString(), {
      method: input.method,
      headers: requestHeaders,
      redirect: localC || usesNcbiDatasetsKey ? "error" : "follow",
      body: serializedBody,
      signal: AbortSignal.timeout(config.proxyTimeoutMs),
    });
  } catch (err) {
    if (err instanceof Error && (err.name === "TimeoutError" || err.name === "AbortError")) {
      throw new HttpProxyError(
        504,
        `Tempo limite (${config.proxyTimeoutMs} ms) excedido ao consultar ${targetUrl.toString()}.`
      );
    }
    const detail = err instanceof Error ? err.message : String(err);
    throw new HttpProxyError(
      502,
      `Não foi possível conectar em ${targetUrl.toString()} (${detail}). Verifique se a API alvo está em execução e acessível.`
    );
  }

  const rawText = await res.text();
  const durationMs = Math.round(performance.now() - startedAt);
  const contentType = res.headers.get("content-type") ?? "text/plain";
  const sizeBytes = Buffer.byteLength(rawText, "utf8");
  const { isJson, data } = parseResponseData(rawText, contentType);

  const responseHeaders: Record<string, string> = {};
  res.headers.forEach((value, key) => {
    responseHeaders[key] = value;
  });

  return {
    frenteId: input.frenteId,
    request: {
      method: input.method,
      resolvedUrl: targetUrl.toString(),
      headers: usesNcbiDatasetsKey ? redactApiKey(requestHeaders) : requestHeaders,
      ...(canSendBody && !localC ? { body: input.body } : {}),
    },
    response: {
      ok: res.ok,
      status: res.status,
      statusText: res.statusText,
      durationMs,
      contentType,
      sizeBytes,
      isJson,
      headers: responseHeaders,
      data,
      rawText,
    },
    fetchedAt: new Date().toISOString(),
  };
}
