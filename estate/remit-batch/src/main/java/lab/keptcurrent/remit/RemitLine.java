package lab.keptcurrent.remit;

import java.math.BigDecimal;

/** One payment line of a remittance file: CLAIM|claim ref|member id|provider id|paid amount. */
public final class RemitLine {
    public final String claimRef;
    public final String memberId;
    public final String providerId;
    public final BigDecimal paid;

    public RemitLine(String claimRef, String memberId, String providerId, BigDecimal paid) {
        this.claimRef = claimRef;
        this.memberId = memberId;
        this.providerId = providerId;
        this.paid = paid;
    }
}
