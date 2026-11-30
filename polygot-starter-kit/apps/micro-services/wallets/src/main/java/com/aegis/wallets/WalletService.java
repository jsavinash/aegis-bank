package com.aegis.wallets;
import com.aegis.wallets.command.CreateWallet;
import com.aegis.wallets.domain.Wallet;
import com.aegis.wallets.error.WalletNotFound;
import com.aegis.wallets.web.WalletView;
import java.util.ArrayList; import java.util.List; import java.util.Map; import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap; import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer; import org.springframework.stereotype.Service;
@Service
public class WalletService {
  private final Map<UUID, Wallet> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();
  public WalletView create(CreateWallet req) {
    Wallet w = new Wallet(UUID.randomUUID(), req.customerId(), req.balance());
    store.put(w.id(), w); return WalletView.from(w);
  }
  public WalletView get(UUID id) { return WalletView.from(require(id)); }
  public List<WalletView> list() { List<WalletView> out = new ArrayList<>(store.size()); for (Wallet w : store.values()) out.add(WalletView.from(w)); return out; }
  public WalletView freeze(UUID id) { return mutate(id, Wallet::freeze); }
  public WalletView unfreeze(UUID id) { return mutate(id, Wallet::unfreeze); }
  public WalletView close(UUID id) { return mutate(id, Wallet::close); }

  private WalletView mutate(UUID id, Consumer<Wallet> action) {
    ReentrantLock lock = lock(id); lock.lock();
    try { Wallet w = require(id); action.accept(w); return WalletView.from(w); } finally { lock.unlock(); }
  }
  private Wallet require(UUID id) { Wallet w = store.get(id); if (w == null) throw new WalletNotFound(id); return w; }
  private ReentrantLock lock(UUID id) { return locks.computeIfAbsent(id, k -> new ReentrantLock()); }
}
