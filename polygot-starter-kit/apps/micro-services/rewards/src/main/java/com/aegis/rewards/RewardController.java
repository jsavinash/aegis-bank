package com.aegis.rewards;

import com.aegis.rewards.command.OpenReward;
import com.aegis.rewards.command.Points;
import com.aegis.rewards.web.RewardView;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.List;
import java.util.UUID;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;

/** REST surface for loyalty accounts. */
@RestController
@RequestMapping("/rewards")
public class RewardController {

  private final RewardService service;

  public RewardController(RewardService service) {
    this.service = service;
  }

  @PostMapping
  public ResponseEntity<RewardView> open(@Valid @RequestBody OpenReward req) {
    RewardView view = service.open(req);
    URI location =
        ServletUriComponentsBuilder.fromCurrentRequest()
            .path("/{id}")
            .buildAndExpand(view.id())
            .toUri();
    return ResponseEntity.created(location).body(view);
  }

  @GetMapping("/{id}")
  public RewardView get(@PathVariable UUID id) {
    return service.get(id);
  }

  @GetMapping
  public List<RewardView> list() {
    return service.list();
  }

  @PostMapping("/{id}/earn")
  public RewardView earn(@PathVariable UUID id, @Valid @RequestBody Points req) {
    return service.earn(id, req);
  }

  @PostMapping("/{id}/redeem")
  public RewardView redeem(@PathVariable UUID id, @Valid @RequestBody Points req) {
    return service.redeem(id, req);
  }

  @PostMapping("/{id}/expire")
  public RewardView expire(@PathVariable UUID id) {
    return service.expire(id);
  }
}