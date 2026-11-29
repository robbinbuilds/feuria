// Loads the project's .env into the environment of this process when the key is not already there.
// The values are never printed.
import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

export function loadEnv(): void {
  if (process.env.GEMINI_API_KEY) return;
  const file = fileURLToPath(new URL('../../.env', import.meta.url));
  if (existsSync(file)) process.loadEnvFile(file);
}
