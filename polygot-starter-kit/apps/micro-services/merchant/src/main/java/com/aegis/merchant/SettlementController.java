package com.aegis.merchant;
import com.aegis.merchant.command.CreateSettlement;
import com.aegis.merchant.web.SettlementView;
import jakarta.validation.Valid; import java.net.URI; import java.util.List; import java.util.UUID;
import org.springframework.http.ResponseEntity; import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;
@RestController
@RequestMapping("/settlements")
public class SettlementController {
  private final SettlementService service;
  public SettlementController(SettlementService service) { this.service = service; }
  @PostMapping public ResponseEntity<SettlementView> create(@Valid @RequestBody CreateSettlement req) {
    SettlementView v = service.create(req);
    URI loc = ServletUriComponentsBuilder.fromCurrentRequest().path("/{id}").buildAndExpand(v.id()).toUri();
    return ResponseEntity.created(loc).body(v);
  }
  @GetMapping("/{id}") public SettlementView get(@PathVariable UUID id) { return service.get(id); }
  @GetMapping public List<SettlementView> list() { return service.list(); }
  @PostMapping("/{id}/settle") public SettlementView settle(@PathVariable UUID id) { return service.settle(id); }
  @PostMapping("/{id}/fail") public SettlementView fail(@PathVariable UUID id) { return service.fail(id); }

}
