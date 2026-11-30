package com.aegis.insurance;

import static org.junit.jupiter.api.Assertions.*;

import com.aegis.insurance.command.IssuePolicy;
import com.aegis.insurance.domain.PolicyStatus;
import com.aegis.insurance.error.InvalidPolicyTransition;
import com.aegis.insurance.error.PolicyNotFound;
import com.aegis.insurance.web.PolicyView;
import java.math.BigDecimal;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class PolicyServiceTest {

  private final PolicyService service = new PolicyService();

  private PolicyView issue() {
    return service.issue(new IssuePolicy("c1", "AUTO", new BigDecimal("100.00")));
  }

  @Test
  void issueStartsActive() {
    assertEquals(PolicyStatus.ACTIVE, issue().status());
  }

  @Test
  void claimFromActive() {
    PolicyView p = issue();
    assertEquals(PolicyStatus.CLAIMED, service.claim(p.id()).status());
  }

  @Test
  void claimedIsTerminal() {
    PolicyView p = issue();
    service.claim(p.id());
    assertThrows(InvalidPolicyTransition.class, () -> service.cancel(p.id()));
  }

  @Test
  void unknownThrowsNotFound() {
    assertThrows(PolicyNotFound.class, () -> service.get(UUID.randomUUID()));
  }
}