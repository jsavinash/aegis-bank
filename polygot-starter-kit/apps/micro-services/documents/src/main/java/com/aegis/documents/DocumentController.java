package com.aegis.documents;

import com.aegis.documents.command.IssueDocument;
import com.aegis.documents.web.DocumentView;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.List;
import java.util.UUID;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;

/** REST surface for documents. */
@RestController
@RequestMapping("/documents")
public class DocumentController {

  private final DocumentService service;

  public DocumentController(DocumentService service) {
    this.service = service;
  }

  @PostMapping
  public ResponseEntity<DocumentView> issue(@Valid @RequestBody IssueDocument req) {
    DocumentView view = service.issue(req);
    URI location =
        ServletUriComponentsBuilder.fromCurrentRequest()
            .path("/{id}")
            .buildAndExpand(view.id())
            .toUri();
    return ResponseEntity.created(location).body(view);
  }

  @GetMapping("/{id}")
  public DocumentView get(@PathVariable UUID id) {
    return service.get(id);
  }

  @GetMapping
  public List<DocumentView> list() {
    return service.list();
  }
}