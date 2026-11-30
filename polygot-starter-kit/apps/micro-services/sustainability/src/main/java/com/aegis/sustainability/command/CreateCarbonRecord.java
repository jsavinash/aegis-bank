package com.aegis.sustainability.command;
import jakarta.validation.constraints.NotNull;
public record CreateCarbonRecord(@NotNull String customerId, @NotNull double co2Kg, @NotNull String period) {}
