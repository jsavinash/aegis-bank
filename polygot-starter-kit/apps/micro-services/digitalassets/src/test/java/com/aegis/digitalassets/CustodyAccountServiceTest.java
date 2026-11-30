package com.aegis.digitalassets;
import static org.junit.jupiter.api.Assertions.*;
import com.aegis.digitalassets.command.CreateCustodyAccount;
import com.aegis.digitalassets.domain.CustodyAccount;
import com.aegis.digitalassets.error.CustodyAccountNotFound;
import com.aegis.digitalassets.web.CustodyAccountView;
import java.util.UUID; import org.junit.jupiter.api.Test;
class CustodyAccountServiceTest {
  private final CustodyAccountService service = new CustodyAccountService();
  @Test void createAndTransitions() {
    CustodyAccountView x = service.create(new CreateCustodyAccount("", "", 1.0));
    assertEquals(CustodyAccount.Status.ACTIVE, x.status());
    assertEquals(CustodyAccount.Status.FROZEN, service.freeze(x.id()).status());
    assertEquals(CustodyAccount.Status.ACTIVE, service.unfreeze(x.id()).status());
    assertEquals(CustodyAccount.Status.CLOSED, service.close(x.id()).status());
  }
  @Test void unknownThrowsNotFound() { assertThrows(CustodyAccountNotFound.class, () -> service.get(UUID.randomUUID())); }
}
