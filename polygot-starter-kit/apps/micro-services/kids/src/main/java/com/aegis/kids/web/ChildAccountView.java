package com.aegis.kids.web;

import com.aegis.kids.domain.ChildAccount;
import java.util.UUID;

/** Immutable snapshot of a child account. */
public record ChildAccountView(UUID id, String parentId, String name, ChildAccount.Status status, long version) {
  public static ChildAccountView from(ChildAccount a) {
    return new ChildAccountView(a.id(), a.parentId(), a.name(), a.status(), a.version());
  }
}