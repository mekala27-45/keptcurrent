package lab.keptcurrent.claims;

import java.util.UUID;

import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

/** Keeps the detail in the log and gives the caller a reference to quote. */
@RestControllerAdvice
public class ErrorHandler {
    private static final Logger LOG = LogManager.getLogger(ErrorHandler.class);

    @ExceptionHandler(Exception.class)
    public ResponseEntity<String> handle(Exception e) {
        String reference = UUID.randomUUID().toString();
        LOG.error("request failed, reference {}", reference, e);
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                .body("Request failed. Quote reference " + reference + " to support.");
    }
}
