package com.aegis.notifications;

import com.aegis.notifications.command.CreateNotification;
import com.aegis.notifications.domain.Channel;
import com.aegis.notifications.domain.Notification;
import com.aegis.notifications.error.NotificationNotFound;
import com.aegis.notifications.web.NotificationView;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.locks.ReentrantLock;
import java.util.function.Consumer;
import org.springframework.stereotype.Service;

/** Notification service. Per-notification lock serializes delivery transitions. */
@Service
public class NotificationService {

  private final Map<UUID, Notification> store = new ConcurrentHashMap<>();
  private final Map<UUID, ReentrantLock> locks = new ConcurrentHashMap<>();

  public NotificationView create(CreateNotification req) {
    Notification n =
        new Notification(UUID.randomUUID(), req.customerId(), req.channel(), req.title());
    store.put(n.id(), n);
    return NotificationView.from(n);
  }

  public NotificationView get(UUID id) {
    return NotificationView.from(require(id));
  }

  public List<NotificationView> list() {
    List<NotificationView> out = new ArrayList<>(store.size());
    for (Notification n : store.values()) {
      out.add(NotificationView.from(n));
    }
    return out;
  }

  public NotificationView send(UUID id) {
    return mutate(id, Notification::send);
  }

  public NotificationView fail(UUID id) {
    return mutate(id, Notification::fail);
  }

  private NotificationView mutate(UUID id, Consumer<Notification> action) {
    ReentrantLock lock = lock(id);
    lock.lock();
    try {
      Notification n = require(id);
      action.accept(n);
      return NotificationView.from(n);
    } finally {
      lock.unlock();
    }
  }

  private Notification require(UUID id) {
    Notification n = store.get(id);
    if (n == null) {
      throw new NotificationNotFound(id);
    }
    return n;
  }

  private ReentrantLock lock(UUID id) {
    return locks.computeIfAbsent(id, k -> new ReentrantLock());
  }
}