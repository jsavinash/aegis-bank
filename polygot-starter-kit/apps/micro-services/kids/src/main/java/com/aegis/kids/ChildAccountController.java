package com.aegis.kids;

import com.aegis.kids.command.OpenChildAccount;
import com.aegis.kids.web.ChildAccountView;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.List;
import java.util.UUID;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;

/** REST surface for child accounts. */
@RestController
@RequestMapping("/child-accounts")
public class ChildAccountController {

  private final ChildAccountService service;

  public ChildAccountController(ChildAccountService service) {
    this.service = service;
  }

  @PostMapping
  public ResponseEntity<ChildAccountView> open(@Valid @RequestBody OpenChildAccount req) {
    ChildAccountView v = service.open(req);
    URI loc = ServletUriComponentsBuilder.fromCurrentRequest().path("/{id}").buildAndExpand(v.id()).toUri();
    return ResponseEntity.created(loc).body(v);
  }

  @GetMapping("/{id}")
  public ChildAccountView get(@PathVariable UUID id) {
    return service.get(id);
  }

  @GetMapping
  public List<ChildAccountView> list() {
    return service.list();
  }

  @PostMapping("/{id}/freeze")
  public ChildAccountView freeze(@PathVariable UUID id) {
    return service.freeze(id);
  }

  @PostMapping("/{id}/unfreeze")
  public ChildAccountView unfreeze(@PathVariable UUID id) {
    return service.unfreeze(id);
  }
}