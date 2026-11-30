package com.aegis.gateway;

import jakarta.servlet.http.HttpServletRequest;
import java.io.IOException;
import java.net.URI;
import java.util.Enumeration;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpMethod;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

/**
 * Reverse proxy: forwards {@code /api/{service}/**} to the upstream base URL from {@link
 * RouteRegistry}, preserving method, query, headers, and body. Unknown services return 404.
 */
@RestController
public class ProxyController {

  private final RestTemplate rest;

  public ProxyController(RestTemplate rest) {
    this.rest = rest;
  }

  @RequestMapping("/api/{service}/**")
  public ResponseEntity<byte[]> proxy(
      @PathVariable String service, HttpServletRequest request) throws IOException {
    String base = RouteRegistry.upstream(service);
    if (base == null) {
      return ResponseEntity.notFound().build();
    }
    String path =
        "/" + service + request.getRequestURI().substring("/api/".length() + service.length());
    String query = request.getQueryString();
    URI target = URI.create(base + path + (query == null ? "" : "?" + query));

    HttpHeaders headers = new HttpHeaders();
    Enumeration<String> names = request.getHeaderNames();
    while (names.hasMoreElements()) {
      String name = names.nextElement();
      if (!HttpHeaders.HOST.equalsIgnoreCase(name)) {
        headers.add(name, request.getHeader(name));
      }
    }
    byte[] body = request.getInputStream().readAllBytes();
    HttpMethod method = HttpMethod.valueOf(request.getMethod());

    return rest.exchange(target, method, new org.springframework.http.HttpEntity<>(body, headers), byte[].class);
  }
}