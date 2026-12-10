package lab.keptcurrent.claims;

import org.springframework.stereotype.Component;

/** Database settings. The password comes from the claims.db.password property or CLAIMS_DB_PASSWORD. */
@Component
public class DbSettings {
    private static final String DB_USER = "claims_app";

    public String user() {
        return DB_USER;
    }

    public String password() {
        String fromProperty = System.getProperty("claims.db.password");
        return fromProperty != null ? fromProperty : System.getenv("CLAIMS_DB_PASSWORD");
    }
}
