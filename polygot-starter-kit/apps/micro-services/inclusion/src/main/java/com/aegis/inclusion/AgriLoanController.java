package com.aegis.inclusion;
import com.aegis.inclusion.command.CreateAgriLoan;
import com.aegis.inclusion.web.AgriLoanView;
import jakarta.validation.Valid; import java.net.URI; import java.util.List; import java.util.UUID;
import org.springframework.http.ResponseEntity; import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;
@RestController
@RequestMapping("/loans")
public class AgriLoanController {
  private final AgriLoanService service;
  public AgriLoanController(AgriLoanService service) { this.service = service; }
  @PostMapping public ResponseEntity<AgriLoanView> create(@Valid @RequestBody CreateAgriLoan req) {
    AgriLoanView v = service.create(req);
    URI loc = ServletUriComponentsBuilder.fromCurrentRequest().path("/{id}").buildAndExpand(v.id()).toUri();
    return ResponseEntity.created(loc).body(v);
  }
  @GetMapping("/{id}") public AgriLoanView get(@PathVariable UUID id) { return service.get(id); }
  @GetMapping public List<AgriLoanView> list() { return service.list(); }
  @PostMapping("/{id}/approve") public AgriLoanView approve(@PathVariable UUID id) { return service.approve(id); }
  @PostMapping("/{id}/disburse") public AgriLoanView disburse(@PathVariable UUID id) { return service.disburse(id); }
  @PostMapping("/{id}/repay") public AgriLoanView repay(@PathVariable UUID id) { return service.repay(id); }

}
