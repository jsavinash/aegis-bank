package com.aegis.insurance;

import com.aegis.insurance.command.IssuePolicy;
import com.aegis.insurance.domain.Policy;
import com.aegis.insurance.error.PolicyNotFound;
import com.aegis.insurance.web.PolicyView;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer;
import org.springframework.stereotype.Service;

/** Insurance service. Per-policy lock serializes lifecycle transitions. */
@Service
public class PolicyService {

  private final Map<UUID, Policy> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();

  public PolicyView issue(IssuePolicy req) {
    Policy p = new Policy(UUID.randomUUID(), req.customerId(), req.type(), req.premium());
    store.put(p.id(), p);
    return PolicyView.from(p);
  }

  public PolicyView get(UUID id) {
    return PolicyView.from(require(id));
  }

  public List<PolicyView> list() {
    List<PolicyView> out = new ArrayList<>(store.size());
    for (Policy p : store.values()) {
      out.add(PolicyView.from(p));
    }
    return out;
  }

  public PolicyView claim(UUID id) {
    return mutate(id, Policy::claim);
  }

  public PolicyView cancel(UUID id) {
    return mutate(id, Policy::cancel);
  }

  private PolicyView mutate(UUID id, Consumer<Policy> action) {
    ReentrantLock lock = lock(id);
    lock.lock();
    try {
      Policy p = require(id);
      action.accept(p);
      return PolicyView.from(p);
    } finally {
      lock.unlock();
    }
  }

  private Policy require(UUID id) {
    Policy p = store.get(id);
    if (p == null) {
      throw new PolicyNotFound(id);
    }
    return p;
  }

  private ReentrantLock lock(UUID id) {
    return locks.computeIfAbsent(id, k -> new ReentrantLock());
  }
}