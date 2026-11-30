package com.aegis.rewards.command;

import jakarta.validation.constraints.NotBlank;

/** Command to open a loyalty account. */
public record OpenReward(@NotBlank String customerId) {}