package com.aegis.sustainability;
import com.aegis.sustainability.command.CreateCarbonRecord;
import com.aegis.sustainability.web.CarbonRecordView;
import jakarta.validation.Valid; import java.net.URI; import java.util.List; import java.util.UUID;
import org.springframework.http.ResponseEntity; import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;
@RestController
@RequestMapping("/carbon")
public class CarbonRecordController {
  private final CarbonRecordService service;
  public CarbonRecordController(CarbonRecordService service) { this.service = service; }
  @PostMapping public ResponseEntity<CarbonRecordView> create(@Valid @RequestBody CreateCarbonRecord req) {
    CarbonRecordView v = service.create(req);
    URI loc = ServletUriComponentsBuilder.fromCurrentRequest().path("/{id}").buildAndExpand(v.id()).toUri();
    return ResponseEntity.created(loc).body(v);
  }
  @GetMapping("/{id}") public CarbonRecordView get(@PathVariable UUID id) { return service.get(id); }
  @GetMapping public List<CarbonRecordView> list() { return service.list(); }

}
