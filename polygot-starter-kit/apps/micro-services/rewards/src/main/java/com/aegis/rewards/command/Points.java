package com.aegis.rewards.command;

import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;

/** Command to earn or redeem points. */
public record Points(@NotNull @Min(1) Long amount) {}