import { Router } from "express";
import type { FrenteDefinition } from "../types";

/**
 * Creates a standardized Express router for a single DataHub Frente.
 * New endpoints attached to this Frente can be registered both in its
 * definition's `endpoints` catalog and directly on the returned router.
 */
export function createFrenteRouter(definition: FrenteDefinition): Router {
  const router = Router();

  router.get("/info", (_req, res) => {
    res.json({
      id: definition.id,
      code: definition.code,
      name: definition.name,
      domainTitle: definition.domainTitle,
      description: definition.description,
      plannedDomains: definition.plannedDomains,
      defaultBaseUrl: definition.defaultBaseUrl,
      attachedCount: definition.endpoints.length,
      endpoints: definition.endpoints,
    });
  });

  router.get("/endpoints", (_req, res) => {
    res.json({
      frenteId: definition.id,
      count: definition.endpoints.length,
      endpoints: definition.endpoints,
    });
  });

  return router;
}
