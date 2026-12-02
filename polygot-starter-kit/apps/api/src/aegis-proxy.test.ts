import { createServer, type Server } from 'node:http';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { createAegisClient } from './aegis-proxy';
import { createApp } from './index';

let server: Server;
let baseUrl: string;

beforeAll(async () => {
  server = createServer((req, res) => {
    res.setHeader('content-type', 'application/json');
    const url = req.url ?? '';
    if (url === '/ai/features') return res.end(JSON.stringify({ features: [{ key: 'aml_investigation' }] }));
    if (url === '/investigation/start') {
      res.statusCode = 201;
      return res.end(JSON.stringify({ status: 'pending_review' }));
    }
    if (url.endsWith('/approve')) return res.end(JSON.stringify({ status: 'filed' }));
    if (url.startsWith('/investigation/')) return res.end(JSON.stringify({ status: 'pending_review' }));
    res.statusCode = 404;
    res.end(JSON.stringify({ error: { code: 404 } }));
  });
  await new Promise<void>(resolve => server.listen(0, '127.0.0.1', resolve));
  const addr = server.address();
  const port = typeof addr === 'object' && addr ? addr.port : 0;
  baseUrl = `http://127.0.0.1:${port}`;
  process.env.AEGIS_URL = baseUrl;
});

afterAll(async () => {
  await new Promise<void>(resolve => server.close(() => resolve()));
});

describe('Aegis proxy client', () => {
  it('fetches features', async () => {
    const client = createAegisClient(baseUrl);
    const r = await client.getFeatures();
    expect(r.status).toBe(200);
    expect((r.body as { features: unknown[] }).features).toHaveLength(1);
  });

  it('starts and approves an investigation', async () => {
    const client = createAegisClient(baseUrl);
    const start = await client.startInvestigation({ alert_id: 'a1', customer_id: 'c1' });
    expect(start.status).toBe(201);
    const approve = await client.approveInvestigation('a1');
    expect((approve.body as { status: string }).status).toBe('filed');
  });
});

describe('BFF AI routes', () => {
  it('proxies /ai/features', async () => {
    const res = await createApp().request('/ai/features');
    expect(res.status).toBe(200);
  });

  it('requires step-up before approval', async () => {
    const app = createApp();
    const without = await app.request('/investigation/a1/approve', { method: 'POST' });
    expect(without.status).toBe(428);
    const withStepUp = await app.request('/investigation/a1/approve', {
      method: 'POST',
      headers: { 'x-step-up': 'true' },
    });
    expect(withStepUp.status).toBe(200);
  });
});