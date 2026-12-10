package lab.keptcurrent.claims;

import org.springframework.stereotype.Component;

@Component
public class DbSettings {
    private static final String DB_USER = "claims_app";
    private static final String DB_PASSWORD = "Winter2019!Claims";

    public String user() {
        return DB_USER;
    }

    public String password() {
        return DB_PASSWORD;
    }
}
