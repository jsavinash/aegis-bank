package com.aegis.superapp;
import com.aegis.superapp.command.CreateOffer;
import com.aegis.superapp.domain.Offer;
import com.aegis.superapp.error.OfferNotFound;
import com.aegis.superapp.web.OfferView;
import java.util.ArrayList; import java.util.List; import java.util.Map; import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap; import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer; import org.springframework.stereotype.Service;
@Service
public class OfferService {
  private final Map<UUID, Offer> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();
  public OfferView create(CreateOffer req) {
    Offer o = new Offer(UUID.randomUUID(), req.title(), req.partner());
    store.put(o.id(), o); return OfferView.from(o);
  }
  public OfferView get(UUID id) { return OfferView.from(require(id)); }
  public List<OfferView> list() { List<OfferView> out = new ArrayList<>(store.size()); for (Offer o : store.values()) out.add(OfferView.from(o)); return out; }
  public OfferView redeem(UUID id) { return mutate(id, Offer::redeem); }
  public OfferView expire(UUID id) { return mutate(id, Offer::expire); }

  private OfferView mutate(UUID id, Consumer<Offer> action) {
    ReentrantLock lock = lock(id); lock.lock();
    try { Offer o = require(id); action.accept(o); return OfferView.from(o); } finally { lock.unlock(); }
  }
  private Offer require(UUID id) { Offer o = store.get(id); if (o == null) throw new OfferNotFound(id); return o; }
  private ReentrantLock lock(UUID id) { return locks.computeIfAbsent(id, k -> new ReentrantLock()); }
}
