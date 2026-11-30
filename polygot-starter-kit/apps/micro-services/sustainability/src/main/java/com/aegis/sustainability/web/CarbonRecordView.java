package com.aegis.sustainability.web;
import com.aegis.sustainability.domain.CarbonRecord;
import java.util.UUID;
public record CarbonRecordView(UUID id, String customerId, double co2Kg, String period, CarbonRecord.Status status, long version) {
  public static CarbonRecordView from(CarbonRecord c) {
    return new CarbonRecordView(c.id(), c.customerId(), c.co2Kg(), c.period(), c.status(), c.version());
  }
}
