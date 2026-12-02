export type AegisResponse = { status: number; body: unknown };

export type AegisClient = ReturnType<typeof createAegisClient>;

function envValue(key: string): string | undefined {
  const proc = (globalThis as { process?: { env?: Record<string, string | undefined> } }).process;
  return proc?.env?.[key];
}

export function createAegisClient(baseUrl?: string) {
  const base = () => baseUrl ?? envValue('AEGIS_URL') ?? 'http://localhost:8000';

  async function call(path: string, init?: RequestInit): Promise<AegisResponse> {
    const res = await fetch(`${base()}${path}`, init);
    const body = (await res.json()) as unknown;
    return { status: res.status, body };
  }

  const post = (body: unknown): RequestInit => ({
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify(body),
  });

  return {
    getFeatures: () => call('/ai/features'),
    runFeature: (key: string, payload: unknown) => call(`/ai/${key}`, post({ payload })),
    startInvestigation: (body: unknown) => call('/investigation/start', post(body)),
    approveInvestigation: (id: string) => call(`/investigation/${id}/approve`, { method: 'POST' }),
    getInvestigation: (id: string) => call(`/investigation/${id}`),
    runEval: () => call('/investigation/eval', { method: 'POST' }),
  };
}