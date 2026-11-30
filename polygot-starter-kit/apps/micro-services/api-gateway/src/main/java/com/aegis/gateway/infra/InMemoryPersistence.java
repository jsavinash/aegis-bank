package com.aegis.gateway.infra;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;

/** In-memory {@link Persistence} — a 1:1 drop-in for Postgres/JPA in dev/test. */
public final class InMemoryPersistence<T> implements Persistence<T> {

  private final Map<String, T> store = new ConcurrentHashMap<>();

  @Override
  public Optional<T> findById(String id) {
    return Optional.ofNullable(store.get(id));
  }

  @Override
  public void save(String id, T value) {
    store.put(id, value);
  }

  @Override
  public void delete(String id) {
    store.remove(id);
  }

  @Override
  public Iterable<T> findAll() {
    return new ArrayList<>(store.values());
  }
}