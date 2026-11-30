package com.aegis.openbanking;

import com.aegis.openbanking.command.GrantConsent;
import com.aegis.openbanking.domain.Consent;
import com.aegis.openbanking.error.ConsentNotFound;
import com.aegis.openbanking.web.ConsentView;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer;
import org.springframework.stereotype.Service;

/** Open-banking consent service. Per-consent lock serializes lifecycle transitions. */
@Service
public class ConsentService {

  private final Map<UUID, Consent> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();

  public ConsentView grant(GrantConsent req) {
    Consent c = new Consent(UUID.randomUUID(), req.customerId(), req.resource(), req.expiresAt());
    store.put(c.id(), c);
    return ConsentView.from(c);
  }

  public ConsentView get(UUID id) {
    return ConsentView.from(require(id));
  }

  public List<ConsentView> list() {
    List<ConsentView> out = new ArrayList<>(store.size());
    for (Consent c : store.values()) {
      out.add(ConsentView.from(c));
    }
    return out;
  }

  public ConsentView activate(UUID id) {
    return mutate(id, Consent::activate);
  }

  public ConsentView revoke(UUID id) {
    return mutate(id, Consent::revoke);
  }

  public ConsentView expire(UUID id) {
    return mutate(id, Consent::expire);
  }

  private ConsentView mutate(UUID id, Consumer<Consent> action) {
    ReentrantLock lock = lock(id);
    lock.lock();
    try {
      Consent c = require(id);
      action.accept(c);
      return ConsentView.from(c);
    } finally {
      lock.unlock();
    }
  }

  private Consent require(UUID id) {
    Consent c = store.get(id);
    if (c == null) {
      throw new ConsentNotFound(id);
    }
    return c;
  }

  private ReentrantLock lock(UUID id) {
    return locks.computeIfAbsent(id, k -> new ReentrantLock());
  }
}