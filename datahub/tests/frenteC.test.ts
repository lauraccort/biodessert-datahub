import assert from "node:assert/strict";
import { once } from "node:events";
import { test } from "node:test";
import express from "express";
import { config } from "../src/config";
import { frenteCDefinition, frenteCRouter } from "../src/frentes/frenteC";
import { hubRouter } from "../src/routes/hub";
import { executeProxyRequest } from "../src/services/httpProxy";
import { ProxyRequestSchema } from "../src/types";

const endpoints = frenteCDefinition.endpoints;

test("catálogo da Frente C e pesquisa AI4Dairy", () => {
  assert.equal(endpoints.length, 115);
  assert.equal(new Set(endpoints.map((e) => e.id)).size, endpoints.length);
  assert.equal(endpoints.filter((e) => e.path.startsWith("/pesquisa/api/")).length, 5);
  assert.deepEqual(endpoints.filter((e) => e.method === "POST").map((e) => e.path), ["/avaliacoes"]);
  assert.ok(endpoints.every((e) => e.frenteId === "frente_c"));
});

test("rejeita outros destinos, rotas e métodos antes do envio", async () => {
  for (const url of ["https://example.org/preferencias", "/static/index.html", "/pof/:indicador"]) {
    await assert.rejects(executeProxyRequest(ProxyRequestSchema.parse({ frenteId: "frente_c", url })),
      /Destino fora|ausente do catálogo/);
  }
  await assert.rejects(executeProxyRequest(ProxyRequestSchema.parse({
    frenteId: "frente_c", method: "GET", url: "/avaliacoes",
  })), /ausente do catálogo/);
});

test("DataHub → FastAPI local com os dois contratos OpenAPI", {
  skip: process.env.TESTAR_FRENTE_C !== "1",
}, async (t) => {
  const app = express();
  app.use(express.json());
  app.use("/api", hubRouter);
  app.use("/api/frentes/frente-c", frenteCRouter);
  const server = app.listen(0, "127.0.0.1");
  t.after(() => server.close());
  await once(server, "listening");
  const address = server.address();
  assert.ok(address && typeof address !== "string");
  const hub = "http://127.0.0.1:" + address.port + "/api";
  const base = config.frenteUrls.frente_c.replace(/\/$/, "");
  const post = (route: string, body: object, origin = "http://127.0.0.1:" + address.port) =>
    fetch(hub + route, {
      method: "POST", headers: { "Content-Type": "application/json", Origin: origin },
      body: JSON.stringify({ frenteId: "frente_c", ...body }),
    });
  const registered = await (await fetch(hub + "/frentes/frente-c/endpoints")).json();
  assert.equal(registered.count, endpoints.length);
  const expected = [];
  for (const prefix of ["", "/pesquisa"]) {
    const schema = await (await fetch(base + prefix + "/openapi.json")).json();
    for (const [path, ops] of Object.entries(schema.paths)) {
      for (const method of Object.keys(ops as object)) {
        expected.push(method.toUpperCase() + " " + prefix + path.replace(/\{(\w+)\}/g, ":$1"));
      }
    }
  }
  assert.deepEqual(endpoints.map((e) => e.method + " " + e.path).sort(), expected.sort());
  const params: Record<string, string> = {
    indicador: "categorias", tema: "sensorial.sabor", id_ficha: "API_amazon:aceitacao",
    id_fonte: "API_freire", id_registro: "API_kowalska", secao: "aceitacao",
  };
  let catalogo: any[] = [];
  for (const ep of endpoints) {
    const url = base + ep.path.replace(/:(\w+)/g, (_, key) => encodeURIComponent(params[key]));
    const queryParams = Object.fromEntries((ep.params ?? [])
      .filter((p) => p.location === "query").map((p) => [p.name, ""]));
    const res = await post("/proxy/request", { url, method: ep.method, queryParams, body: ep.sampleBody });
    const data = await res.json();
    assert.equal(res.status, 200, ep.path + " " + (data.error ?? ""));
    assert.equal(data.response.status, 200, ep.path);
    assert.equal(res.headers.get("cache-control"), "no-store");
    assert.equal(data.request.body, undefined);

    const original = await fetch(url, {
      method: ep.method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(ep.sampleBody),
    });
    assert.equal(original.status, data.response.status, ep.path);
    assert.equal(original.headers.get("content-type"), data.response.contentType);
    if (ep.method === "POST") {
      const a = await original.json();
      const b = data.response.data;
      assert.ok(a.consultado_em && b.consultado_em);
      delete a.consultado_em;
      delete b.consultado_em;
      assert.deepEqual(b, a);
    } else {
      const texto = await original.text();
      assert.ok(texto === data.response.rawText, ep.path + " diverge do FastAPI");
      if (data.response.isJson) assert.deepEqual(data.response.data, JSON.parse(texto), ep.path);
    }
    if (ep.path === "/dicionario") {
      const { resumo, variaveis } = data.response.data;
      catalogo = variaveis;
      const { solid, avila, ai4dairy, ...anteriores } = resumo.por_base;
      assert.deepEqual(anteriores, { pof: 67, freire: 188, kowalska: 106, fcq: 168, amazon: 331 });
      // A distribuição substitui registros individuais SOLID por médias protegidas.
      assert.ok([90, 104].includes(solid));
      assert.equal(avila, 132);
      assert.equal(ai4dairy, 309);
      assert.equal(catalogo.length, 860 + solid + avila + ai4dairy);
      assert.equal(resumo.campos, catalogo.length);
      const chaves = catalogo.map(v => JSON.stringify([v.base, v.tabela, v.nome_tecnico]));
      assert.equal(new Set(chaves).size, chaves.length);
    }
  }
  for (const fonte of ["solid", "avila", "ai4dairy"]) {
    const res = await post("/proxy/request", { url: "/dicionario", queryParams: { base: fonte } });
    const { response } = await res.json();
    assert.equal(response.status, 200);
    assert.deepEqual(response.data.variaveis, catalogo.filter(v => v.base === fonte));
  }
  const blocked = await post("/proxy/request", { url: "/fontes" }, "https://example.org");
  assert.equal(blocked.status, 403);
  const invalid = await post("/proxy/request", { url: "/avaliacoes", method: "POST", body: {} });
  assert.equal((await invalid.json()).response.status, 422);
  const reading = await post("/ai/read", { url: "/preferencias", status: 200, data: { exemplo: 1 } });
  assert.equal((await reading.json()).mode, "local_inspector");
});
