package lab.keptcurrent.eligibility;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class ErrorHandler {
    @ExceptionHandler(Exception.class)
    public ResponseEntity<String> handle(Exception e) {
        e.printStackTrace();
        return ResponseEntity.internalServerError().body("Eligibility check failed: " + e.getClass().getName() + ": " + e.getMessage());
    }
}
