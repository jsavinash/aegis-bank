package com.aegis.openbanking.error;
import com.aegis.openbanking.domain.ConsentStatus;
import java.util.UUID;
public class InvalidConsentTransition extends OpenBankingError {
  public InvalidConsentTransition(UUID id, ConsentStatus from, ConsentStatus to) {
    super("invalid_transition", "cannot transition Consent " + id + " from " + from + " to " + to);
  }
}
