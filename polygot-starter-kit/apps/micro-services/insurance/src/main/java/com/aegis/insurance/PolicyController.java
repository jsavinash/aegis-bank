package com.aegis.insurance;

import com.aegis.insurance.command.IssuePolicy;
import com.aegis.insurance.web.PolicyView;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.List;
import java.util.UUID;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;

/** REST surface for insurance policies. */
@RestController
@RequestMapping("/policies")
public class PolicyController {

  private final PolicyService service;

  public PolicyController(PolicyService service) {
    this.service = service;
  }

  @PostMapping
  public ResponseEntity<PolicyView> issue(@Valid @RequestBody IssuePolicy req) {
    PolicyView view = service.issue(req);
    URI location =
        ServletUriComponentsBuilder.fromCurrentRequest()
            .path("/{id}")
            .buildAndExpand(view.id())
            .toUri();
    return ResponseEntity.created(location).body(view);
  }

  @GetMapping("/{id}")
  public PolicyView get(@PathVariable UUID id) {
    return service.get(id);
  }

  @GetMapping
  public List<PolicyView> list() {
    return service.list();
  }

  @PostMapping("/{id}/claim")
  public PolicyView claim(@PathVariable UUID id) {
    return service.claim(id);
  }

  @PostMapping("/{id}/cancel")
  public PolicyView cancel(@PathVariable UUID id) {
    return service.cancel(id);
  }
}