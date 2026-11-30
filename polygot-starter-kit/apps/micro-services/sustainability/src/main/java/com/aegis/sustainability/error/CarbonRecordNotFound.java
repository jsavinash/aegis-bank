package com.aegis.sustainability.error;
import java.util.UUID;
public class CarbonRecordNotFound extends SustainabilityError {
  public CarbonRecordNotFound(UUID id) { super("carbonrecord_not_found", "CarbonRecord not found: " + id); }
}
