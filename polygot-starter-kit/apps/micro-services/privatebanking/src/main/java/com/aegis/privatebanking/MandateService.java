package com.aegis.privatebanking;
import com.aegis.privatebanking.command.CreateMandate;
import com.aegis.privatebanking.domain.Mandate;
import com.aegis.privatebanking.error.MandateNotFound;
import com.aegis.privatebanking.web.MandateView;
import java.util.ArrayList; import java.util.List; import java.util.Map; import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap; import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer; import org.springframework.stereotype.Service;
@Service
public class MandateService {
  private final Map<UUID, Mandate> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();
  public MandateView create(CreateMandate req) {
    Mandate m = new Mandate(UUID.randomUUID(), req.customerId(), req.mandateType());
    store.put(m.id(), m); return MandateView.from(m);
  }
  public MandateView get(UUID id) { return MandateView.from(require(id)); }
  public List<MandateView> list() { List<MandateView> out = new ArrayList<>(store.size()); for (Mandate m : store.values()) out.add(MandateView.from(m)); return out; }
  public MandateView activate(UUID id) { return mutate(id, Mandate::activate); }
  public MandateView revoke(UUID id) { return mutate(id, Mandate::revoke); }

  private MandateView mutate(UUID id, Consumer<Mandate> action) {
    ReentrantLock lock = lock(id); lock.lock();
    try { Mandate m = require(id); action.accept(m); return MandateView.from(m); } finally { lock.unlock(); }
  }
  private Mandate require(UUID id) { Mandate m = store.get(id); if (m == null) throw new MandateNotFound(id); return m; }
  private ReentrantLock lock(UUID id) { return locks.computeIfAbsent(id, k -> new ReentrantLock()); }
}
