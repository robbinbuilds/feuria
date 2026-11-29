// The one place that talks to Gemini. The key is read from the environment and is never printed or logged.
// The lite model first: it answers in about 10 seconds, the larger one in about 50.
const MODELS = [process.env.GEMINI_MODEL, 'gemini-flash-lite-latest', 'gemini-flash-latest'].filter((m): m is string => !!m);

export function hasKey(): boolean {
  return !!process.env.GEMINI_API_KEY;
}

/** Asks for JSON that follows `schema`. Throws when no model answers. */
export async function askJson(system: string, user: string, schema: unknown, timeoutMs = 60000): Promise<{ json: any; model: string; ms: number }> {
  const key = process.env.GEMINI_API_KEY;
  if (!key) throw new Error('GEMINI_API_KEY is not set');
  let lastError = 'no model tried';
  for (const model of MODELS) {
    const started = Date.now();
    try {
      const res = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'x-goog-api-key': key },
        body: JSON.stringify({
          systemInstruction: { parts: [{ text: system }] },
          contents: [{ role: 'user', parts: [{ text: user }] }],
          generationConfig: { responseMimeType: 'application/json', responseSchema: schema, temperature: 0.9 },
        }),
        signal: AbortSignal.timeout(timeoutMs),
      });
      if (!res.ok) { lastError = `${model}: HTTP ${res.status} ${(await res.text()).slice(0, 300)}`; continue; }
      const body: any = await res.json();
      const text = body?.candidates?.[0]?.content?.parts?.map((p: any) => p.text ?? '').join('') ?? '';
      if (!text) { lastError = `${model}: empty answer (${body?.candidates?.[0]?.finishReason ?? 'no candidate'})`; continue; }
      return { json: JSON.parse(text), model, ms: Date.now() - started };
    } catch (err) {
      lastError = `${model}: ${(err as Error).message}`;
    }
  }
  throw new Error(lastError);
}
