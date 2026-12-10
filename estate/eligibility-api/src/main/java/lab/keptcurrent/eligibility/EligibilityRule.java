package lab.keptcurrent.eligibility;

public class EligibilityRule {
    private String serviceType;
    private boolean covered;
    private int copayCents;

    public String getServiceType() { return serviceType; }
    public void setServiceType(String serviceType) { this.serviceType = serviceType; }
    public boolean isCovered() { return covered; }
    public void setCovered(boolean covered) { this.covered = covered; }
    public int getCopayCents() { return copayCents; }
    public void setCopayCents(int copayCents) { this.copayCents = copayCents; }
}
