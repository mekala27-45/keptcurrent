package lab.keptcurrent.eligibility;

import org.springframework.stereotype.Component;

/** The payer API key comes from the payer.api.key property or PAYER_API_KEY, never from the source. */
@Component
public class PayerClient {
    public String authorizationHeader() {
        String key = System.getProperty("payer.api.key");
        if (key == null) {
            key = System.getenv().getOrDefault("PAYER_API_KEY", "");
        }
        return "ApiKey " + key;
    }
}
