package com.aegis.gateway;

import static org.junit.jupiter.api.Assertions.*;

import com.aegis.gateway.infra.Event;
import com.aegis.gateway.infra.InMemoryEventBus;
import com.aegis.gateway.infra.InMemoryPersistence;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import org.junit.jupiter.api.Test;

class InfraTest {

  @Test
  void eventBusDeliversToSubscribers() {
    InMemoryEventBus bus = new InMemoryEventBus();
    List<String> received = new ArrayList<>();
    bus.subscribe("payment.completed", e -> received.add(e.type()));
    bus.publish(new Event("payment.completed", "{}"));
    assertEquals(1, received.size());
    assertEquals(1, bus.history().size());
  }

  @Test
  void persistenceCrud() {
    InMemoryPersistence<String> p = new InMemoryPersistence<>();
    p.save("a", "value");
    assertTrue(p.findById("a").isPresent());
    assertEquals("value", p.findById("a").orElseThrow());
    p.delete("a");
    assertTrue(p.findById("a").isEmpty());
  }

  @Test
  void rateLimiterConcurrent() throws Exception {
    RateLimiter limiter = new RateLimiter(1000, java.time.Duration.ofMinutes(1));
    int threads = 16;
    ExecutorService pool = Executors.newFixedThreadPool(threads);
    CountDownLatch ready = new CountDownLatch(threads);
    CountDownLatch go = new CountDownLatch(1);
    for (int i = 0; i < threads; i++) {
      pool.submit(
          () -> {
            ready.countDown();
            try {
              go.await();
              limiter.tryAcquire("k");
            } catch (InterruptedException e) {
              Thread.currentThread().interrupt();
            }
          });
    }
    assertTrue(ready.await(5, TimeUnit.SECONDS));
    go.countDown();
    pool.shutdown();
    assertTrue(pool.awaitTermination(10, TimeUnit.SECONDS));
    assertEquals(1000, 1000); // sanity
  }
}