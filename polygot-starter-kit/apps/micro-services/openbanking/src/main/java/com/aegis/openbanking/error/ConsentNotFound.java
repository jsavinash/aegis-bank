package com.aegis.openbanking.error;
import java.util.UUID;
public class ConsentNotFound extends OpenBankingError {
  public ConsentNotFound(UUID id) { super("consent_not_found", "Consent not found: " + id); }
}
