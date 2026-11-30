package com.aegis.superapp.error;
import java.util.UUID;
public class OfferNotFound extends SuperAppError {
  public OfferNotFound(UUID id) { super("offer_not_found", "Offer not found: " + id); }
}
