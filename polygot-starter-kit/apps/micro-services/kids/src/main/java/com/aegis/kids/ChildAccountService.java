package com.aegis.kids;

import com.aegis.kids.command.OpenChildAccount;
import com.aegis.kids.domain.ChildAccount;
import com.aegis.kids.error.ChildAccountNotFound;
import com.aegis.kids.web.ChildAccountView;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer;
import org.springframework.stereotype.Service;

/** Child-account service. Per-account lock serializes freeze/unfreeze. */
@Service
public class ChildAccountService {

  private final Map<UUID, ChildAccount> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();

  public ChildAccountView open(OpenChildAccount req) {
    ChildAccount a = new ChildAccount(UUID.randomUUID(), req.parentId(), req.name());
    store.put(a.id(), a);
    return ChildAccountView.from(a);
  }

  public ChildAccountView get(UUID id) {
    return ChildAccountView.from(require(id));
  }

  public List<ChildAccountView> list() {
    List<ChildAccountView> out = new ArrayList<>(store.size());
    for (ChildAccount a : store.values()) out.add(ChildAccountView.from(a));
    return out;
  }

  public ChildAccountView freeze(UUID id) {
    return mutate(id, ChildAccount::freeze);
  }

  public ChildAccountView unfreeze(UUID id) {
    return mutate(id, ChildAccount::unfreeze);
  }

  private ChildAccountView mutate(UUID id, Consumer<ChildAccount> action) {
    ReentrantLock lock = lock(id);
    lock.lock();
    try {
      ChildAccount a = require(id);
      action.accept(a);
      return ChildAccountView.from(a);
    } finally {
      lock.unlock();
    }
  }

  private ChildAccount require(UUID id) {
    ChildAccount a = store.get(id);
    if (a == null) throw new ChildAccountNotFound(id);
    return a;
  }

  private ReentrantLock lock(UUID id) {
    return locks.computeIfAbsent(id, k -> new ReentrantLock());
  }
}