package com.aegis.kids.error;
import java.util.UUID;
public class ChildAccountNotFound extends KidsError {
  public ChildAccountNotFound(UUID id) { super("childaccount_not_found", "ChildAccount not found: " + id); }
}
