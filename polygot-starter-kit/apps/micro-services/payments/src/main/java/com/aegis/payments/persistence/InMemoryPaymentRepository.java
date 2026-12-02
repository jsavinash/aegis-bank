package com.aegis.payments.persistence;

import com.aegis.payments.domain.Payment;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.stereotype.Repository;

/** Offline repository: stores aggregates in memory. */
@Repository
public class InMemoryPaymentRepository implements PaymentRepository {

  private final Map<UUID, Payment> store = new ConcurrentHashMap<>();

  @Override
  public Payment save(Payment payment) {
    store.put(payment.id(), payment);
    return payment;
  }

  @Override
  public Optional<Payment> findById(UUID id) {
    return Optional.ofNullable(store.get(id));
  }

  @Override
  public List<Payment> findAll() {
    return new ArrayList<>(store.values());
  }
}