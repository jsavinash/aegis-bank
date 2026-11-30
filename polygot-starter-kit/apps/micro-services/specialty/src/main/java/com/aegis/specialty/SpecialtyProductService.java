package com.aegis.specialty;
import com.aegis.specialty.command.CreateSpecialtyProduct;
import com.aegis.specialty.domain.SpecialtyProduct;
import com.aegis.specialty.error.SpecialtyProductNotFound;
import com.aegis.specialty.web.SpecialtyProductView;
import java.util.ArrayList; import java.util.List; import java.util.Map; import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap; import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer; import org.springframework.stereotype.Service;
@Service
public class SpecialtyProductService {
  private final Map<UUID, SpecialtyProduct> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();
  public SpecialtyProductView create(CreateSpecialtyProduct req) {
    SpecialtyProduct p = new SpecialtyProduct(UUID.randomUUID(), req.name(), req.category());
    store.put(p.id(), p); return SpecialtyProductView.from(p);
  }
  public SpecialtyProductView get(UUID id) { return SpecialtyProductView.from(require(id)); }
  public List<SpecialtyProductView> list() { List<SpecialtyProductView> out = new ArrayList<>(store.size()); for (SpecialtyProduct p : store.values()) out.add(SpecialtyProductView.from(p)); return out; }

  private SpecialtyProductView mutate(UUID id, Consumer<SpecialtyProduct> action) {
    ReentrantLock lock = lock(id); lock.lock();
    try { SpecialtyProduct p = require(id); action.accept(p); return SpecialtyProductView.from(p); } finally { lock.unlock(); }
  }
  private SpecialtyProduct require(UUID id) { SpecialtyProduct p = store.get(id); if (p == null) throw new SpecialtyProductNotFound(id); return p; }
  private ReentrantLock lock(UUID id) { return locks.computeIfAbsent(id, k -> new ReentrantLock()); }
}
