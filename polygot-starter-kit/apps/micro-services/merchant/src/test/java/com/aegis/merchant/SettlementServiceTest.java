package com.aegis.merchant;
import static org.junit.jupiter.api.Assertions.*;
import com.aegis.merchant.command.CreateSettlement;
import com.aegis.merchant.domain.Settlement;
import com.aegis.merchant.error.SettlementNotFound;
import com.aegis.merchant.web.SettlementView;
import java.util.UUID; import org.junit.jupiter.api.Test;
class SettlementServiceTest {
  private final SettlementService service = new SettlementService();
  @Test void createAndTransitions() {
    SettlementView x = service.create(new CreateSettlement("", 1.0, ""));
    assertEquals(Settlement.Status.PENDING, x.status());
    assertEquals(Settlement.Status.SETTLED, service.settle(x.id()).status());
    assertEquals(Settlement.Status.FAILED, service.fail(x.id()).status());
  }
  @Test void unknownThrowsNotFound() { assertThrows(SettlementNotFound.class, () -> service.get(UUID.randomUUID())); }
}
