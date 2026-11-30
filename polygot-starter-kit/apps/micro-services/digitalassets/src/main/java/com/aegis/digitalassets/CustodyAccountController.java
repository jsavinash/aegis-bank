package com.aegis.digitalassets;
import com.aegis.digitalassets.command.CreateCustodyAccount;
import com.aegis.digitalassets.web.CustodyAccountView;
import jakarta.validation.Valid; import java.net.URI; import java.util.List; import java.util.UUID;
import org.springframework.http.ResponseEntity; import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;
@RestController
@RequestMapping("/custody")
public class CustodyAccountController {
  private final CustodyAccountService service;
  public CustodyAccountController(CustodyAccountService service) { this.service = service; }
  @PostMapping public ResponseEntity<CustodyAccountView> create(@Valid @RequestBody CreateCustodyAccount req) {
    CustodyAccountView v = service.create(req);
    URI loc = ServletUriComponentsBuilder.fromCurrentRequest().path("/{id}").buildAndExpand(v.id()).toUri();
    return ResponseEntity.created(loc).body(v);
  }
  @GetMapping("/{id}") public CustodyAccountView get(@PathVariable UUID id) { return service.get(id); }
  @GetMapping public List<CustodyAccountView> list() { return service.list(); }
  @PostMapping("/{id}/freeze") public CustodyAccountView freeze(@PathVariable UUID id) { return service.freeze(id); }
  @PostMapping("/{id}/unfreeze") public CustodyAccountView unfreeze(@PathVariable UUID id) { return service.unfreeze(id); }
  @PostMapping("/{id}/close") public CustodyAccountView close(@PathVariable UUID id) { return service.close(id); }

}
