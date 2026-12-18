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
  const targetUrl = buildTargetUrl(input.url, input.queryParams);
  const canSendBody = input.method !== "GET" && input.body !== undefined;
  const serializedBody = canSendBody
    ? typeof input.body === "string"
      ? input.body
      : JSON.stringify(input.body)
    : undefined;

  const requestHeaders = buildRequestHeaders(input.headers, canSendBody);
  const startedAt = performance.now();

  let res: Response;
  try {
    res = await fetch(targetUrl.toString(), {
      method: input.method,
      headers: requestHeaders,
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
      headers: requestHeaders,
      ...(canSendBody ? { body: input.body } : {}),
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
