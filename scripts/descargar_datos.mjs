import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const projectDirectory = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "..",
);
const outputDirectory = path.join(projectDirectory, "data", "raw");
const apiUrl = "https://data360api.worldbank.org/data360/data";

const countries = ["ARG", "BOL", "BRA", "CHL", "COL", "MEX", "PRY", "PER", "URY"];
const indicators = [
  { database: "FAO_CP", id: "FAO_CP_23014", file: "inflacion_alimentos.json" },
  { database: "FAO_CAHD", id: "FAO_CAHD_7004", file: "costo_dieta_saludable.json" },
  { database: "FAO_CAHD", id: "FAO_CAHD_7005", file: "porcentaje_sin_acceso.json" },
  { database: "FAO_CAHD", id: "FAO_CAHD_7006", file: "personas_sin_acceso.json" },
];

await fs.mkdir(outputDirectory, { recursive: true });

for (const indicator of indicators) {
  const observations = [];
  const requests = [];

  for (const country of countries) {
    const url = new URL(apiUrl);
    url.search = new URLSearchParams({
      DATABASE_ID: indicator.database,
      INDICATOR: indicator.id,
      REF_AREA: country,
      skip: "0",
    });

    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`${response.status} al consultar ${url}`);
    }

    const result = await response.json();
    if (
      !Array.isArray(result.value) ||
      !Number.isInteger(result.count) ||
      result.value.length !== result.count
    ) {
      throw new Error(
        `Descarga incompleta de ${indicator.id} para ${country}: ` +
        `${result.value?.length ?? 0} observaciones recibidas; count=${result.count}`,
      );
    }
    observations.push(...result.value);
    requests.push({ country, url: url.toString(), count: result.count });
  }

  observations.sort(
    (a, b) =>
      a.REF_AREA.localeCompare(b.REF_AREA) ||
      a.TIME_PERIOD.localeCompare(b.TIME_PERIOD) ||
      a.UNIT_MEASURE.localeCompare(b.UNIT_MEASURE),
  );

  const output = {
    source: "World Bank Data360",
    downloaded_at: new Date().toISOString(),
    database_id: indicator.database,
    indicator: indicator.id,
    requests,
    count: observations.length,
    value: observations,
  };

  await fs.writeFile(
    path.join(outputDirectory, indicator.file),
    `${JSON.stringify(output, null, 2)}\n`,
  );

  console.log(`${indicator.file}: ${observations.length} observaciones`);
}
