package com.aegis.payments.persistence;

import com.aegis.payments.domain.Payment;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

/** Persistence port for the payment aggregate (swap in-memory for Postgres). */
public interface PaymentRepository {

  Payment save(Payment payment);

  Optional<Payment> findById(UUID id);

  List<Payment> findAll();
}