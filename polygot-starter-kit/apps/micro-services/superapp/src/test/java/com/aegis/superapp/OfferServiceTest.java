package com.aegis.superapp;
import static org.junit.jupiter.api.Assertions.*;
import com.aegis.superapp.command.CreateOffer;
import com.aegis.superapp.domain.Offer;
import com.aegis.superapp.error.OfferNotFound;
import com.aegis.superapp.web.OfferView;
import java.util.UUID; import org.junit.jupiter.api.Test;
class OfferServiceTest {
  private final OfferService service = new OfferService();
  @Test void createAndTransitions() {
    OfferView x = service.create(new CreateOffer("", ""));
    assertEquals(Offer.Status.ACTIVE, x.status());
    assertEquals(Offer.Status.REDEEMED, service.redeem(x.id()).status());
    assertEquals(Offer.Status.EXPIRED, service.expire(x.id()).status());
  }
  @Test void unknownThrowsNotFound() { assertThrows(OfferNotFound.class, () -> service.get(UUID.randomUUID())); }
}
