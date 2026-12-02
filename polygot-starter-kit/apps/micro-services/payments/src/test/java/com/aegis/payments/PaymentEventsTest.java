package com.aegis.payments;

import static org.junit.jupiter.api.Assertions.*;

import com.aegis.payments.command.InitiatePayment;
import com.aegis.payments.events.InMemoryEventBus;
import java.math.BigDecimal;
import org.junit.jupiter.api.Test;

class PaymentEventsTest {

  private final InMemoryEventBus bus = new InMemoryEventBus();
  private final PaymentService service = new PaymentService(bus);

  private com.aegis.payments.web.PaymentView initiate(String key) {
    return service.initiate(
        new InitiatePayment(key, "a1", "a2", new BigDecimal("10.00"), "USD", "DOMESTIC"));
  }

  @Test
  void initiatePublishesEvent() {
    initiate("e1");
    assertEquals(1, bus.events().size());
    assertEquals("payment.initiated", bus.events().get(0).type());
    assertEquals("PENDING", bus.events().get(0).payload().get("status"));
  }

  @Test
  void transitionsPublishEvents() {
    var p = initiate("e2");
    service.process(p.id());
    service.complete(p.id());
    assertEquals(3, bus.events().size());
    assertEquals("payment.completed", bus.events().get(2).type());
  }
}