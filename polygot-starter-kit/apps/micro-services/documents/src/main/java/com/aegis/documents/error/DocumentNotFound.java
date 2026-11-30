package com.aegis.documents.error;
import java.util.UUID;
public class DocumentNotFound extends DocumentError {
  public DocumentNotFound(UUID id) { super("document_not_found", "Document not found: " + id); }
}
