package com.aegis.inclusion.command;
import jakarta.validation.constraints.NotNull;
public record CreateAgriLoan(@NotNull String customerId, @NotNull double amount, @NotNull String season) {}
