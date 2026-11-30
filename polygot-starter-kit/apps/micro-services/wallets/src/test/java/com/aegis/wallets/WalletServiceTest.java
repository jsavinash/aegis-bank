package com.aegis.wallets;
import static org.junit.jupiter.api.Assertions.*;
import com.aegis.wallets.command.CreateWallet;
import com.aegis.wallets.domain.Wallet;
import com.aegis.wallets.error.WalletNotFound;
import com.aegis.wallets.web.WalletView;
import java.util.UUID; import org.junit.jupiter.api.Test;
class WalletServiceTest {
  private final WalletService service = new WalletService();
  @Test void createAndTransitions() {
    WalletView x = service.create(new CreateWallet("", 1.0));
    assertEquals(Wallet.Status.ACTIVE, x.status());
    assertEquals(Wallet.Status.FROZEN, service.freeze(x.id()).status());
    assertEquals(Wallet.Status.ACTIVE, service.unfreeze(x.id()).status());
    assertEquals(Wallet.Status.CLOSED, service.close(x.id()).status());
  }
  @Test void unknownThrowsNotFound() { assertThrows(WalletNotFound.class, () -> service.get(UUID.randomUUID())); }
}
