package com.aegis.digitalassets.command;
import jakarta.validation.constraints.NotNull;
public record CreateCustodyAccount(@NotNull String customerId, @NotNull String asset, @NotNull double balance) {}
