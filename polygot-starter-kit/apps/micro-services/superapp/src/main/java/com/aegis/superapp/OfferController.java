package com.aegis.superapp;
import com.aegis.superapp.command.CreateOffer;
import com.aegis.superapp.web.OfferView;
import jakarta.validation.Valid; import java.net.URI; import java.util.List; import java.util.UUID;
import org.springframework.http.ResponseEntity; import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;
@RestController
@RequestMapping("/offers")
public class OfferController {
  private final OfferService service;
  public OfferController(OfferService service) { this.service = service; }
  @PostMapping public ResponseEntity<OfferView> create(@Valid @RequestBody CreateOffer req) {
    OfferView v = service.create(req);
    URI loc = ServletUriComponentsBuilder.fromCurrentRequest().path("/{id}").buildAndExpand(v.id()).toUri();
    return ResponseEntity.created(loc).body(v);
  }
  @GetMapping("/{id}") public OfferView get(@PathVariable UUID id) { return service.get(id); }
  @GetMapping public List<OfferView> list() { return service.list(); }
  @PostMapping("/{id}/redeem") public OfferView redeem(@PathVariable UUID id) { return service.redeem(id); }
  @PostMapping("/{id}/expire") public OfferView expire(@PathVariable UUID id) { return service.expire(id); }

}
