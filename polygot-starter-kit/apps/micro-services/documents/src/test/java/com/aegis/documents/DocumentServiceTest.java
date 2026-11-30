package com.aegis.documents;

import static org.junit.jupiter.api.Assertions.*;

import com.aegis.documents.command.IssueDocument;
import com.aegis.documents.error.DocumentNotFound;
import com.aegis.documents.web.DocumentView;
import java.util.UUID;
import org.junit.jupiter.api.Test;

class DocumentServiceTest {

  private final DocumentService service = new DocumentService();

  @Test
  void issueAndGet() {
    DocumentView d = service.issue(new IssueDocument("c1", "STATEMENT", "2026-11"));
    assertEquals("STATEMENT", service.get(d.id()).type());
    assertEquals(1, service.list().size());
  }

  @Test
  void unknownThrowsNotFound() {
    assertThrows(DocumentNotFound.class, () -> service.get(UUID.randomUUID()));
  }
}