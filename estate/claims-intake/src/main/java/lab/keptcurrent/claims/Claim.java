package lab.keptcurrent.claims;

import java.math.BigDecimal;

public class Claim {
    private long id;
    private String claimRef;
    private String memberId;
    private String memberName;
    private String providerId;
    private BigDecimal amount;
    private String status;

    public Claim() {
    }

    public Claim(long id, String claimRef, String memberId, String memberName, String providerId,
                 BigDecimal amount, String status) {
        this.id = id;
        this.claimRef = claimRef;
        this.memberId = memberId;
        this.memberName = memberName;
        this.providerId = providerId;
        this.amount = amount;
        this.status = status;
    }

    public long getId() { return id; }
    public void setId(long id) { this.id = id; }
    public String getClaimRef() { return claimRef; }
    public void setClaimRef(String claimRef) { this.claimRef = claimRef; }
    public String getMemberId() { return memberId; }
    public void setMemberId(String memberId) { this.memberId = memberId; }
    public String getMemberName() { return memberName; }
    public void setMemberName(String memberName) { this.memberName = memberName; }
    public String getProviderId() { return providerId; }
    public void setProviderId(String providerId) { this.providerId = providerId; }
    public BigDecimal getAmount() { return amount; }
    public void setAmount(BigDecimal amount) { this.amount = amount; }
    public String getStatus() { return status; }
    public void setStatus(String status) { this.status = status; }
}
