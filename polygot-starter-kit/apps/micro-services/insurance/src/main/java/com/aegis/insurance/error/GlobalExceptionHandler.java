package com.aegis.insurance.error;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
@RestControllerAdvice
public class GlobalExceptionHandler {
  @ExceptionHandler(PolicyNotFound.class)
  public ProblemDetail h1(PolicyNotFound e) { return p(HttpStatus.NOT_FOUND, e.code(), e.getMessage()); }
  @ExceptionHandler(InvalidPolicyTransition.class)
  public ProblemDetail h2(InvalidPolicyTransition e) { return p(HttpStatus.CONFLICT, e.code(), e.getMessage()); }
  @ExceptionHandler(InsuranceError.class)
  public ProblemDetail h3(InsuranceError e) { return p(HttpStatus.BAD_REQUEST, e.code(), e.getMessage()); }
  @ExceptionHandler(IllegalArgumentException.class)
  public ProblemDetail h4(IllegalArgumentException e) { return p(HttpStatus.BAD_REQUEST, "validation_error", e.getMessage()); }
  private ProblemDetail p(HttpStatus s, String c, String d) {
    ProblemDetail pd = ProblemDetail.forStatusAndDetail(s, d); pd.setTitle(s.getReasonPhrase()); pd.setProperty("code", c); return pd;
  }
}
