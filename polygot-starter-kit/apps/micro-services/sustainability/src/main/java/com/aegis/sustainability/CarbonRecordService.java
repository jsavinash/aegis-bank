package com.aegis.sustainability;
import com.aegis.sustainability.command.CreateCarbonRecord;
import com.aegis.sustainability.domain.CarbonRecord;
import com.aegis.sustainability.error.CarbonRecordNotFound;
import com.aegis.sustainability.web.CarbonRecordView;
import java.util.ArrayList; import java.util.List; import java.util.Map; import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap; import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer; import org.springframework.stereotype.Service;
@Service
public class CarbonRecordService {
  private final Map<UUID, CarbonRecord> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();
  public CarbonRecordView create(CreateCarbonRecord req) {
    CarbonRecord c = new CarbonRecord(UUID.randomUUID(), req.customerId(), req.co2Kg(), req.period());
    store.put(c.id(), c); return CarbonRecordView.from(c);
  }
  public CarbonRecordView get(UUID id) { return CarbonRecordView.from(require(id)); }
  public List<CarbonRecordView> list() { List<CarbonRecordView> out = new ArrayList<>(store.size()); for (CarbonRecord c : store.values()) out.add(CarbonRecordView.from(c)); return out; }

  private CarbonRecordView mutate(UUID id, Consumer<CarbonRecord> action) {
    ReentrantLock lock = lock(id); lock.lock();
    try { CarbonRecord c = require(id); action.accept(c); return CarbonRecordView.from(c); } finally { lock.unlock(); }
  }
  private CarbonRecord require(UUID id) { CarbonRecord c = store.get(id); if (c == null) throw new CarbonRecordNotFound(id); return c; }
  private ReentrantLock lock(UUID id) { return locks.computeIfAbsent(id, k -> new ReentrantLock()); }
}
