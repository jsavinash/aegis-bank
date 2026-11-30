package com.aegis.emerging.error;
import java.util.UUID;
public class TokenizedDepositNotFound extends EmergingError {
  public TokenizedDepositNotFound(UUID id) { super("tokenizeddeposit_not_found", "TokenizedDeposit not found: " + id); }
}
