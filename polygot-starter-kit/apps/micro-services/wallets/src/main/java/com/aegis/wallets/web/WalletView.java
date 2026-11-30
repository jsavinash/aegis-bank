package com.aegis.wallets.web;
import com.aegis.wallets.domain.Wallet;
import java.util.UUID;
public record WalletView(UUID id, String customerId, double balance, Wallet.Status status, long version) {
  public static WalletView from(Wallet w) {
    return new WalletView(w.id(), w.customerId(), w.balance(), w.status(), w.version());
  }
}
