package com.aegis.kids;

import static org.junit.jupiter.api.Assertions.*;
import com.aegis.kids.command.OpenChildAccount;
import com.aegis.kids.domain.ChildAccount;
import com.aegis.kids.error.ChildAccountNotFound;
import com.aegis.kids.web.ChildAccountView;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class ChildAccountServiceTest {
  private final ChildAccountService service = new ChildAccountService();

  @Test
  void openFreezeUnfreeze() {
    ChildAccountView a = service.open(new OpenChildAccount("p1", "Kid One"));
    assertEquals(ChildAccount.Status.ACTIVE, a.status());
    assertEquals(ChildAccount.Status.FROZEN, service.freeze(a.id()).status());
    assertEquals(ChildAccount.Status.ACTIVE, service.unfreeze(a.id()).status());
  }

  @Test
  void unknownThrowsNotFound() {
    assertThrows(ChildAccountNotFound.class, () -> service.get(UUID.randomUUID()));
  }
}