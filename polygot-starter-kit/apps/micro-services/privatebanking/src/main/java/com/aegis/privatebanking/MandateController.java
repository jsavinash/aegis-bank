package com.aegis.privatebanking;
import com.aegis.privatebanking.command.CreateMandate;
import com.aegis.privatebanking.web.MandateView;
import jakarta.validation.Valid; import java.net.URI; import java.util.List; import java.util.UUID;
import org.springframework.http.ResponseEntity; import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;
@RestController
@RequestMapping("/mandates")
public class MandateController {
  private final MandateService service;
  public MandateController(MandateService service) { this.service = service; }
  @PostMapping public ResponseEntity<MandateView> create(@Valid @RequestBody CreateMandate req) {
    MandateView v = service.create(req);
    URI loc = ServletUriComponentsBuilder.fromCurrentRequest().path("/{id}").buildAndExpand(v.id()).toUri();
    return ResponseEntity.created(loc).body(v);
  }
  @GetMapping("/{id}") public MandateView get(@PathVariable UUID id) { return service.get(id); }
  @GetMapping public List<MandateView> list() { return service.list(); }
  @PostMapping("/{id}/activate") public MandateView activate(@PathVariable UUID id) { return service.activate(id); }
  @PostMapping("/{id}/revoke") public MandateView revoke(@PathVariable UUID id) { return service.revoke(id); }

}
