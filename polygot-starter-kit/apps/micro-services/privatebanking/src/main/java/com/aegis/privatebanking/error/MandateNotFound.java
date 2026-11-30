package com.aegis.privatebanking.error;
import java.util.UUID;
public class MandateNotFound extends PrivateBankingError {
  public MandateNotFound(UUID id) { super("mandate_not_found", "Mandate not found: " + id); }
}
