package com.aegis.specialty;
import static org.junit.jupiter.api.Assertions.*;
import com.aegis.specialty.command.CreateSpecialtyProduct;
import com.aegis.specialty.domain.SpecialtyProduct;
import com.aegis.specialty.error.SpecialtyProductNotFound;
import com.aegis.specialty.web.SpecialtyProductView;
import java.util.UUID; import org.junit.jupiter.api.Test;
class SpecialtyProductServiceTest {
  private final SpecialtyProductService service = new SpecialtyProductService();
  @Test void createAndTransitions() {
    SpecialtyProductView x = service.create(new CreateSpecialtyProduct("", ""));
    assertEquals(SpecialtyProduct.Status.ACTIVE, x.status());
  }
  @Test void unknownThrowsNotFound() { assertThrows(SpecialtyProductNotFound.class, () -> service.get(UUID.randomUUID())); }
}
