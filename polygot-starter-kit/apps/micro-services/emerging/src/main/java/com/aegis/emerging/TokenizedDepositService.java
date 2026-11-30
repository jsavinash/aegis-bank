package com.aegis.emerging;
import com.aegis.emerging.command.CreateTokenizedDeposit;
import com.aegis.emerging.domain.TokenizedDeposit;
import com.aegis.emerging.error.TokenizedDepositNotFound;
import com.aegis.emerging.web.TokenizedDepositView;
import java.util.ArrayList; import java.util.List; import java.util.Map; import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap; import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer; import org.springframework.stereotype.Service;
@Service
public class TokenizedDepositService {
  private final Map<UUID, TokenizedDeposit> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();
  public TokenizedDepositView create(CreateTokenizedDeposit req) {
    TokenizedDeposit t = new TokenizedDeposit(UUID.randomUUID(), req.customerId(), req.amount(), req.token());
    store.put(t.id(), t); return TokenizedDepositView.from(t);
  }
  public TokenizedDepositView get(UUID id) { return TokenizedDepositView.from(require(id)); }
  public List<TokenizedDepositView> list() { List<TokenizedDepositView> out = new ArrayList<>(store.size()); for (TokenizedDeposit t : store.values()) out.add(TokenizedDepositView.from(t)); return out; }
  public TokenizedDepositView redeem(UUID id) { return mutate(id, TokenizedDeposit::redeem); }

  private TokenizedDepositView mutate(UUID id, Consumer<TokenizedDeposit> action) {
    ReentrantLock lock = lock(id); lock.lock();
    try { TokenizedDeposit t = require(id); action.accept(t); return TokenizedDepositView.from(t); } finally { lock.unlock(); }
  }
  private TokenizedDeposit require(UUID id) { TokenizedDeposit t = store.get(id); if (t == null) throw new TokenizedDepositNotFound(id); return t; }
  private ReentrantLock lock(UUID id) { return locks.computeIfAbsent(id, k -> new ReentrantLock()); }
}
