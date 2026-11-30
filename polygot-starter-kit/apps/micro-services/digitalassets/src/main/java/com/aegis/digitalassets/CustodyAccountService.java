package com.aegis.digitalassets;
import com.aegis.digitalassets.command.CreateCustodyAccount;
import com.aegis.digitalassets.domain.CustodyAccount;
import com.aegis.digitalassets.error.CustodyAccountNotFound;
import com.aegis.digitalassets.web.CustodyAccountView;
import java.util.ArrayList; import java.util.List; import java.util.Map; import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap; import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer; import org.springframework.stereotype.Service;
@Service
public class CustodyAccountService {
  private final Map<UUID, CustodyAccount> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();
  public CustodyAccountView create(CreateCustodyAccount req) {
    CustodyAccount a = new CustodyAccount(UUID.randomUUID(), req.customerId(), req.asset(), req.balance());
    store.put(a.id(), a); return CustodyAccountView.from(a);
  }
  public CustodyAccountView get(UUID id) { return CustodyAccountView.from(require(id)); }
  public List<CustodyAccountView> list() { List<CustodyAccountView> out = new ArrayList<>(store.size()); for (CustodyAccount a : store.values()) out.add(CustodyAccountView.from(a)); return out; }
  public CustodyAccountView freeze(UUID id) { return mutate(id, CustodyAccount::freeze); }
  public CustodyAccountView unfreeze(UUID id) { return mutate(id, CustodyAccount::unfreeze); }
  public CustodyAccountView close(UUID id) { return mutate(id, CustodyAccount::close); }

  private CustodyAccountView mutate(UUID id, Consumer<CustodyAccount> action) {
    ReentrantLock lock = lock(id); lock.lock();
    try { CustodyAccount a = require(id); action.accept(a); return CustodyAccountView.from(a); } finally { lock.unlock(); }
  }
  private CustodyAccount require(UUID id) { CustodyAccount a = store.get(id); if (a == null) throw new CustodyAccountNotFound(id); return a; }
  private ReentrantLock lock(UUID id) { return locks.computeIfAbsent(id, k -> new ReentrantLock()); }
}
