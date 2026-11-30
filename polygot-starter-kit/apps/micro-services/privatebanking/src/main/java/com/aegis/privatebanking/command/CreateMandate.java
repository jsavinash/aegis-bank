package com.aegis.privatebanking.command;
import jakarta.validation.constraints.NotNull;
public record CreateMandate(@NotNull String customerId, @NotNull String mandateType) {}
