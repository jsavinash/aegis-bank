package com.aegis.kids.command;

import jakarta.validation.constraints.NotBlank;

/** Command to open a child account. */
public record OpenChildAccount(@NotBlank String parentId, @NotBlank String name) {}