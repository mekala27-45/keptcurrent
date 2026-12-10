package lab.keptcurrent.remit;

import java.security.SecureRandom;
import java.util.Random;

public final class BatchIds {
    private static final Random RANDOM = new SecureRandom();

    private BatchIds() {
    }

    public static String next() {
        return "RB" + Long.toUnsignedString(RANDOM.nextLong(), 36).toUpperCase();
    }
}
