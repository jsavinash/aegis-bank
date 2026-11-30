package com.aegis.documents;

import com.aegis.documents.command.IssueDocument;
import com.aegis.documents.domain.Document;
import com.aegis.documents.error.DocumentNotFound;
import com.aegis.documents.web.DocumentView;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.stereotype.Service;

/** Document service: issue and retrieve customer documents. */
@Service
public class DocumentService {

  private final Map<UUID, Document> store = new ConcurrentHashMap<>();

  public DocumentView issue(IssueDocument req) {
    Document d = new Document(UUID.randomUUID(), req.customerId(), req.type(), req.period());
    store.put(d.id(), d);
    return DocumentView.from(d);
  }

  public DocumentView get(UUID id) {
    Document d = store.get(id);
    if (d == null) {
      throw new DocumentNotFound(id);
    }
    return DocumentView.from(d);
  }

  public List<DocumentView> list() {
    List<DocumentView> out = new ArrayList<>(store.size());
    for (Document d : store.values()) {
      out.add(DocumentView.from(d));
    }
    return out;
  }
}