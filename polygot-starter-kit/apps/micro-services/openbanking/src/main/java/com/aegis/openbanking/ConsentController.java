package com.aegis.openbanking;

import com.aegis.openbanking.command.GrantConsent;
import com.aegis.openbanking.web.ConsentView;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.List;
import java.util.UUID;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;

/** REST surface for open-banking consents. */
@RestController
@RequestMapping("/consents")
public class ConsentController {

  private final ConsentService service;

  public ConsentController(ConsentService service) {
    this.service = service;
  }

  @PostMapping
  public ResponseEntity<ConsentView> grant(@Valid @RequestBody GrantConsent req) {
    ConsentView view = service.grant(req);
    URI location =
        ServletUriComponentsBuilder.fromCurrentRequest()
            .path("/{id}")
            .buildAndExpand(view.id())
            .toUri();
    return ResponseEntity.created(location).body(view);
  }

  @GetMapping("/{id}")
  public ConsentView get(@PathVariable UUID id) {
    return service.get(id);
  }

  @GetMapping
  public List<ConsentView> list() {
    return service.list();
  }

  @PostMapping("/{id}/activate")
  public ConsentView activate(@PathVariable UUID id) {
    return service.activate(id);
  }

  @PostMapping("/{id}/revoke")
  public ConsentView revoke(@PathVariable UUID id) {
    return service.revoke(id);
  }

  @PostMapping("/{id}/expire")
  public ConsentView expire(@PathVariable UUID id) {
    return service.expire(id);
  }
}