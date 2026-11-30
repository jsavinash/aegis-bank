package com.aegis.rewards;

import static org.junit.jupiter.api.Assertions.*;

import com.aegis.rewards.command.OpenReward;
import com.aegis.rewards.command.Points;
import com.aegis.rewards.error.RewardError;
import com.aegis.rewards.error.RewardNotFound;
import com.aegis.rewards.web.RewardView;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class RewardServiceTest {

  private final RewardService service = new RewardService();

  private RewardView open() {
    return service.open(new OpenReward("c1"));
  }

  @Test
  void earnAndRedeem() {
    RewardView r = open();
    service.earn(r.id(), new Points(100L));
    RewardView after = service.redeem(r.id(), new Points(30L));
    assertEquals(70L, after.points());
  }

  @Test
  void redeemBeyondBalanceThrows() {
    RewardView r = open();
    assertThrows(RewardError.class, () -> service.redeem(r.id(), new Points(10L)));
  }

  @Test
  void expiredAccountRejectsEarn() {
    RewardView r = open();
    service.expire(r.id());
    assertThrows(RewardError.class, () -> service.earn(r.id(), new Points(5L)));
  }

  @Test
  void unknownThrowsNotFound() {
    assertThrows(RewardNotFound.class, () -> service.get(UUID.randomUUID()));
  }
}