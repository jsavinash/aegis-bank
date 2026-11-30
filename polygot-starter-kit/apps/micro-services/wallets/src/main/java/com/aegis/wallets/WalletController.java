package com.aegis.wallets;
import com.aegis.wallets.command.CreateWallet;
import com.aegis.wallets.web.WalletView;
import jakarta.validation.Valid; import java.net.URI; import java.util.List; import java.util.UUID;
import org.springframework.http.ResponseEntity; import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;
@RestController
@RequestMapping("/wallets")
public class WalletController {
  private final WalletService service;
  public WalletController(WalletService service) { this.service = service; }
  @PostMapping public ResponseEntity<WalletView> create(@Valid @RequestBody CreateWallet req) {
    WalletView v = service.create(req);
    URI loc = ServletUriComponentsBuilder.fromCurrentRequest().path("/{id}").buildAndExpand(v.id()).toUri();
    return ResponseEntity.created(loc).body(v);
  }
  @GetMapping("/{id}") public WalletView get(@PathVariable UUID id) { return service.get(id); }
  @GetMapping public List<WalletView> list() { return service.list(); }
  @PostMapping("/{id}/freeze") public WalletView freeze(@PathVariable UUID id) { return service.freeze(id); }
  @PostMapping("/{id}/unfreeze") public WalletView unfreeze(@PathVariable UUID id) { return service.unfreeze(id); }
  @PostMapping("/{id}/close") public WalletView close(@PathVariable UUID id) { return service.close(id); }

}
