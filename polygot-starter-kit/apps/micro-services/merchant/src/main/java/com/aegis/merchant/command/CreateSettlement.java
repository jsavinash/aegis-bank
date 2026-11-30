package com.aegis.merchant.command;
import jakarta.validation.constraints.NotNull;
public record CreateSettlement(@NotNull String merchantId, @NotNull double amount, @NotNull String currency) {}
