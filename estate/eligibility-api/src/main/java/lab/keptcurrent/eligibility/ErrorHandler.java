package lab.keptcurrent.eligibility;

import java.util.UUID;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/** Keeps the detail in the log and gives the caller a reference to quote. */
@RestControllerAdvice
public class ErrorHandler {
    private static final Logger LOG = LoggerFactory.getLogger(ErrorHandler.class);

    @ExceptionHandler(Exception.class)
    public ResponseEntity<String> handle(Exception e) {
        String reference = UUID.randomUUID().toString();
        LOG.error("eligibility check failed, reference {}", reference, e);
        return ResponseEntity.internalServerError().body("Eligibility check failed. Quote reference " + reference + ".");
    }
}
