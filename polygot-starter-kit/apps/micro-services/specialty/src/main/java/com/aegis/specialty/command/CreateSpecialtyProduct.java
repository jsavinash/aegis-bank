package com.aegis.specialty.command;
import jakarta.validation.constraints.NotNull;
public record CreateSpecialtyProduct(@NotNull String name, @NotNull String category) {}
