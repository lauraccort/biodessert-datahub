import { config } from "../config";
import type { AttachedEndpoint, FrenteDefinition } from "../types";
import { createFrenteRouter } from "./createFrenteRouter";

/**
 * Endpoints anexados futuramente à Frente C.
 * Adicione aqui os contratos e rotas quando conectar APIs desta frente.
 */
const attachedEndpoints: AttachedEndpoint[] = [];

export const frenteCDefinition: FrenteDefinition = {
  id: "frente_c",
  code: "FRENTE C",
  name: "Frente C — Consumo e Mercado",
  domainTitle: "Preferências, aceitação sensorial, comportamento alimentar e mercado",
  description:
    "Frente dedicada a dados de consumidores, aceitação sensorial, comportamento alimentar, produtos de mercado, aquisições e fontes científicas.",
  accentColor: "#a855f7",
  plannedDomains: [
    "Preferências de consumidores",
    "Aceitação sensorial",
    "Mercado e aquisições",
    "Fontes científicas",
  ],
  defaultBaseUrl: config.frenteUrls.frente_c,
  endpoints: attachedEndpoints,
};

export const frenteCRouter = createFrenteRouter(frenteCDefinition);
