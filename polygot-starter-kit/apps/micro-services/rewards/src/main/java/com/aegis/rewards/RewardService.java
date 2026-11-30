package com.aegis.rewards;

import com.aegis.rewards.command.OpenReward;
import com.aegis.rewards.command.Points;
import com.aegis.rewards.domain.Reward;
import com.aegis.rewards.error.RewardNotFound;
import com.aegis.rewards.web.RewardView;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer;
import org.springframework.stereotype.Service;

/** Loyalty service. Per-account lock serializes earn/redeem so balances stay consistent. */
@Service
public class RewardService {

  private final Map<UUID, Reward> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();

  public RewardView open(OpenReward req) {
    Reward r = new Reward(UUID.randomUUID(), req.customerId());
    store.put(r.id(), r);
    return RewardView.from(r);
  }

  public RewardView get(UUID id) {
    return RewardView.from(require(id));
  }

  public List<RewardView> list() {
    List<RewardView> out = new ArrayList<>(store.size());
    for (Reward r : store.values()) {
      out.add(RewardView.from(r));
    }
    return out;
  }

  public RewardView earn(UUID id, Points req) {
    return mutate(id, r -> r.earn(req.amount()));
  }

  public RewardView redeem(UUID id, Points req) {
    return mutate(id, r -> r.redeem(req.amount()));
  }

  public RewardView expire(UUID id) {
    return mutate(id, Reward::expire);
  }

  private RewardView mutate(UUID id, Consumer<Reward> action) {
    ReentrantLock lock = lock(id);
    lock.lock();
    try {
      Reward r = require(id);
      action.accept(r);
      return RewardView.from(r);
    } finally {
      lock.unlock();
    }
  }

  private Reward require(UUID id) {
    Reward r = store.get(id);
    if (r == null) {
      throw new RewardNotFound(id);
    }
    return r;
  }

  private ReentrantLock lock(UUID id) {
    return locks.computeIfAbsent(id, k -> new ReentrantLock());
  }
}