import { config } from "../config";
import type { AttachedEndpoint, FrenteDefinition } from "../types";
import { createFrenteRouter } from "./createFrenteRouter";

/**
 * Endpoints anexados futuramente à Frente B.
 * Adicione aqui os contratos e rotas quando conectar APIs desta frente.
 */
const attachedEndpoints: AttachedEndpoint[] = [];

export const frenteBDefinition: FrenteDefinition = {
  id: "frente_b",
  code: "FRENTE B",
  name: "Frente B — Ingredientes e Formulações",
  domainTitle: "Composição nutricional, ingredientes funcionais, aditivos e restrições",
  description:
    "Frente dedicada à composição nutricional, ingredientes funcionais, aditivos INS, funções tecnológicas, formulações e restrições alimentares.",
  accentColor: "#3b82f6",
  plannedDomains: ["Ingredientes", "Formulações", "Aditivos e funções", "Restrições"],
  defaultBaseUrl: config.frenteUrls.frente_b,
  endpoints: attachedEndpoints,
};

export const frenteBRouter = createFrenteRouter(frenteBDefinition);
