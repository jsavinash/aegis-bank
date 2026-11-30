package com.aegis.privatebanking;
import static org.junit.jupiter.api.Assertions.*;
import com.aegis.privatebanking.command.CreateMandate;
import com.aegis.privatebanking.domain.Mandate;
import com.aegis.privatebanking.error.MandateNotFound;
import com.aegis.privatebanking.web.MandateView;
import java.util.UUID; import org.junit.jupiter.api.Test;
class MandateServiceTest {
  private final MandateService service = new MandateService();
  @Test void createAndTransitions() {
    MandateView x = service.create(new CreateMandate("", ""));
    assertEquals(Mandate.Status.PENDING, x.status());
    assertEquals(Mandate.Status.ACTIVE, service.activate(x.id()).status());
    assertEquals(Mandate.Status.REVOKED, service.revoke(x.id()).status());
  }
  @Test void unknownThrowsNotFound() { assertThrows(MandateNotFound.class, () -> service.get(UUID.randomUUID())); }
}
