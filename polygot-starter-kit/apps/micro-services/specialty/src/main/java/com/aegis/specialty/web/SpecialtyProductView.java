package com.aegis.specialty.web;
import com.aegis.specialty.domain.SpecialtyProduct;
import java.util.UUID;
public record SpecialtyProductView(UUID id, String name, String category, SpecialtyProduct.Status status, long version) {
  public static SpecialtyProductView from(SpecialtyProduct p) {
    return new SpecialtyProductView(p.id(), p.name(), p.category(), p.status(), p.version());
  }
}
