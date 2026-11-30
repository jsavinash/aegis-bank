package com.aegis.notifications.command;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import com.aegis.notifications.domain.Channel;

/** Command to create a notification. */
public record CreateNotification(
    @NotBlank String customerId, @NotNull Channel channel, @NotBlank String title) {}