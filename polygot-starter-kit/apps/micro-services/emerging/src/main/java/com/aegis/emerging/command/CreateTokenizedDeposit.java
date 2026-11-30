package com.aegis.emerging.command;
import jakarta.validation.constraints.NotNull;
public record CreateTokenizedDeposit(@NotNull String customerId, @NotNull double amount, @NotNull String token) {}
