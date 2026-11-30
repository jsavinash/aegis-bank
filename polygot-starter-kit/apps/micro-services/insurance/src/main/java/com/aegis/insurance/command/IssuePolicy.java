package com.aegis.insurance.command;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import java.math.BigDecimal;

/** Command to issue a policy. */
public record IssuePolicy(
    @NotBlank String customerId, @NotBlank String type, @NotNull BigDecimal premium) {}