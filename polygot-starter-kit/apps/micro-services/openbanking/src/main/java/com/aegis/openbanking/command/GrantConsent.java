package com.aegis.openbanking.command;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import java.time.Instant;

/** Command to grant a new consent. */
public record GrantConsent(
    @NotBlank String customerId, @NotBlank String resource, @NotNull Instant expiresAt) {}