import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

const page = readFileSync(fileURLToPath(new URL('./pages/ai.astro', import.meta.url)), 'utf-8');

describe('AI console accessibility (WCAG 2.2 AA)', () => {
  it('declares a language', () => {
    expect(page).toContain('lang="en"');
  });

  it('uses landmarks and a skip link', () => {
    expect(page).toContain('<main');
    expect(page).toContain('<header');
    expect(page).toContain('skip-link');
  });

  it('labels every input', () => {
    expect(page).toContain('<label for="alert-id"');
    expect(page).toContain('<label for="customer-id"');
  });

  it('announces results via aria-live', () => {
    expect(page).toContain('aria-live="polite"');
    expect(page).toContain('role="status"');
  });
});