package com.aegis.wallets.command;
import jakarta.validation.constraints.NotNull;
public record CreateWallet(@NotNull String customerId, @NotNull double balance) {}
