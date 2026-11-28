// Descarga explícita a data/updates/<fecha>; nunca reemplaza los originales.
import { spawnSync } from 'node:child_process';
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const local = fileURLToPath(new URL('../.venv/bin/python', import.meta.url));
const python = process.env.PYTHON || (existsSync(local) ? local : 'python3');
const r = spawnSync(python, [fileURLToPath(new URL('./actualizar_datos.py', import.meta.url)), '--descargar'], {stdio:'inherit'});
if (r.error) console.error(r.error.message);
process.exit(r.status ?? 1);
