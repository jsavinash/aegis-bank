package com.aegis.gateway;

import java.time.Duration;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.web.client.RestTemplate;

/** Wires the gateway's rate limiter and reverse-proxy RestTemplate as singleton beans. */
@Configuration
public class GatewayConfig {

  @Bean
  public RateLimiter rateLimiter() {
    return new RateLimiter(100, Duration.ofMinutes(1));
  }

  @Bean
  public RestTemplate restTemplate() {
    return new RestTemplate();
  }
}