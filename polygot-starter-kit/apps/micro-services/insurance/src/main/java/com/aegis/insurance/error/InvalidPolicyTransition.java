package com.aegis.insurance.error;
import com.aegis.insurance.domain.PolicyStatus;
import java.util.UUID;
public class InvalidPolicyTransition extends InsuranceError {
  public InvalidPolicyTransition(UUID id, PolicyStatus from, PolicyStatus to) {
    super("invalid_transition", "cannot transition Policy " + id + " from " + from + " to " + to);
  }
}
