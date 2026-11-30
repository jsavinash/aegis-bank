package com.aegis.specialty.error;
import java.util.UUID;
public class SpecialtyProductNotFound extends SpecialtyError {
  public SpecialtyProductNotFound(UUID id) { super("specialtyproduct_not_found", "SpecialtyProduct not found: " + id); }
}
