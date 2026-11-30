package com.aegis.inclusion;
import com.aegis.inclusion.command.CreateAgriLoan;
import com.aegis.inclusion.domain.AgriLoan;
import com.aegis.inclusion.error.AgriLoanNotFound;
import com.aegis.inclusion.web.AgriLoanView;
import java.util.ArrayList; import java.util.List; import java.util.Map; import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap; import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer; import org.springframework.stereotype.Service;
@Service
public class AgriLoanService {
  private final Map<UUID, AgriLoan> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();
  public AgriLoanView create(CreateAgriLoan req) {
    AgriLoan l = new AgriLoan(UUID.randomUUID(), req.customerId(), req.amount(), req.season());
    store.put(l.id(), l); return AgriLoanView.from(l);
  }
  public AgriLoanView get(UUID id) { return AgriLoanView.from(require(id)); }
  public List<AgriLoanView> list() { List<AgriLoanView> out = new ArrayList<>(store.size()); for (AgriLoan l : store.values()) out.add(AgriLoanView.from(l)); return out; }
  public AgriLoanView approve(UUID id) { return mutate(id, AgriLoan::approve); }
  public AgriLoanView disburse(UUID id) { return mutate(id, AgriLoan::disburse); }
  public AgriLoanView repay(UUID id) { return mutate(id, AgriLoan::repay); }

  private AgriLoanView mutate(UUID id, Consumer<AgriLoan> action) {
    ReentrantLock lock = lock(id); lock.lock();
    try { AgriLoan l = require(id); action.accept(l); return AgriLoanView.from(l); } finally { lock.unlock(); }
  }
  private AgriLoan require(UUID id) { AgriLoan l = store.get(id); if (l == null) throw new AgriLoanNotFound(id); return l; }
  private ReentrantLock lock(UUID id) { return locks.computeIfAbsent(id, k -> new ReentrantLock()); }
}
