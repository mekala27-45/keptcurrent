package lab.keptcurrent.eligibility;

import org.springframework.stereotype.Component;

@Component
public class PayerClient {
    private static final String PAYER_API_KEY = "kc-payer-7f3a9c2e5b1d4e8f9a0b6c3d";

    public String authorizationHeader() {
        return "ApiKey " + PAYER_API_KEY;
    }
}
