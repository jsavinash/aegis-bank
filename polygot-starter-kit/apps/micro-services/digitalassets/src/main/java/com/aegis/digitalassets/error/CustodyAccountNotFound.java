package com.aegis.digitalassets.error;
import java.util.UUID;
public class CustodyAccountNotFound extends DigitalAssetError {
  public CustodyAccountNotFound(UUID id) { super("custodyaccount_not_found", "CustodyAccount not found: " + id); }
}
