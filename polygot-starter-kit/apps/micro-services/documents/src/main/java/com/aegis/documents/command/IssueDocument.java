package com.aegis.documents.command;

import jakarta.validation.constraints.NotBlank;

/** Command to issue a document. */
public record IssueDocument(
    @NotBlank String customerId, @NotBlank String type, @NotBlank String period) {}