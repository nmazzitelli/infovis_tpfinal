import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";

const projectDirectory = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "..",
);
const rawDirectory = path.join(projectDirectory, "data", "raw");
const outputDirectory = path.join(projectDirectory, "data", "processed");

const countryNames = {
  ARG: "Argentina",
  BOL: "Bolivia",
  BRA: "Brasil",
  CHL: "Chile",
  COL: "Colombia",
  MEX: "México",
  PRY: "Paraguay",
  PER: "Perú",
  URY: "Uruguay",
};

const readData = async (file) =>
  JSON.parse(await fs.readFile(path.join(rawDirectory, file), "utf8")).value;

const csvCell = (value) => {
  const text = String(value ?? "");
  return /[",\n\r]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
};

const writeCsv = async (file, columns, rows) => {
  const lines = [columns.join(",")];
  for (const row of rows) {
    lines.push(columns.map((column) => csvCell(row[column])).join(","));
  }
  await fs.writeFile(path.join(outputDirectory, file), `${lines.join("\n")}\n`);
  console.log(`${file}: ${rows.length} filas`);
};

const inStudyPeriod = (period) => period >= "2017" && period <= "2025-12-31";

await fs.mkdir(outputDirectory, { recursive: true });

const inflation = (await readData("inflacion_alimentos.json"))
  .filter((row) => row.REF_AREA === "ARG" && inStudyPeriod(row.TIME_PERIOD))
  .map((row) => ({
    pais: countryNames.ARG,
    codigo_pais: row.REF_AREA,
    fecha: row.TIME_PERIOD,
    inflacion_alimentos_porcentaje: row.OBS_VALUE,
  }));

await writeCsv(
  "argentina_inflacion.csv",
  ["pais", "codigo_pais", "fecha", "inflacion_alimentos_porcentaje"],
  inflation,
);

const cost = await readData("costo_dieta_saludable.json");
const argentinaCost = cost
  .filter(
    (row) =>
      row.REF_AREA === "ARG" &&
      row.UNIT_MEASURE === "XDC_PS_D" &&
      inStudyPeriod(row.TIME_PERIOD),
  )
  .map((row) => ({
    pais: countryNames.ARG,
    codigo_pais: row.REF_AREA,
    anio: row.TIME_PERIOD,
    costo_pesos_por_persona_dia: row.OBS_VALUE,
  }));

await writeCsv(
  "argentina_costo_dieta.csv",
  ["pais", "codigo_pais", "anio", "costo_pesos_por_persona_dia"],
  argentinaCost,
);

const percentage = await readData("porcentaje_sin_acceso.json");
const people = await readData("personas_sin_acceso.json");
const regionalRows = new Map();

const getRegionalRow = (row) => {
  const key = `${row.REF_AREA}|${row.TIME_PERIOD}`;
  if (!regionalRows.has(key)) {
    regionalRows.set(key, {
      pais: countryNames[row.REF_AREA],
      codigo_pais: row.REF_AREA,
      anio: row.TIME_PERIOD,
      costo_dieta_ppp_por_dia: "",
      poblacion_sin_acceso_porcentaje: "",
      poblacion_sin_acceso_millones: "",
    });
  }
  return regionalRows.get(key);
};

for (const row of cost) {
  if (row.UNIT_MEASURE === "PPP_PS_D" && inStudyPeriod(row.TIME_PERIOD)) {
    getRegionalRow(row).costo_dieta_ppp_por_dia = row.OBS_VALUE;
  }
}
for (const row of percentage) {
  if (inStudyPeriod(row.TIME_PERIOD)) {
    getRegionalRow(row).poblacion_sin_acceso_porcentaje = row.OBS_VALUE;
  }
}
for (const row of people) {
  if (inStudyPeriod(row.TIME_PERIOD)) {
    getRegionalRow(row).poblacion_sin_acceso_millones = row.OBS_VALUE;
  }
}

const regional = [...regionalRows.values()]
  .filter(
    (row) =>
      row.costo_dieta_ppp_por_dia !== "" &&
      row.poblacion_sin_acceso_porcentaje !== "" &&
      row.poblacion_sin_acceso_millones !== "",
  )
  .sort(
    (a, b) =>
      a.pais.localeCompare(b.pais, "es") || Number(a.anio) - Number(b.anio),
  );

await writeCsv(
  "latinoamerica_accesibilidad.csv",
  [
    "pais",
    "codigo_pais",
    "anio",
    "costo_dieta_ppp_por_dia",
    "poblacion_sin_acceso_porcentaje",
    "poblacion_sin_acceso_millones",
  ],
  regional,
);
