package com.aegis.openbanking;

import static org.junit.jupiter.api.Assertions.*;

import com.aegis.openbanking.command.GrantConsent;
import com.aegis.openbanking.domain.ConsentStatus;
import com.aegis.openbanking.error.ConsentNotFound;
import com.aegis.openbanking.error.InvalidConsentTransition;
import com.aegis.openbanking.web.ConsentView;
import java.time.Instant;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class ConsentServiceTest {

  private final ConsentService service = new ConsentService();

  private ConsentView grant() {
    return service.grant(
        new GrantConsent("c1", "accounts", Instant.now().plusSeconds(3600)));
  }

  @Test
  void grantStartsPending() {
    assertEquals(ConsentStatus.PENDING, grant().status());
  }

  @Test
  void activateThenRevoke() {
    ConsentView c = grant();
    assertEquals(ConsentStatus.ACTIVE, service.activate(c.id()).status());
    assertEquals(ConsentStatus.REVOKED, service.revoke(c.id()).status());
  }

  @Test
  void revokedIsTerminal() {
    ConsentView c = grant();
    service.revoke(c.id());
    assertThrows(InvalidConsentTransition.class, () -> service.activate(c.id()));
  }

  @Test
  void unknownThrowsNotFound() {
    assertThrows(ConsentNotFound.class, () -> service.get(UUID.randomUUID()));
  }
}