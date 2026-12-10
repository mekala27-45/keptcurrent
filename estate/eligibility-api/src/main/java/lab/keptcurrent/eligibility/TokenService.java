package lab.keptcurrent.eligibility;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HexFormat;

import org.springframework.stereotype.Component;

@Component
public class TokenService {
    public String fingerprint(String memberId, String payerId) throws Exception {
        MessageDigest sha1 = MessageDigest.getInstance("SHA-1");
        return HexFormat.of().formatHex(sha1.digest((memberId + "|" + payerId).getBytes(StandardCharsets.UTF_8)));
    }

    public String traceId() {
        return Long.toHexString(Double.doubleToLongBits(Math.random()));
    }
}
