package com.aegis.superapp.command;
import jakarta.validation.constraints.NotNull;
public record CreateOffer(@NotNull String title, @NotNull String partner) {}
