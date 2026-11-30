package com.aegis.documents.error;
import com.aegis.documents.domain.DocumentStatus;
import java.util.UUID;
public class InvalidDocumentTransition extends DocumentError {
  public InvalidDocumentTransition(UUID id, DocumentStatus from, DocumentStatus to) {
    super("invalid_transition", "cannot transition Document " + id + " from " + from + " to " + to);
  }
}
