package com.aegis.emerging;
import com.aegis.emerging.command.CreateTokenizedDeposit;
import com.aegis.emerging.web.TokenizedDepositView;
import jakarta.validation.Valid; import java.net.URI; import java.util.List; import java.util.UUID;
import org.springframework.http.ResponseEntity; import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;
@RestController
@RequestMapping("/deposits")
public class TokenizedDepositController {
  private final TokenizedDepositService service;
  public TokenizedDepositController(TokenizedDepositService service) { this.service = service; }
  @PostMapping public ResponseEntity<TokenizedDepositView> create(@Valid @RequestBody CreateTokenizedDeposit req) {
    TokenizedDepositView v = service.create(req);
    URI loc = ServletUriComponentsBuilder.fromCurrentRequest().path("/{id}").buildAndExpand(v.id()).toUri();
    return ResponseEntity.created(loc).body(v);
  }
  @GetMapping("/{id}") public TokenizedDepositView get(@PathVariable UUID id) { return service.get(id); }
  @GetMapping public List<TokenizedDepositView> list() { return service.list(); }
  @PostMapping("/{id}/redeem") public TokenizedDepositView redeem(@PathVariable UUID id) { return service.redeem(id); }

}
