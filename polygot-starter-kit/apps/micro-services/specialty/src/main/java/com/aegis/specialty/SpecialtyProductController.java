package com.aegis.specialty;
import com.aegis.specialty.command.CreateSpecialtyProduct;
import com.aegis.specialty.web.SpecialtyProductView;
import jakarta.validation.Valid; import java.net.URI; import java.util.List; import java.util.UUID;
import org.springframework.http.ResponseEntity; import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;
@RestController
@RequestMapping("/products")
public class SpecialtyProductController {
  private final SpecialtyProductService service;
  public SpecialtyProductController(SpecialtyProductService service) { this.service = service; }
  @PostMapping public ResponseEntity<SpecialtyProductView> create(@Valid @RequestBody CreateSpecialtyProduct req) {
    SpecialtyProductView v = service.create(req);
    URI loc = ServletUriComponentsBuilder.fromCurrentRequest().path("/{id}").buildAndExpand(v.id()).toUri();
    return ResponseEntity.created(loc).body(v);
  }
  @GetMapping("/{id}") public SpecialtyProductView get(@PathVariable UUID id) { return service.get(id); }
  @GetMapping public List<SpecialtyProductView> list() { return service.list(); }

}
