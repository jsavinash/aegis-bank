package com.aegis.notifications;

import com.aegis.notifications.command.CreateNotification;
import com.aegis.notifications.web.NotificationView;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.List;
import java.util.UUID;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;

/** REST surface for notifications. */
@RestController
@RequestMapping("/notifications")
public class NotificationController {

  private final NotificationService service;

  public NotificationController(NotificationService service) {
    this.service = service;
  }

  @PostMapping
  public ResponseEntity<NotificationView> create(@Valid @RequestBody CreateNotification req) {
    NotificationView view = service.create(req);
    URI location =
        ServletUriComponentsBuilder.fromCurrentRequest()
            .path("/{id}")
            .buildAndExpand(view.id())
            .toUri();
    return ResponseEntity.created(location).body(view);
  }

  @GetMapping("/{id}")
  public NotificationView get(@PathVariable UUID id) {
    return service.get(id);
  }

  @GetMapping
  public List<NotificationView> list() {
    return service.list();
  }

  @PostMapping("/{id}/send")
  public NotificationView send(@PathVariable UUID id) {
    return service.send(id);
  }

  @PostMapping("/{id}/fail")
  public NotificationView fail(@PathVariable UUID id) {
    return service.fail(id);
  }
}