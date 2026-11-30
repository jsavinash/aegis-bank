package com.aegis.documents.web;

import com.aegis.documents.domain.Document;
import java.util.UUID;

/** Immutable snapshot of a document for API responses. */
public record DocumentView(UUID id, String customerId, String type, String period) {

  public static DocumentView from(Document d) {
    return new DocumentView(d.id(), d.customerId(), d.type(), d.period());
  }
}