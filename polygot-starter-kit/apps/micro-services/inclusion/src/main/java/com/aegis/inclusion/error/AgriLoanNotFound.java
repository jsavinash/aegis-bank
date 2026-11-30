package com.aegis.inclusion.error;
import java.util.UUID;
public class AgriLoanNotFound extends InclusionError {
  public AgriLoanNotFound(UUID id) { super("agriloan_not_found", "AgriLoan not found: " + id); }
}
