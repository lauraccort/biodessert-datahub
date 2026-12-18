import type { Router } from "express";
import type { FrenteDefinition, FrenteId } from "../types";
import { frenteADefinition, frenteARouter } from "./frenteA";
import { frenteBDefinition, frenteBRouter } from "./frenteB";
import { frenteCDefinition, frenteCRouter } from "./frenteC";

export interface RegisteredFrente {
  definition: FrenteDefinition;
  routeSegment: string;
  router: Router;
}

const FRENTE_REGISTRY: Record<FrenteId, RegisteredFrente> = {
  frente_a: {
    definition: frenteADefinition,
    routeSegment: "frente-a",
    router: frenteARouter,
  },
  frente_b: {
    definition: frenteBDefinition,
    routeSegment: "frente-b",
    router: frenteBRouter,
  },
  frente_c: {
    definition: frenteCDefinition,
    routeSegment: "frente-c",
    router: frenteCRouter,
  },
};

export function listFrentes(): FrenteDefinition[] {
  return Object.values(FRENTE_REGISTRY).map((entry) => entry.definition);
}

export function listRegisteredFrentes(): RegisteredFrente[] {
  return Object.values(FRENTE_REGISTRY);
}

export function getFrenteDefinition(id: FrenteId): FrenteDefinition {
  return FRENTE_REGISTRY[id].definition;
}
