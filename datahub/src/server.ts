import path from "path";
import cors from "cors";
import express from "express";
import { config } from "./config";
import { listRegisteredFrentes } from "./frentes/registry";
import { hubRouter } from "./routes/hub";

const app = express();

app.use(cors());
app.use(express.json({ limit: "10mb" }));

// Static Web UI
const publicDir = path.resolve(__dirname, "..", "public");
app.use(express.static(publicDir));

// Central workbench endpoints (health, frentes registry, HTTP proxy, single-request AI reader)
app.use("/api", hubRouter);

// Modular Frente routers (ready for future API endpoint attachment)
for (const frente of listRegisteredFrentes()) {
  app.use(`/api/frentes/${frente.routeSegment}`, frente.router);
}

app.listen(config.port, () => {
  console.log(`BioDessert DataHub running at http://localhost:${config.port}`);
  console.log(
    `AI Reader: ${
      config.geminiApiKey
        ? `Gemini configured (${config.geminiModel})`
        : "Local structural inspector (set GEMINI_API_KEY in .env to enable Gemini reading)"
    }`
  );
});
