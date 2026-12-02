import {
  boolean,
  index,
  jsonb,
  numeric,
  pgEnum,
  pgTable,
  text,
  timestamp,
  uuid,
} from 'drizzle-orm/pg-core';

export const riskLevel = pgEnum('risk_level', ['low', 'medium', 'high', 'critical']);
export const caseStatus = pgEnum('case_status', [
  'open',
  'investigating',
  'pending_review',
  'filed',
  'closed',
  'dismissed',
]);
export const alertStatus = pgEnum('alert_status', ['open', 'confirmed', 'dismissed']);
export const kycStatus = pgEnum('kyc_status', ['pending', 'in_review', 'verified', 'rejected']);
export const txnDirection = pgEnum('txn_direction', ['debit', 'credit']);

const created = timestamp('created_at', { withTimezone: true }).defaultNow().notNull();
const updated = timestamp('updated_at', { withTimezone: true }).defaultNow().notNull();

export const customers = pgTable('customers', {
  id: uuid('id').primaryKey().defaultRandom(),
  legalName: text('legal_name').notNull(),
  riskRating: riskLevel('risk_rating').default('low').notNull(),
  kycStatus: kycStatus('kyc_status').default('pending').notNull(),
  createdAt: created,
});

export const accounts = pgTable(
  'accounts',
  {
    id: uuid('id').primaryKey().defaultRandom(),
    customerId: uuid('customer_id')
      .notNull()
      .references(() => customers.id),
    balance: numeric('balance', { precision: 18, scale: 2 }).default('0').notNull(),
    currency: text('currency').default('USD').notNull(),
    createdAt: created,
  },
  (t) => [index('accounts_customer_idx').on(t.customerId)],
);

export const transactions = pgTable(
  'transactions',
  {
    id: uuid('id').primaryKey().defaultRandom(),
    accountId: uuid('account_id')
      .notNull()
      .references(() => accounts.id),
    amount: numeric('amount', { precision: 18, scale: 2 }).notNull(),
    direction: txnDirection('direction').default('debit').notNull(),
    category: text('category'),
    occurredAt: timestamp('occurred_at', { withTimezone: true }).defaultNow().notNull(),
  },
  (t) => [index('transactions_account_idx').on(t.accountId)],
);

export const alerts = pgTable(
  'alerts',
  {
    id: uuid('id').primaryKey().defaultRandom(),
    customerId: uuid('customer_id')
      .notNull()
      .references(() => customers.id),
    kind: text('kind').notNull(),
    riskScore: numeric('risk_score', { precision: 4, scale: 3 }),
    status: alertStatus('status').default('open').notNull(),
    createdAt: created,
  },
  (t) => [index('alerts_status_idx').on(t.status)],
);

export const cases = pgTable(
  'cases',
  {
    id: uuid('id').primaryKey().defaultRandom(),
    alertId: uuid('alert_id')
      .notNull()
      .references(() => alerts.id),
    status: caseStatus('status').default('open').notNull(),
    riskScore: numeric('risk_score', { precision: 4, scale: 3 }),
    narrative: text('narrative').default('').notNull(),
    createdAt: created,
    updatedAt: updated,
  },
  (t) => [index('cases_status_idx').on(t.status)],
);

export const caseEvents = pgTable(
  'case_events',
  {
    id: uuid('id').primaryKey().defaultRandom(),
    caseId: uuid('case_id')
      .notNull()
      .references(() => cases.id),
    fromStatus: caseStatus('from_status'),
    toStatus: caseStatus('to_status').notNull(),
    actor: text('actor').notNull(),
    createdAt: created,
  },
  (t) => [index('case_events_case_idx').on(t.caseId)],
);

export const auditEvents = pgTable(
  'audit_events',
  {
    id: uuid('id').primaryKey().defaultRandom(),
    actor: text('actor').notNull(),
    action: text('action').notNull(),
    resource: text('resource').notNull(),
    metadata: jsonb('metadata').default({}).notNull(),
    createdAt: created,
  },
  (t) => [index('audit_events_resource_idx').on(t.resource)],
);

export const obligations = pgTable('obligations', {
  id: uuid('id').primaryKey().defaultRandom(),
  text: text('text').notNull(),
  inForceFrom: timestamp('in_force_from', { withTimezone: true }).notNull(),
  supersededOn: timestamp('superseded_on', { withTimezone: true }),
});

export const controls = pgTable(
  'controls',
  {
    id: uuid('id').primaryKey().defaultRandom(),
    obligationId: uuid('obligation_id')
      .notNull()
      .references(() => obligations.id),
    ok: boolean('ok').default(false).notNull(),
    evidence: text('evidence').default('').notNull(),
  },
  (t) => [index('controls_obligation_idx').on(t.obligationId)],
);

export const modelRegistry = pgTable('model_registry', {
  id: uuid('id').primaryKey().defaultRandom(),
  name: text('name').notNull(),
  version: text('version').notNull(),
  metrics: jsonb('metrics').default({}).notNull(),
  createdAt: created,
});

export const featureValues = pgTable(
  'feature_values',
  {
    entity: text('entity').notNull(),
    feature: text('feature').notNull(),
    value: numeric('value', { precision: 18, scale: 6 }).notNull(),
    updatedAt: updated,
  },
  (t) => [index('feature_values_entity_idx').on(t.entity)],
);

export const evalRuns = pgTable('eval_runs', {
  id: uuid('id').primaryKey().defaultRandom(),
  suite: text('suite').notNull(),
  meanScore: numeric('mean_score', { precision: 4, scale: 3 }).notNull(),
  passed: boolean('passed').notNull(),
  createdAt: created,
});