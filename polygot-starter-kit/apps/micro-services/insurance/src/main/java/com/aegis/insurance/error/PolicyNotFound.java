package com.aegis.insurance.error;
import java.util.UUID;
public class PolicyNotFound extends InsuranceError {
  public PolicyNotFound(UUID id) { super("policy_not_found", "Policy not found: " + id); }
}
