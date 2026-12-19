import type { AttachedEndpoint } from "../types";

const baseUrl = "https://api.ncbi.nlm.nih.gov/datasets/v2";

export const catalogoNcbi: Omit<AttachedEndpoint, "frenteId">[] = [
  {
    id: "ncbi_datasets_version",
    name: "Versão da API Datasets",
    method: "GET",
    path: `${baseUrl}/version`,
    group: "NCBI Datasets v2",
    description: "Retorna a versão atual dos serviços NCBI Datasets.",
  },
  {
    id: "ncbi_genome_taxon_report",
    name: "Relatório de genomas por táxon",
    method: "GET",
    path: `${baseUrl}/genome/taxon/:taxons/dataset_report`,
    group: "NCBI Datasets v2 — Genomas",
    description:
      "Relatório de assemblies e metadados genômicos por taxon ID ou nome. Use page_size e page_token para paginar.",
    params: [
      { name: "taxons", location: "path", required: true, description: "Taxon ID ou nome científico", example: "562" },
      { name: "filters.reference_only", location: "query", description: "Limita a assemblies de referência: true ou false." },
      { name: "filters.has_annotation", location: "query", description: "Limita a assemblies anotados: true ou false." },
      { name: "page_size", location: "query", description: "Quantidade de registros por página (máximo 1000).", example: "20" },
      { name: "page_token", location: "query", description: "Token recebido na página anterior." },
    ],
  },
  {
    id: "ncbi_genome_accession_report",
    name: "Relatório de assembly por accession",
    method: "GET",
    path: `${baseUrl}/genome/accession/:accessions/dataset_report`,
    group: "NCBI Datasets v2 — Genomas",
    description: "Metadados e estatísticas de assemblies por accession GenBank ou RefSeq.",
    params: [
      { name: "accessions", location: "path", required: true, description: "Uma ou mais accessions de assembly", example: "GCF_000005845.2" },
      { name: "page_size", location: "query", description: "Quantidade máxima de registros por página.", example: "20" },
    ],
  },
  {
    id: "ncbi_genome_accession_download_summary",
    name: "Prévia do pacote de genome",
    method: "GET",
    path: `${baseUrl}/genome/accession/:accessions/download_summary`,
    group: "NCBI Datasets v2 — Genomas",
    description: "Resumo JSON com contagens e tamanhos antes de baixar um pacote de dados genômicos.",
    params: [
      { name: "accessions", location: "path", required: true, description: "Uma ou mais accessions de assembly", example: "GCF_000005845.2" },
    ],
  },
  {
    id: "ncbi_gene_accession_report",
    name: "Relatório de genes por accession",
    method: "GET",
    path: `${baseUrl}/gene/accession/:accessions/dataset_report`,
    group: "NCBI Datasets v2 — Genes",
    description: "Relatório de genes e metadados associados a accessions RefSeq de nucleotídeos ou proteínas.",
    params: [
      { name: "accessions", location: "path", required: true, description: "Accession RefSeq de nucleotide ou proteína", example: "NM_021803.84" },
    ],
  },
  {
    id: "ncbi_taxonomy_report",
    name: "Relatório de taxonomia",
    method: "GET",
    path: `${baseUrl}/taxonomy/taxon/:taxons/dataset_report`,
    group: "NCBI Datasets v2 — Taxonomia",
    description: "Dados taxonômicos, nomes, classificação e relações de um ou mais taxa.",
    params: [
      { name: "taxons", location: "path", required: true, description: "Taxon ID ou nome científico/comum", example: "562" },
    ],
  },
  {
    id: "ncbi_biosample_accession_report",
    name: "Relatório de BioSample por accession",
    method: "GET",
    path: `${baseUrl}/biosample/accession/:accessions/biosample_report`,
    group: "NCBI Datasets v2 — BioSample",
    description: "Metadados de amostras biológicas, atributos, organismo, projeto e status.",
    params: [
      { name: "accessions", location: "path", required: true, description: "Uma ou mais accessions BioSample", example: "SAMN02604091" },
    ],
  },
  {
    id: "ncbi_virus_accession_report",
    name: "Relatório de genoma viral por accession",
    method: "GET",
    path: `${baseUrl}/virus/accession/:accessions/dataset_report`,
    group: "NCBI Datasets v2 — Vírus",
    description: "Metadados de genomas virais, hospedeiro, isolamento e sequências associadas.",
    params: [
      { name: "accessions", location: "path", required: true, description: "Accession de genoma viral", example: "NC_045512.2" },
    ],
  },
  {
    id: "ncbi_virus_annotation_report",
    name: "Relatório de anotação viral por accession",
    method: "GET",
    path: `${baseUrl}/virus/accession/:accessions/annotation_report`,
    group: "NCBI Datasets v2 — Vírus",
    description: "Anotações de genes e proteínas de uma ou mais accessions virais.",
    params: [
      { name: "accessions", location: "path", required: true, description: "Accession de genoma viral", example: "NC_045512.2" },
    ],
  },
  {
    id: "ncbi_organelle_taxon_report",
    name: "Relatório de organelas por táxon",
    method: "GET",
    path: `${baseUrl}/organelle/taxon/:taxons/dataset_report`,
    group: "NCBI Datasets v2 — Organelas",
    description: "Metadados de genomas de organelas RefSeq associados a um taxon.",
    params: [
      { name: "taxons", location: "path", required: true, description: "Taxon ID ou nome", example: "9606" },
      { name: "page_size", location: "query", description: "Quantidade de registros por página.", example: "20" },
    ],
  },
  {
    id: "ncbi_organelle_accession_report",
    name: "Relatório de organela por accession",
    method: "GET",
    path: `${baseUrl}/organelle/accessions/:accessions/dataset_report`,
    group: "NCBI Datasets v2 — Organelas",
    description: "Metadados de genomas de organelas RefSeq por accession de nucleotídeo.",
    params: [
      { name: "accessions", location: "path", required: true, description: "Accession de nucleotídeo", example: "NC_012920.1" },
    ],
  },
];
