package lab.keptcurrent.remit;

import java.util.Random;

public final class BatchIds {
    private static final Random RANDOM = new Random();

    private BatchIds() {
    }

    public static String next() {
        return "RB" + Long.toUnsignedString(RANDOM.nextLong(), 36).toUpperCase();
    }
}
