package com.aegis.payments.persistence;

import com.aegis.payments.domain.Payment;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

/**
 * Production JDBC repository (Postgres). Swap the offline in-memory adapter for this.
 *
 * <p>Not wired offline: constructing is fine, but calls require a configured DataSource.
 */
public class JdbcPaymentRepository implements PaymentRepository {

  @Override
  public Payment save(Payment payment) {
    throw new UnsupportedOperationException("JDBC repository not configured offline; use InMemoryPaymentRepository");
  }

  @Override
  public Optional<Payment> findById(UUID id) {
    throw new UnsupportedOperationException("JDBC repository not configured offline; use InMemoryPaymentRepository");
  }

  @Override
  public List<Payment> findAll() {
    throw new UnsupportedOperationException("JDBC repository not configured offline; use InMemoryPaymentRepository");
  }
}