package com.aegis.gateway.infra;

import java.util.Optional;

/**
 * Persistence abstraction. Production: Postgres/JPA per aggregate; dev/test: in-memory. Services
 * depend on this interface so the storage backend is a deployment decision, not a code change.
 */
public interface Persistence<T> {

  Optional<T> findById(String id);

  void save(String id, T value);

  void delete(String id);

  Iterable<T> findAll();
}