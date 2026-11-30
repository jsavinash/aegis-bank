package com.aegis.inclusion;
import static org.junit.jupiter.api.Assertions.*;
import com.aegis.inclusion.command.CreateAgriLoan;
import com.aegis.inclusion.domain.AgriLoan;
import com.aegis.inclusion.error.AgriLoanNotFound;
import com.aegis.inclusion.web.AgriLoanView;
import java.util.UUID; import org.junit.jupiter.api.Test;
class AgriLoanServiceTest {
  private final AgriLoanService service = new AgriLoanService();
  @Test void createAndTransitions() {
    AgriLoanView x = service.create(new CreateAgriLoan("", 1.0, ""));
    assertEquals(AgriLoan.Status.PENDING, x.status());
    assertEquals(AgriLoan.Status.APPROVED, service.approve(x.id()).status());
    assertEquals(AgriLoan.Status.DISBURSED, service.disburse(x.id()).status());
    assertEquals(AgriLoan.Status.REPAID, service.repay(x.id()).status());
  }
  @Test void unknownThrowsNotFound() { assertThrows(AgriLoanNotFound.class, () -> service.get(UUID.randomUUID())); }
}
