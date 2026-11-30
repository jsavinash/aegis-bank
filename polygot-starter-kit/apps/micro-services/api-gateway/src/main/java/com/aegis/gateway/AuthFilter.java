package com.aegis.gateway;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

/**
 * Lightweight identity check. Requires an {@code Authorization: Bearer <token>} (or {@code
 * X-Auth-Token}) header on proxied routes; health/routes stay open. In production this validates a
 * JWT via Keycloak/Ory (JWKS) — here it only checks presence so the edge is fail-closed by default.
 */
@Component
public class AuthFilter extends OncePerRequestFilter {

  @Override
  protected boolean shouldNotFilter(HttpServletRequest request) {
    String path = request.getRequestURI();
    return path.startsWith("/health") || path.startsWith("/routes") || path.startsWith("/actuator");
  }

  @Override
  protected void doFilterInternal(
      HttpServletRequest request, HttpServletResponse response, FilterChain chain)
      throws ServletException, IOException {
    String auth = request.getHeader("Authorization");
    String token = request.getHeader("X-Auth-Token");
    boolean present =
        (auth != null && auth.startsWith("Bearer ")) || (token != null && !token.isBlank());
    if (!present) {
      response.setStatus(HttpServletResponse.SC_UNAUTHORIZED);
      response.getWriter().write("{\"error\":\"unauthorized\"}");
      return;
    }
    chain.doFilter(request, response);
  }
}