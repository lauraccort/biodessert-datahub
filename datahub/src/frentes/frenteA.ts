import { config } from "../config";
import type { AttachedEndpoint, FrenteDefinition } from "../types";
import { catalogoNcbi } from "./catalogoNcbi";
import { createFrenteRouter } from "./createFrenteRouter";

/**
 * Endpoints anexados à Frente A (Microbiologia, Probióticos e Meios de Cultivo).
 */
const attachedEndpoints: AttachedEndpoint[] = [
  {
    id: "probiomindb_portal",
    frenteId: "frente_a",
    name: "ProbioMinDB / ProbioMinServer",
    method: "GET",
    path: "https://probiomindb.imst.nsysu.edu.tw",
    group: "ProbioMinDB",
    description:
      "Plataforma bioinformática (NSYSU) para análise genômica de segurança e potencial funcional de cepas probióticas (retorna página web HTML).",
  },
  {
    id: "mediadive_stats",
    frenteId: "frente_a",
    name: "MediaDive — Estatísticas da Base",
    method: "GET",
    path: "https://mediadive.dsmz.de/rest/stats",
    group: "MediaDive (DSMZ)",
    description: "Retorna quantitativos gerais de meios de cultivo, soluções, ingredientes e cepas no MediaDive.",
  },
  {
    id: "mediadive_media",
    frenteId: "frente_a",
    name: "MediaDive — Listar Meios",
    method: "GET",
    path: "https://mediadive.dsmz.de/rest/media",
    group: "MediaDive (DSMZ)",
    description: "Lista todos os meios de cultivo cadastrados no MediaDive.",
  },
  {
    id: "mediadive_medium_by_id",
    frenteId: "frente_a",
    name: "MediaDive — Meio por ID",
    method: "GET",
    path: "https://mediadive.dsmz.de/rest/medium/:id",
    group: "MediaDive (DSMZ)",
    description: "Retorna receita e soluções de um meio de cultivo específico.",
    params: [
      {
        name: "id",
        location: "path",
        required: true,
        description: "ID do meio de cultivo (consulte /rest/media)",
      },
    ],
  },
  {
    id: "mediadive_medium_composition",
    frenteId: "frente_a",
    name: "MediaDive — Composição do Meio",
    method: "GET",
    path: "https://mediadive.dsmz.de/rest/medium-composition/:id",
    group: "MediaDive (DSMZ)",
    description: "Retorna a composição detalhada de ingredientes/moléculas de um meio.",
    params: [
      {
        name: "id",
        location: "path",
        required: true,
        description: "ID do meio de cultivo (consulte /rest/media)",
      },
    ],
  },
  {
    id: "mediadive_medium_strains",
    frenteId: "frente_a",
    name: "MediaDive — Cepas do Meio",
    method: "GET",
    path: "https://mediadive.dsmz.de/rest/medium-strains/:id",
    group: "MediaDive (DSMZ)",
    description: "Lista as cepas associadas a um meio de cultivo específico.",
    params: [
      {
        name: "id",
        location: "path",
        required: true,
        description: "ID do meio de cultivo (consulte /rest/media)",
      },
    ],
  },
  {
    id: "mediadive_solutions",
    frenteId: "frente_a",
    name: "MediaDive — Listar Soluções",
    method: "GET",
    path: "https://mediadive.dsmz.de/rest/solutions",
    group: "MediaDive (DSMZ)",
    description: "Lista todas as soluções químicas/estoque registradas no MediaDive.",
  },
  {
    id: "mediadive_solution_by_id",
    frenteId: "frente_a",
    name: "MediaDive — Solução por ID",
    method: "GET",
    path: "https://mediadive.dsmz.de/rest/solution/:id",
    group: "MediaDive (DSMZ)",
    description: "Retorna detalhes, quantidades e componentes de uma solução específica.",
    params: [
      {
        name: "id",
        location: "path",
        required: true,
        description: "ID da solução (consulte /rest/solutions)",
      },
    ],
  },
  {
    id: "mediadive_ingredients",
    frenteId: "frente_a",
    name: "MediaDive — Listar Ingredientes",
    method: "GET",
    path: "https://mediadive.dsmz.de/rest/ingredients",
    group: "MediaDive (DSMZ)",
    description: "Lista todos os ingredientes químicos e componentes de meios no MediaDive.",
  },
  {
    id: "mediadive_ingredient_by_id",
    frenteId: "frente_a",
    name: "MediaDive — Ingrediente por ID",
    method: "GET",
    path: "https://mediadive.dsmz.de/rest/ingredient/:id",
    group: "MediaDive (DSMZ)",
    description: "Retorna propriedades e sinônimos de um ingrediente específico do MediaDive.",
    params: [
      {
        name: "id",
        location: "path",
        required: true,
        description: "ID do ingrediente (consulte /rest/ingredients)",
      },
    ],
  },
  {
    id: "mediadive_strain",
    frenteId: "frente_a",
    name: "MediaDive — Cepa por Tipo e Identificador",
    method: "GET",
    path: "https://mediadive.dsmz.de/rest/strain/:type/:identifier",
    group: "MediaDive (DSMZ)",
    description: "Consulta dados de cultivo e meios associados a uma cepa específica.",
    params: [
      {
        name: "type",
        location: "path",
        required: true,
        description: "Tipo/sigla da coleção (ex.: dsm)",
        example: "dsm",
      },
      {
        name: "identifier",
        location: "path",
        required: true,
        description: "Número/identificador da cepa (ex.: 1030)",
        example: "1030",
      },
    ],
  },
  ...catalogoNcbi.map((endpoint) => ({ ...endpoint, frenteId: "frente_a" as const })),
];

export const frenteADefinition: FrenteDefinition = {
  id: "frente_a",
  code: "FRENTE A",
  name: "Frente A — Microbiologia e Probióticos",
  domainTitle: "Cepas probióticas, meios de cultivo, soluções e segurança genômica",
  description:
    "Frente dedicada a dados microbiológicos de cepas probióticas, meios de cultivo, soluções, ingredientes de cultivo e avaliação genômica.",
  accentColor: "#10b981",
  plannedDomains: [
    "Cepas probióticas",
    "Meios de cultivo (MediaDive)",
    "Soluções e ingredientes",
    "ProbioMinDB",
    "Genomas, genes e taxonomia (NCBI Datasets v2)",
  ],
  defaultBaseUrl: config.frenteUrls.frente_a,
  endpoints: attachedEndpoints,
};

export const frenteARouter = createFrenteRouter(frenteADefinition);
