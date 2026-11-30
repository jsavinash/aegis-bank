package com.aegis.superapp.web;
import com.aegis.superapp.domain.Offer;
import java.util.UUID;
public record OfferView(UUID id, String title, String partner, Offer.Status status, long version) {
  public static OfferView from(Offer o) {
    return new OfferView(o.id(), o.title(), o.partner(), o.status(), o.version());
  }
}
