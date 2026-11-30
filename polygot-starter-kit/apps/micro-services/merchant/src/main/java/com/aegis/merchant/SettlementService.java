package com.aegis.merchant;
import com.aegis.merchant.command.CreateSettlement;
import com.aegis.merchant.domain.Settlement;
import com.aegis.merchant.error.SettlementNotFound;
import com.aegis.merchant.web.SettlementView;
import java.util.ArrayList; import java.util.List; import java.util.Map; import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap; import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer; import org.springframework.stereotype.Service;
@Service
public class SettlementService {
  private final Map<UUID, Settlement> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();
  public SettlementView create(CreateSettlement req) {
    Settlement s = new Settlement(UUID.randomUUID(), req.merchantId(), req.amount(), req.currency());
    store.put(s.id(), s); return SettlementView.from(s);
  }
  public SettlementView get(UUID id) { return SettlementView.from(require(id)); }
  public List<SettlementView> list() { List<SettlementView> out = new ArrayList<>(store.size()); for (Settlement s : store.values()) out.add(SettlementView.from(s)); return out; }
  public SettlementView settle(UUID id) { return mutate(id, Settlement::settle); }
  public SettlementView fail(UUID id) { return mutate(id, Settlement::fail); }

  private SettlementView mutate(UUID id, Consumer<Settlement> action) {
    ReentrantLock lock = lock(id); lock.lock();
    try { Settlement s = require(id); action.accept(s); return SettlementView.from(s); } finally { lock.unlock(); }
  }
  private Settlement require(UUID id) { Settlement s = store.get(id); if (s == null) throw new SettlementNotFound(id); return s; }
  private ReentrantLock lock(UUID id) { return locks.computeIfAbsent(id, k -> new ReentrantLock()); }
}
