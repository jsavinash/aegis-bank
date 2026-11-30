package com.aegis.wallets.error;
import java.util.UUID;
public class WalletNotFound extends WalletError {
  public WalletNotFound(UUID id) { super("wallet_not_found", "Wallet not found: " + id); }
}
