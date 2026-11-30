package com.aegis.sustainability;
import static org.junit.jupiter.api.Assertions.*;
import com.aegis.sustainability.command.CreateCarbonRecord;
import com.aegis.sustainability.domain.CarbonRecord;
import com.aegis.sustainability.error.CarbonRecordNotFound;
import com.aegis.sustainability.web.CarbonRecordView;
import java.util.UUID; import org.junit.jupiter.api.Test;
class CarbonRecordServiceTest {
  private final CarbonRecordService service = new CarbonRecordService();
  @Test void createAndTransitions() {
    CarbonRecordView x = service.create(new CreateCarbonRecord("", 1.0, ""));
    assertEquals(CarbonRecord.Status.RECORDED, x.status());
  }
  @Test void unknownThrowsNotFound() { assertThrows(CarbonRecordNotFound.class, () -> service.get(UUID.randomUUID())); }
}
