package com.aegis.emerging;
import static org.junit.jupiter.api.Assertions.*;
import com.aegis.emerging.command.CreateTokenizedDeposit;
import com.aegis.emerging.domain.TokenizedDeposit;
import com.aegis.emerging.error.TokenizedDepositNotFound;
import com.aegis.emerging.web.TokenizedDepositView;
import java.util.UUID; import org.junit.jupiter.api.Test;
class TokenizedDepositServiceTest {
  private final TokenizedDepositService service = new TokenizedDepositService();
  @Test void createAndTransitions() {
    TokenizedDepositView x = service.create(new CreateTokenizedDeposit("", 1.0, ""));
    assertEquals(TokenizedDeposit.Status.ACTIVE, x.status());
    assertEquals(TokenizedDeposit.Status.REDEEMED, service.redeem(x.id()).status());
  }
  @Test void unknownThrowsNotFound() { assertThrows(TokenizedDepositNotFound.class, () -> service.get(UUID.randomUUID())); }
}
