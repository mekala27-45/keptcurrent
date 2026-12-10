package lab.keptcurrent.eligibility.practice;

/** Records that YAML built an object of an arbitrary type. Used only by the practice check. */
public class Marker {
    public static volatile boolean built;

    public Marker() {
        built = true;
    }
}
