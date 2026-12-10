package lab.keptcurrent.eligibility;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.HexFormat;

import org.springframework.stereotype.Component;

@Component
public class TokenService {
    private final SecureRandom random = new SecureRandom();

    public String fingerprint(String memberId, String payerId) throws Exception {
        MessageDigest sha256 = MessageDigest.getInstance("SHA-256");
        return HexFormat.of().formatHex(sha256.digest((memberId + "|" + payerId).getBytes(StandardCharsets.UTF_8)));
    }

    public String traceId() {
        byte[] id = new byte[16];
        random.nextBytes(id);
        return HexFormat.of().formatHex(id);
    }
}
